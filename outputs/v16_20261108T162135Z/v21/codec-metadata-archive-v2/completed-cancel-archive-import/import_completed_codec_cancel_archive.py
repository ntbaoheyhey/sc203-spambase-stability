"""Recover only the fully sealed first archive from the cancelled CPU transport."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from urllib.parse import urlsplit
sys.path[:0]=['scripts/v21','scripts/v20','scripts/v16']
from phase_r_step import reenter,progress,checkpoint,read,sha,utc
from remote_v20c import Session
from common import redact
from codec_metadata_import import import_verified,verified_members


def committed(path):
    path=Path(path)
    assert subprocess.check_output(['git','show','HEAD:'+str(path)])==path.read_bytes(),str(path)


docs=reenter()
base=Path('outputs/v16_20261108T162135Z')
export=base/'v20b/codec-metadata-export-v2'
root=base/'v21/codec-metadata-archive-v2'
diagnosis=root/'cancel-diagnosis/receipt.json'
manifest=root/'cancel-diagnosis/metadata/codec-metadata-export/codec-score-run1400-4part-1.manifest.json'
dest=root/'completed-cancel-archive-import'
for path in [diagnosis,manifest,export/'inputs.json',export/'spec.json',export/'submission.json']:
    committed(path)
assert not dest.exists()
observed,record=read(diagnosis),read(manifest)
assert observed['status']=='ORIGINAL_CANCELLED_TRANSPORT_OBSERVED'
assert observed['remote_status']=='CANCEL_ACKNOWLEDGED'
assert any(pin['path']==str(manifest) and pin['sha256']==sha(manifest) for pin in observed['downloads'])
original,=[job for job in read(export/'inputs.json')['jobs'] if job['name']==record['name']]
assert record['name']=='codec-score-run1400-4part-1'
committed(original['source_receipt']['path'])
assert sha(original['source_receipt']['path'])==original['source_receipt']['sha256']==record['source_receipt_sha256']
assert record['original_ref']==original['ref'] and record['original_kernel_id']==original['kernel_id']
assert record['original_version']==original['version'] and record['original_result_sha256']==original['original_result']['sha256']
assert {pin['path'] for pin in record['files']}=={pin['path'] for pin in original['files']}
assert len(record['files'])==len(original['files'])
assert record['metric_calls']==record['inference_calls']==record['audio_files_copied']==0
folder=base/'v20b'/record['name']
assert not (folder/'metadata-collection.json').exists()
commands=subprocess.check_output(['ps','-axo','command'],text=True).splitlines()
assert not any('collect-json' in line and str(folder) in line and ' -lc ' not in line for line in commands)
preparation=base/'v21/codec-metadata-archive-v1/import-preparation/receipt.json'
committed(preparation)
assert sha('.qa/v21/scripts/codec_metadata_import.py')==read(preparation)['source_hashes']['codec_metadata_import.py']
progress('PRE-STEP R/import completed archive from cancelled codec transport: authority=AUTHORIZATION.md fix-3 and original collection; duplicate check=one complete original part-1 manifest, exact original source/version/listing pins, no receipt or active collector; account=aajayagh/GPU=0. Verify complete archive and every original member with unchanged importer. Part-3 partial archive has no manifest and stays untouched; no metrics are rerun.')
dest.mkdir()
shutil.copyfile(__file__,dest/Path(__file__).name)
operation=dict(utc=utc(),documents=docs,diagnosis=dict(path=str(diagnosis),sha256=sha(diagnosis)),
    manifest=dict(path=str(manifest),sha256=sha(manifest)),metric_calls=0,gpu_hours=0,audio_files=0)
session=None
try:
    os.environ['KAGGLE_CONFIG_DIR']=str(Path.home()/'.config/sc203')
    from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest,ApiListKernelSessionOutputRequest
    spec,saved=read(export/'spec.json'),read(export/'submission.json')
    ref=saved['ref'].removeprefix('/code/')
    session=Session(spec['account'],dest/'transport',{'GetKernel','GetKernelSessionStatus','ListKernelSessionOutput'},read_only_account_lock=True)
    session.operation='v21_reconcile_completed_original_archive'
    assert session.api.kernels_status(ref).status.name=='CANCEL_ACKNOWLEDGED'
    query=ApiGetKernelRequest();query.user_name,query.kernel_slug=ref.split('/')
    with session.api.build_kaggle_client() as client:
        remote=client.kernels.kernels_api_client.get_kernel(query)
    assert remote.metadata.is_private and remote.metadata.current_version_number==saved['version']
    assert hashlib.sha256(remote.blob.source.encode()).hexdigest()==spec['script_sha256']
    query=ApiListKernelSessionOutputRequest();query.user_name,query.kernel_slug=ref.split('/')
    wanted='codec-metadata-export/'+record['archive']['path']
    urls=[]
    while True:
        with session.api.build_kaggle_client() as client:
            listing=client.kernels.kernels_api_client.list_kernel_session_output(query)
        urls.extend(item.url for item in listing.files if item.file_name==wanted)
        if not listing.next_page_token:break
        query.page_token=listing.next_page_token
    assert len(urls)==1
    parsed=urlsplit(urls[0]);assert parsed.scheme=='https' and (parsed.hostname=='www.kaggleusercontent.com' or parsed.hostname.endswith(('.googleusercontent.com','.googleapis.com')))
    session.storage_hosts.add(parsed.hostname)
    download=Path('.qa/v21/codec-metadata-archives')/record['archive']['path']
    download.parent.mkdir(exist_ok=True)
    if not download.exists():
        partial=download.with_name(download.name+'.partial-'+utc().replace(':',''))
        size=0
        session.operation='v21_download_only_completed_original_archive'
        with session.requests.Session() as http:
            with http.get(urls[0],stream=True,timeout=60) as response:
                assert response.status_code==200
                with partial.open('xb') as stream:
                    for block in response.iter_content(1024*1024):
                        if block:
                            size+=len(block);assert size<=record['archive']['bytes']
                            stream.write(block)
        assert size==record['archive']['bytes'] and sha(partial)==record['archive']['sha256']
        partial.rename(download)
    verified_members(download,record)
    session.close();session=None
    assert not Path('STOP').exists() and shutil.disk_usage('.').free>=50_000_000_000
    files=import_verified(download,record,folder/'collected')
    assert sha(folder/'collected/codec/result.json')==original['original_result']['sha256']
    owner_receipt=dict(utc=utc(),status='COMPLETE',files=files,metadata_only=True,
        original_ref=record['original_ref'],original_kernel_id=record['original_kernel_id'],original_version=record['original_version'],
        original_source_receipt=original['source_receipt'],transfer_manifest=operation['manifest'],
        transport_status='CANCEL_ACKNOWLEDGED_WITH_COMPLETED_FIRST_ARCHIVE',
        archive=dict(path=str(download),sha256=record['archive']['sha256'],bytes=record['archive']['bytes']),
        method='EXACT_COMPLETED_ORIGINAL_METADATA_ARCHIVE',metric_calls=0,audio_files=0)
    with (folder/'metadata-collection.json').open('x') as stream:
        json.dump(owner_receipt,stream,indent=2);stream.write('\n')
    operation.update(status='COMPLETE_ORIGINAL_PART1_METADATA_IMPORTED',files=len(files),
        owner_receipt=dict(path=str(folder/'metadata-collection.json'),sha256=sha(folder/'metadata-collection.json')))
except Exception as exc:
    operation.update(status='PARKED_COMPLETED_ARCHIVE_IMPORT',error_type=type(exc).__name__,message=redact(str(exc)))
finally:
    if session:session.close()
(dest/'receipt.json').write_text(json.dumps(operation,indent=2)+'\n')
with Path('docs/v21/BLOCKED.md').open('a') as stream:
    stream.write('\n## '+utc()+' — cancelled codec transport reconciliation\n\n'
        '- Item: '+operation['status']+'.\n'
        '- Evidence: `'+str(dest/'receipt.json')+'`; original log is empty (`[]`), listing has a complete part-1 manifest/archive and an unsealed partial part-3 archive.\n'
        '- Attempts: one original metadata-only transport recovery; its 1800-second configured session bound and observed cancellation are consistent with timeout, but the empty log does not prove the cancellation cause.\n'
        '- Next alternative: retain all original output; prepare single-owner CPU metadata transports for unmatched parts 3/4 with a larger bounded session, after confirming the original cancellation. No part-1 export or scoring duplication.\n'
        '- User decision: none for this metadata-only continuation; no scientific or integrity gate waived.\n')
progress('RESULT R/completed cancelled archive import: '+operation['status']+'; evidence='+str(dest/'receipt.json'))
paths=[dest,'docs/v21/BLOCKED.md']
if operation['status'].startswith('COMPLETE'):paths += [folder/'metadata-collection.json',folder/'collected']
checkpoint('v21 recover completed original codec archive after cancellation',
    'Prepare two smaller metadata-only transports for unmatched original codec parts 3/4; never repeat the recovered part-1 archive or any original scoring job.',paths)
print(json.dumps(operation),flush=True)
