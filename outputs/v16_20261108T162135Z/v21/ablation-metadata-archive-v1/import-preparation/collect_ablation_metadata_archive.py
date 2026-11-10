"""Collect the unique CPU transfer and import original seals without rescoring."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from urllib.parse import urlsplit
sys.path[:0]=['scripts/v21','scripts/v20','scripts/v16']
from phase_r_step import reenter,progress,checkpoint,read,sha,utc
from ablation_metadata_import import import_verified,verified_members
from remote_v20c import Session
from common import redact

BASE=Path('outputs/v16_20261108T162135Z/v20b')
ROOT=BASE.parent/'v21/ablation-metadata-archive-v1'
EXPORT=None


def committed(path):
    path=Path(path)
    assert subprocess.check_output(['git','show','HEAD:'+str(path)])==path.read_bytes(),str(path)


def prepare():
    reenter()
    dest=ROOT/'import-preparation'
    assert not dest.exists()
    progress('PRE-STEP R/original metadata import preparation: authority=AUTHORIZATION.md fix-1/fix-3 and Phase R collection; duplicate check=one existing private transfer, no original collection receipt for its three owners; account=none/GPU=0. Prepare byte-verifying importer, never a scorer.')
    dest.mkdir()
    files=['codec_metadata_import.py','codec_metadata_export_worker.py','test_codec_metadata_import.py','collect_codec_metadata_archives.py']
    for name in files:
        path=Path('.qa/v21/scripts')/name
        subprocess.run(['python3','-m','py_compile',str(path)],check=True)
        shutil.copyfile(path,dest/name)
    with (dest/'tests.log').open('x') as stream:
        result=subprocess.run(['python3','.qa/v21/scripts/test_codec_metadata_import.py'],stdout=stream,stderr=subprocess.STDOUT)
    assert result.returncode==0
    (dest/'receipt.json').write_text(json.dumps(dict(utc=utc(),status='PREPARED_VERIFIED_ORIGINAL_METADATA_IMPORT',tests=7,test_log_sha256=sha(dest/'tests.log'),source_hashes={name:sha(dest/name) for name in files},metric_calls=0,gpu_hours=0),indent=2)+'\n')
    progress('RESULT R/import preparation: seven integrity tests PASS, including corrupted archives, unsafe members and changed existing bytes; evidence='+str(dest/'receipt.json'))
    checkpoint('v21 prepare verified original metadata import','Collect the original transfer manifests, then download only their exact pinned metadata archives and preserve original owner identities.',[dest])


def collect():
    docs=reenter()
    preparation=ROOT/'import-preparation/receipt.json'
    committed(preparation)
    for name,digest in read(preparation)['source_hashes'].items():
        assert sha(Path('.qa/v21/scripts')/name)==digest
    receipt=EXPORT/'metadata-collection.json'
    committed(receipt)
    assert read(receipt)['status']=='COMPLETE'
    for pin in read(receipt)['files']:
        assert sha(pin['path'])==pin['sha256']
    result_path=EXPORT/'collected/ablation-metadata-export/result.json'
    committed(result_path)
    result=read(result_path)
    assert result['status']=='EXACT_ORIGINAL_METADATA_ARCHIVES'
    assert result['metric_calls']==result['inference_calls']==result['audio_files_copied']==result['gpu_hours']==0
    assert result['selection'] is False
    spec=read(EXPORT/'spec.json');saved=read(EXPORT/'submission.json')
    refs={row['name']:row for row in read(EXPORT/'inputs.json')['jobs']}
    assert set(refs)=={row['name'] for row in result['jobs']}
    processes=subprocess.check_output(['ps','-axo','command'],text=True)
    for record in result['jobs']:
        original=refs[record['name']]
        pin=original['source_receipt'];committed(pin['path'])
        assert sha(pin['path'])==pin['sha256']==record['source_receipt_sha256']
        assert record['original_ref']==original['ref']
        assert record['original_kernel_id']==original['kernel_id']
        assert record['original_version']==original['version']
        assert record['original_result_sha256']==original['original_result']['sha256']
        assert len(record['files'])==len(original['files'])
        assert {r['path'] for r in record['files']}=={r['path'] for r in original['files']}
        manifest=EXPORT/'collected/ablation-metadata-export'/(record['name']+'.manifest.json')
        committed(manifest);assert read(manifest)==record
        folder=BASE/record['name']
        assert not any('collect-json' in line and str(folder) in line and ' -lc ' not in line for line in processes.splitlines()),'Preserve original collector'
        assert not (folder/'metadata-collection.json').exists(),'Reconcile existing owner receipt before another import'
    progress('PRE-STEP R/collect original metadata archives: authority=Phase R original collection and AUTHORIZATION.md fix-3; duplicate check=one terminal transfer, absent original receipts, no active original collectors, exact source version/result/listing pins; account='+spec['account']+', CPU/GPU=0. Download metadata only, verify archives and all members before writes; zero metric/model/audio calls.')
    dest=ROOT/'imports'/utc().replace(':','')
    dest.mkdir(parents=True,exist_ok=False)
    downloads=Path('.qa/v21/ablation-metadata-archives');downloads.mkdir(exist_ok=True)
    operation=dict(utc=utc(),documents=docs,transfer_ref=saved['ref'].removeprefix('/code/'),transfer_result=dict(path=str(result_path),sha256=sha(result_path)),metric_calls=0,gpu_hours=0,audio_files=0,imported=[])
    session=None
    try:
        os.environ['KAGGLE_CONFIG_DIR']=str(Path.home()/'.config/sc203')
        from kagglesdk.kernels.types.kernels_api_service import ApiListKernelSessionOutputRequest,ApiGetKernelRequest
        session=Session(spec['account'],dest/'transport',{'GetKernel','GetKernelSessionStatus','ListKernelSessionOutput'},read_only_account_lock=True)
        assert session.api.kernels_status(operation['transfer_ref']).status.name=='COMPLETE'
        req=ApiGetKernelRequest();req.user_name,req.kernel_slug=operation['transfer_ref'].split('/')
        with session.api.build_kaggle_client() as client:
            remote=client.kernels.kernels_api_client.get_kernel(req)
        import hashlib
        assert remote.metadata.is_private and remote.metadata.current_version_number==saved['version']
        assert hashlib.sha256(remote.blob.source.encode()).hexdigest()==spec['script_sha256']
        query=ApiListKernelSessionOutputRequest();query.user_name,query.kernel_slug=operation['transfer_ref'].split('/')
        urls={}
        while True:
            session.operation='v21_list_exact_metadata_archives'
            with session.api.build_kaggle_client() as client:
                listing=client.kernels.kernels_api_client.list_kernel_session_output(query)
            for item in listing.files:
                if item.file_name.endswith('.metadata.tar.gz'):
                    assert item.file_name not in urls
                    urls[item.file_name]=item.url
            if not listing.next_page_token:break
            query.page_token=listing.next_page_token
        assert set(urls)=={'ablation-metadata-export/'+r['archive']['path'] for r in result['jobs']}
        with session.requests.Session() as http:
            for record in result['jobs']:
                archive=downloads/record['archive']['path']
                if not archive.exists():
                    raw=urls['ablation-metadata-export/'+record['archive']['path']]
                    url=urlsplit(raw)
                    assert url.scheme=='https' and (url.hostname=='www.kaggleusercontent.com' or url.hostname.endswith(('.googleusercontent.com','.googleapis.com')))
                    session.storage_hosts.add(url.hostname);session.operation='v21_download_exact_metadata_archive'
                    partial=archive.with_name(archive.name+'.partial-'+utc().replace(':',''))
                    size=0
                    with http.get(raw,stream=True,timeout=60) as response:
                        assert response.status_code==200
                        with partial.open('xb') as stream:
                            for block in response.iter_content(1024*1024):
                                if block:
                                    size+=len(block);assert size<=record['archive']['bytes']
                                    stream.write(block)
                    assert size==record['archive']['bytes'] and sha(partial)==record['archive']['sha256']
                    partial.rename(archive)
                verified_members(archive,record)
        session.close();session=None
        for record in result['jobs']:
            assert not Path('STOP').exists() and shutil.disk_usage('.').free>=50_000_000_000
            folder=BASE/record['name']
            archive=downloads/record['archive']['path']
            files=import_verified(archive,record,folder/'collected')
            original=refs[record['name']]
            assert sha(folder/'collected/ablation-scored/result.json')==original['original_result']['sha256']
            owner_receipt=dict(utc=utc(),status='COMPLETE',files=files,metadata_only=True,
                original_ref=record['original_ref'],original_kernel_id=record['original_kernel_id'],original_version=record['original_version'],
                original_source_receipt=original['source_receipt'],transfer_result=operation['transfer_result'],
                archive=dict(path=str(archive),sha256=record['archive']['sha256'],bytes=record['archive']['bytes']),
                method='EXACT_ORIGINAL_METADATA_ARCHIVE',metric_calls=0,audio_files=0)
            with (folder/'metadata-collection.json').open('x') as stream:
                json.dump(owner_receipt,stream,indent=2);stream.write('\n')
            imported=dict(name=record['name'],files=len(files),receipt=dict(path=str(folder/'metadata-collection.json'),sha256=sha(folder/'metadata-collection.json')))
            operation['imported'].append(imported)
            with (dest/(record['name']+'.json')).open('x') as stream:
                json.dump(imported,stream,indent=2);stream.write('\n')
            progress('RESULT R/original metadata import '+record['name']+': '+str(len(files))+' exact file hashes PASS; original metric identity retained; evidence='+str(folder/'metadata-collection.json'))
            checkpoint('v21 import original codec seals '+record['name'],'Continue exact metadata imports and original Phase R monitoring; no scoring request is repeated.',[folder/'metadata-collection.json',folder/'collected',dest/(record['name']+'.json')])
        operation['status']='EXACT_ORIGINAL_METADATA_IMPORTED'
    except Exception as exc:
        operation.update(status='PARKED_METADATA_IMPORT_DIAGNOSE',error_type=type(exc).__name__,message=redact(str(exc)))
        with Path('docs/v21/BLOCKED.md').open('a') as stream:
            stream.write('\n## '+utc()+' — exact metadata import parked\n\n- Item: '+operation['error_type']+' during original metadata transport/import.\n- Evidence: `'+str(dest/'result.json')+'`.\n- Attempts: one bounded archive import; completed original receipts and all partial bytes preserved.\n- Next alternative: inspect the original evidence, resume only unmatched transport/import work if verified safe, or use original serialized transfer.\n- User decision: none for allowed transport; no integrity check is waived.\n')
    finally:
        if session:session.close()
    with (dest/'result.json').open('x') as stream:
        json.dump(operation,stream,indent=2);stream.write('\n')
    progress('RESULT R/metadata archive operation: '+operation['status']+'; evidence='+str(dest/'result.json'))
    checkpoint('v21 reconcile original codec metadata archive import','Continue complete-support codec report if imports pass; otherwise park that action and continue original Phase R and fixed train-dev owners.',[dest]+(['docs/v21/BLOCKED.md'] if operation['status'].startswith('PARKED') else []))
    print(json.dumps(dict(status=operation['status'],imported=operation['imported'],evidence=str(dest/'result.json'))),flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('name', choices=['ablation-metadata-export-1-'+str(i) for i in range(1,5)])
    args = parser.parse_args()
    EXPORT = BASE/args.name
    collect()
