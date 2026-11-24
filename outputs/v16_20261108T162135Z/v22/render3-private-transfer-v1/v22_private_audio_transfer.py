"""Move only original hash-pinned train audio bytes through a private cache."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile
from urllib.parse import urlsplit
sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, reenter, read, sha, utc
from common import artifact

BASE = Path('outputs/v16_20261108T162135Z/v20b')
ORIGINAL = BASE/'extension-audio-3'
ROOT = BASE.parent/'v22/render3-private-transfer-v1'
LOCAL = Path('.qa/v21/render3-private-transfer-v1')
OWNER = 'sirvesta128'
RECIPIENT = 'mnhcutephoomaique'
REF = RECIPIENT+'/sc203-v22-original-extension-audio3-20261111'


def allow_original_output(session, url):
    # Match the existing original-output collector's exact storage boundary.
    # Session.allow_storage is for blob uploads and omits Kaggle output storage.
    parsed = urlsplit(url)
    assert parsed.scheme == 'https' and (
        parsed.hostname == 'www.kaggleusercontent.com'
        or parsed.hostname.endswith(('.googleusercontent.com', '.googleapis.com')))
    session.storage_hosts.add(parsed.hostname)


def listing(session):
    from kagglesdk.kernels.types.kernels_api_service import ApiListKernelSessionOutputRequest
    request = ApiListKernelSessionOutputRequest()
    ref = read(ORIGINAL/'submission.json')['ref'].removeprefix('/code/')
    request.user_name, request.kernel_slug = ref.split('/')
    files = {}
    while True:
        with session.api.build_kaggle_client() as client:
            value = client.kernels.kernels_api_client.list_kernel_session_output(request)
        for item in value.files:
            assert item.file_name not in files
            files[item.file_name] = item
        if not value.next_page_token:
            return files
        request.page_token = value.next_page_token


def listed_sizes(session):
    from kagglesdk.kernels.types.kernels_api_service import ApiListKernelFilesRequest
    request = ApiListKernelFilesRequest()
    submission = read(ORIGINAL/'submission.json')
    request.user_name, request.kernel_slug = submission['ref'].removeprefix('/code/').split('/')
    request.version_label = str(submission['version'])
    request.page_size = 100
    sizes = {}
    while True:
        with session.api.build_kaggle_client() as client:
            value = client.kernels.kernels_api_client.list_kernel_files(request)
        for item in value.files:
            assert item.name not in sizes
            sizes[item.name] = item.size
        if not value.next_page_token:
            return sizes
        request.page_token = value.next_page_token


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['plan', 'download', 'upload', 'verify'])
    parser.add_argument('--announced-bytes', type=int)
    args = parser.parse_args()
    docs = reenter()
    os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home()/'.config/sc203')
    from remote_v20c import Session
    progress('PRE-STEP v22/render3 private byte transfer '+args.action+': authority=AUTHORIZATION.md v22 pre-metric alternatives, private SC203 provisioning and amendment-1 existing-cache train audio; duplicate check=original failed render has zero completed clips, original audio COMPLETE with verified hashes, distinct transfer intents; account='+ (OWNER if args.action in ('plan','download') else RECIPIENT)+', GPU=0. No original job rerun, new HF audio, test data, model or metric.')
    if args.action == 'plan':
        assert not (ROOT/'plan.json').exists()
        assert read(ORIGINAL/'latest-status.json')['status'] == 'COMPLETE'
        original = ORIGINAL/'collected/prepared-audio/result.json'
        value = read(original)
        assert value['official_split'] == 'train' and value['status'] == 'COMPLETE'
        collection = read(ORIGINAL/'metadata-collection.json')
        assert all(sha(p['path']) == p['sha256'] for p in collection['files'])
        metadata = [p for p in collection['files'] if '/prepared-audio/' in p['path']]
        assert all(Path(p['path']).suffix == '.json' for p in metadata)
        ROOT.mkdir(parents=True,exist_ok=True)
        # The private ListKernelFiles route returned 404. Derive the expected
        # PCM16 RIFF length from the original sealed writer and decoded shape.
        # The original WAV SHA256 remains authoritative; no audio is read here.
        writer = BASE.parent/'v21/phase-r-extension-cache-v1/extension_cache_worker.py'
        assert "sf.write(audio_path,wave,rate,subtype='PCM_16')" in writer.read_text()
        files = []
        for row in value['rows']:
            assert row['official_split'] == 'train' and row['role'] == 'dev-extension'
            for branch in ('X','C'):
                pin = row['hashes'][branch]
                shape = pin['decoded']
                assert shape['sample_rate'] == 44100 and shape['frames'] == 1323000 and shape['channels'] == 2
                expected_bytes = 44 + shape['frames'] * shape['channels'] * 2
                files.append(dict(name='prepared-audio/'+row['id']+'/'+branch+'.wav',
                    sha256=pin['wav_sha256'],bytes=expected_bytes,
                    size_basis='Original PCM16 RIFF writer and decoded shape; exact SHA256 required after transfer',
                    source_id=row['source_id'],id=row['id'],branch=branch,official_split='train'))
        assert len(files) == value['completed']*2
        plan = dict(utc=utc(),status='PINNED_ORIGINAL_TRAIN_BYTES_ONLY',dataset=REF,owner=OWNER,recipient=RECIPIENT,
            files=files,metadata=metadata,total_download_bytes=sum(p['bytes'] for p in files),
            original_result=artifact(original),original_collection=artifact(ORIGINAL/'metadata-collection.json'),
            original_submission=artifact(ORIGINAL/'submission.json'),free_bytes=shutil.disk_usage('.').free,
            original_pcm16_writer=artifact(writer),
            reason='Original sirvesta128 has no demonstrated CUDA; owner private sharing returned 403. Transfer original bytes privately to a previously working GPU owner without regenerating audio.',
            new_hf_audio=0,new_test_audio=0,metric_calls=0,model_calls=0)
        plan['planning_deviations'] = [
            'Local helper used upload-storage allowlist, which omits the existing collector-approved www.kaggleusercontent.com output host; repaired only the helper.',
            'Output storage HEAD and private ListKernelFiles returned 404; derive expected WAV sizes from the original PCM16 writer and decoded shapes. No audio transfer during planning; original SHA256 and exact length must pass after transfer.']
        assert plan['free_bytes'] - 3*plan['total_download_bytes'] >= 50_000_000_000
        (ROOT/'plan.json').write_text(json.dumps(plan,indent=2)+'\n')
        shutil.copyfile(__file__,ROOT/'v22_private_audio_transfer.py')
        checkpoint('v22 pin minimal original train audio transfer', 'Announce exact transfer size, download only original pinned X/C files, verify all hashes, then privately stage on the proven GPU account.', [ROOT])
        print(json.dumps(dict(status=plan['status'],bytes=plan['total_download_bytes'],files=len(files),plan=str(ROOT/'plan.json'))),flush=True)
        return
    plan = read(ROOT/'plan.json')
    assert subprocess.check_output(['git','show','HEAD:'+str(ROOT/'plan.json')]) == (ROOT/'plan.json').read_bytes()
    assert plan['dataset'] == REF
    dest = ROOT/'operations'/(args.action+'-'+utc().replace(':',''))
    dest.mkdir(parents=True,exist_ok=False)
    result = dict(utc=utc(),action=args.action,plan=artifact(ROOT/'plan.json'),reentry_documents=docs,metric_calls=0,model_calls=0,gpu_hours=0,new_test_audio=0)
    session = None
    try:
        if args.action == 'download':
            assert args.announced_bytes == plan['total_download_bytes']
            assert not (ROOT/'download-complete.json').exists()
            assert shutil.disk_usage('.').free - 3*plan['total_download_bytes'] >= 50_000_000_000
            LOCAL.mkdir(parents=True,exist_ok=True)
            session = Session(OWNER,dest/'transport',{'ListKernelSessionOutput'},read_only_account_lock=True)
            remote = listing(session)
            targetroot = LOCAL/'original'
            targetroot.mkdir(exist_ok=True)
            records = []
            with session.requests.Session() as http:
                for pin in plan['files']:
                    target = targetroot/pin['name']
                    target.parent.mkdir(parents=True,exist_ok=True)
                    reused = target.exists()
                    if not reused:
                        assert shutil.disk_usage('.').free >= 50_000_000_000 + 2*pin['bytes']
                        entry = remote[pin['name']]
                        allow_original_output(session, entry.url)
                        session.operation = 'v22_transfer_original_train_audio_only'
                        partial = target.with_name(target.name+'.partial-'+utc().replace(':',''))
                        with http.get(entry.url,stream=True) as response:
                            assert response.status_code == 200
                            with partial.open('xb') as stream:
                                for block in response.iter_content(1024*1024):
                                    stream.write(block)
                        assert partial.stat().st_size == pin['bytes'] and sha(partial) == pin['sha256']
                        partial.rename(target)
                    assert target.stat().st_size == pin['bytes'] and sha(target) == pin['sha256']
                    records.append(dict(name=pin['name'],sha256=pin['sha256'],bytes=pin['bytes'],reused=reused))
                    if len(records)%10 == 0:
                        print(json.dumps(dict(verified_files=len(records),expected=len(plan['files']))),flush=True)
            for pin in plan['metadata']:
                source = Path(pin['path'])
                assert sha(source) == pin['sha256']
                target = targetroot/source.relative_to(ORIGINAL/'collected')
                target.parent.mkdir(parents=True,exist_ok=True)
                if not target.exists():
                    shutil.copyfile(source,target)
                assert sha(target) == pin['sha256']
            archive = LOCAL/'original-inputs.zip'
            assert not archive.exists()
            with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as output:
                for path in sorted(targetroot.rglob('*')):
                    if path.is_file():
                        assert '.partial-' not in path.name
                        output.write(path,path.relative_to(targetroot).as_posix())
            result.update(status='VERIFIED_ORIGINAL_BYTES_PACKAGED',records=records,archive=artifact(archive),download_bytes=sum(p['bytes'] for p in records if not p['reused']))
            (ROOT/'download-complete.json').write_text(json.dumps(result,indent=2)+'\n')
        elif args.action == 'upload':
            from kagglesdk.blobs.types.blob_api_service import ApiStartBlobUploadRequest, ApiBlobType
            from kagglesdk.datasets.types.dataset_api_service import ApiCreateDatasetRequest, ApiDatasetNewFile
            downloaded=read(ROOT/'download-complete.json')
            pin=downloaded['archive']; archive=Path(pin['path'])
            assert artifact(archive)==pin and not (ROOT/'upload-intent.json').exists()
            session=Session(RECIPIENT,dest/'transport',{'ListDatasets','StartBlobUpload','CreateDataset'})
            seen=[]
            for page in range(1,101):
                rows=session.api.dataset_list(mine=True,search='sc203-v22-original-extension-audio3',page=page)
                seen.extend(r.ref.removeprefix('/datasets/') for r in rows)
                if not rows: break
            else: raise RuntimeError('Incomplete private dataset inventory')
            assert REF not in seen
            (ROOT/'upload-intent.json').write_text(json.dumps(dict(utc=utc(),dataset=REF,private=True,archive=pin,single_call=True),indent=2)+'\n')
            request=ApiStartBlobUploadRequest();request.type=ApiBlobType.DATASET;request.name=archive.name
            request.content_length=archive.stat().st_size;request.last_modified_epoch_seconds=int(archive.stat().st_mtime)
            with session.api.build_kaggle_client() as client: blob=client.blobs.blob_api_client.start_blob_upload(request)
            session.allow_storage(blob.create_url)
            session.operation='v22_upload_original_hash_pinned_train_bytes'
            with archive.open('rb') as stream, session.requests.Session() as http:
                response=http.put(blob.create_url,data=stream,headers={'Content-Length':str(archive.stat().st_size)})
            assert response.status_code in (200,201)
            request=ApiCreateDatasetRequest();request.owner_slug,request.slug=REF.split('/')
            request.title='SC203 v22 original extension audio 3 20261111';request.is_private=True;request.license_name='other';request.category_ids=[]
            request.description='Private operational copy of original hash-verified official-train SC203 output bytes. Original source receipts and rights retained; no new inference or scoring.'
            item=ApiDatasetNewFile();item.token=blob.token;request.files=[item]
            (ROOT/'create-intent.json').write_text(json.dumps(dict(utc=utc(),dataset=REF,private=True,single_call=True),indent=2)+'\n')
            with session.api.build_kaggle_client() as client: created=client.datasets.dataset_api_client.create_dataset(request)
            assert not created.error and created.ref.removeprefix('/datasets/')==REF
            result.update(status='CREATED_PRIVATE_PENDING_VERIFICATION',ref=created.ref)
            (ROOT/'created.json').write_text(json.dumps(result,indent=2)+'\n')
        else:
            from kagglesdk.datasets.types.dataset_api_service import ApiGetDatasetRequest
            assert read(ROOT/'created.json')['ref'].removeprefix('/datasets/')==REF
            session=Session(RECIPIENT,dest/'transport',{'GetDataset','ListDatasetFiles'},read_only_account_lock=True)
            request=ApiGetDatasetRequest();request.owner_slug,request.dataset_slug=REF.split('/')
            with session.api.build_kaggle_client() as client: meta=client.datasets.dataset_api_client.get_dataset(request)
            assert meta.is_private and meta.ref==REF and meta.current_version_number==1
            sizes={};page_token=None
            while True:
                value=session.api.dataset_list_files(REF,page_size=100,page_token=page_token)
                for item in value.dataset_files:
                    assert item.name not in sizes;sizes[item.name]=item.total_bytes
                if not value.next_page_token: break
                page_token=value.next_page_token
            expected={p['name']:p['bytes'] for p in plan['files']}
            expected.update({str(Path(p['path']).relative_to(ORIGINAL/'collected')):p['bytes'] for p in plan['metadata']})
            normalized={name.removeprefix('original-inputs/'):size for name,size in sizes.items()}
            assert normalized==expected, 'Extracted dataset files differ from original minimal manifest'
            result.update(status='VERIFIED_PRIVATE_ORIGINAL_INPUT_COPY',dataset=REF,version=meta.current_version_number,dataset_id=meta.id,private=True,files=sizes,mounted_hash_check_required=True)
            (ROOT/'verified.json').write_text(json.dumps(result,indent=2)+'\n')
    except BaseException as exc:
        result.update(status='PARKED_TRANSFER_DIAGNOSE',error_type=type(exc).__name__,http_status=getattr(exc,'status',None))
        with Path('docs/v21/BLOCKED.md').open('a') as stream:
            stream.write('\n## '+utc()+' — original audio private transfer parked\n\n- Item: '+args.action+' '+type(exc).__name__+'.\n- Evidence: `'+str(dest/'result.json')+'`.\n- Attempts: one bounded action; no automatic retry.\n- Next alternative: diagnose exact local/transport evidence, preserve all partials/intents, then continue independent work.\n- User decision: none for existing permitted alternatives.\n')
    finally:
        if session: session.close()
    (dest/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    progress('RESULT v22/render3 private transfer '+args.action+': '+result['status']+'; evidence='+str(dest/'result.json'))
    checkpoint('v22 original audio private transfer '+args.action,'Continue byte-preserving private asset transfer and diagnosed unique render recovery; original score jobs remain running; F0 stays gated.',[ROOT,'docs/v21/BLOCKED.md'])
    print(json.dumps(dict(status=result['status'],receipt=str(dest/'result.json'))),flush=True)


if __name__=='__main__':
    main()
