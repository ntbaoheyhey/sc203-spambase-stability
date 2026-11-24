"""Collect new blend seals; reference verified original input seals in place."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from urllib.parse import urlsplit
sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from audit_metric_cache import snapshot

BASE = Path('outputs/v16_20261108T162135Z/v20b')
FOLDER = BASE/'blend-dev-source-01-v22'

def check_request(root, key, digest):
    folder = root/key
    request = read(folder/'intent.json')
    assert hashlib.sha256(json.dumps(request, sort_keys=True).encode()).hexdigest() == folder.name
    assert sha(folder/'result.json') == digest == read(folder/'complete.json')['result_sha256']
    result = read(folder/'result.json')
    if 'request' in result:
        assert result['request'] == request

def main():
    reenter()
    assert not (FOLDER/'metadata-collection.json').exists()
    for line in subprocess.check_output(['ps','-axo','pid,command'], text=True).splitlines():
        if ' -lc ' not in line and 'bounded_observation_v22.py collect-json '+str(FOLDER) in line:
            raise RuntimeError('Preserve active original transfer')
    dest = BASE.parent/'v22/blend-owned-collection'/utc().replace(':','')
    dest.mkdir(parents=True, exist_ok=False)
    progress('PRE-STEP v22/blend owned-result collection: authority=v22 V.2/section 5e and fix-1; duplicate check=original remote COMPLETE, no full collection receipt and original interrupted local collector exited; account=lquangnhtt, GPU=0. Preserve downloaded files; collect only missing new-result seals. Imported seals are verified and referenced at original owner paths, never claimed as newly downloaded remote copies.')
    spec, inputs = read(FOLDER/'spec.json'), read(FOLDER/'inputs.json')
    output = FOLDER/'collected'
    audit_path = output/'blend-frontier-scored/metric-audit.json'
    audit = read(audit_path)
    assert audit['status'] == 'PASS' and audit['changed_imported_results'] == audit['pending_intents'] == 0
    original = {}
    owners = []
    for owner in inputs['baseline_owners']:
        pin = owner['collection']
        assert sha(pin['path']) == pin['sha256']
        collection = read(pin['path'])
        assert all(sha(p['path']) == p['sha256'] for p in collection['files'])
        root = Path(pin['path']).parent/'collected'
        sealed = snapshot(root)
        for key, digest in sealed.items():
            assert original.setdefault(key, digest) == digest
        owners.append(dict(collection=pin, requests=len(sealed)))
    new = audit['new_request_results']
    assert not set(new).intersection(original)
    assert len(original) == audit['imported_requests']
    assert len(new) == audit['new_requests']
    assert len(original)+len(new) == audit['sealed_requests']
    report_names = {str(p.relative_to(output)) for p in (output/'blend-frontier-scored').rglob('*') if p.is_file() and p.suffix in ('.json','.jsonl','.log','.txt')}
    assert {'blend-frontier-scored/result.json','blend-frontier-scored/run-lock.json','blend-frontier-scored/metric-audit.json'} <= report_names
    wanted = report_names | {key+'/'+name for key in new for name in ('intent.json','result.json','complete.json')}
    already = {name for name in wanted if (output/name).is_file()}
    pending = wanted-already
    from common import redact
    from remote_v20c import Session
    from kagglesdk.kernels.types.kernels_api_service import ApiListKernelSessionOutputRequest
    import requests
    original_send = requests.adapters.HTTPAdapter.send
    def bounded(adapter, request, **kwargs):
        kwargs['timeout'] = (20,45)
        return original_send(adapter, request, **kwargs)
    requests.adapters.HTTPAdapter.send = bounded
    session = None
    record = dict(utc=utc(), pending_at_start=len(pending), reused_downloads=len(already), original_owners=owners, imported_requests=len(original), new_requests=len(new), metric_calls=0, new_jobs=0, gpu_hours=0)
    try:
        session = Session(spec['account'], dest/'transport', {'GetKernelSessionStatus','ListKernelSessionOutput'}, read_only_account_lock=True)
        ref = read(FOLDER/'submission.json')['ref'].removeprefix('/code/')
        session.operation = 'v22_collect_original_blend_owned_results'
        assert session.api.kernels_status(ref).status.name == 'COMPLETE'
        request = ApiListKernelSessionOutputRequest()
        request.user_name,request.kernel_slug = ref.split('/')
        urls = {}
        while pending-set(urls):
            with session.api.build_kaggle_client() as client:
                listing = client.kernels.kernels_api_client.list_kernel_session_output(request)
            for entry in listing.files:
                if entry.file_name in pending:
                    assert entry.file_name not in urls
                    urls[entry.file_name] = entry.url
            if not listing.next_page_token:
                break
            request.page_token = listing.next_page_token
        assert set(urls) == pending, 'Missing owned output; preserve original job'
        with session.requests.Session() as http:
            for name in sorted(pending):
                assert not Path('STOP').exists() and shutil.disk_usage('.').free >= 50_000_000_000
                url = urlsplit(urls[name])
                assert url.scheme == 'https' and (url.hostname == 'www.kaggleusercontent.com' or url.hostname.endswith(('.googleusercontent.com','.googleapis.com')))
                session.storage_hosts.add(url.hostname)
                target = output/name
                target.parent.mkdir(parents=True, exist_ok=True)
                partial = target.with_name(target.name+'.owned-transfer-'+utc().replace(':',''))
                with http.get(urls[name],stream=True) as response:
                    assert response.status_code == 200
                    with partial.open('xb') as stream:
                        for block in response.iter_content(1024*1024):
                            if block:
                                stream.write(block)
                assert not target.exists()
                partial.rename(target)
        for key,digest in new.items():
            check_request(output,key,digest)
        result = read(output/'blend-frontier-scored/result.json')
        assert result['metric_audit_sha256'] == sha(audit_path)
        assert result['status'] == 'COMPLETE_FIXED_TRAIN_DEV_BLEND_FRONTIER'
        assert result['sources'] == 1 and result['samples'] == 7
        assert not result['selection'] and not result['fresh_test_accessed']
        files = [dict(path=str(output/n),sha256=sha(output/n),bytes=(output/n).stat().st_size) for n in sorted(wanted)]
        receipt = dict(utc=utc(),status='COMPLETE',files=files,metadata_only=True,
            collection_scope='Owned blend result and all new request seals; imported input seals referenced at their original hash-verified owners.',
            full_output_inventory_collected=False,reused_original_collections=owners,
            imported_requests=len(original),new_requests=len(new),downloaded_new_files=len(pending),
            preserved_prior_downloads=len(already),original_remote_job_unchanged=True,metric_calls=0)
        with (FOLDER/'metadata-collection.json').open('x') as stream:
            json.dump(receipt,stream,indent=2);stream.write('\n')
        record['status'] = 'PASS_OWNED_SEALS_AND_ORIGINAL_INPUT_REUSE'
        record['receipt'] = dict(path=str(FOLDER/'metadata-collection.json'),sha256=sha(FOLDER/'metadata-collection.json'))
    except BaseException as exc:
        record.update(status='PARKED_TRANSFER_DIAGNOSE',error_type=type(exc).__name__,message=redact(str(exc)).replace(str(Path.home()),'<HOME>'))
    finally:
        if session:
            session.close()
        requests.adapters.HTTPAdapter.send = original_send
        (dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
    shutil.copyfile(__file__,dest/Path(__file__).name)
    paths = [dest]
    if (FOLDER/'metadata-collection.json').exists():
        paths += [FOLDER/'metadata-collection.json', *[output/n for n in sorted(wanted)]]
    progress('RESULT v22/blend incremental collection: '+record['status']+'; evidence='+str(dest/'receipt.json')+'; original imports reused without scoring.')
    checkpoint('v22 collect owned blend seals with original input reuse', 'Finish original train cache collections and diagnosed I/O recovery; use the first blend owner timing to prepare remaining disjoint source owners.', paths)
    print(json.dumps(record),flush=True)

if __name__ == '__main__':
    main()
