"""Explicit authorized-account submissions and read-only terminal collection."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from urllib.parse import urlsplit
sys.path.insert(0, 'scripts/v16')
from common import now, put, sha, artifact, stop, redact
from remote_v20c import Session, ACCOUNTS

BASE = Path('outputs/v16_20261108T162135Z/v20b')
IMAGE = 'gcr.io/kaggle-private-byod/python@sha256:de153e6d303881930c51286216393d56f56b26458d0661350305a1e8144eea01'

def registry(row):
    with Path('registry/v20-runs.jsonl').open('a+') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        assert row['run_id'] not in {json.loads(s)['run_id'] for s in f if s.strip()}
        f.write(json.dumps(row)+'\n'); f.flush(); os.fsync(f.fileno())

def submit(folder, spec):
    assert not (folder/'submission-intent.json').exists(), 'Reconcile existing intent; never resubmit'
    source = Path(spec['script']).read_text()
    assert sha(spec['script']) == spec['script_sha256']
    assert subprocess.check_output(['git','show','HEAD:'+spec['script']]) == source.encode()
    assert not spec['gpu'], 'This submit entry currently permits CPU only'
    from kagglesdk.kernels.types.kernels_api_service import ApiSaveKernelRequest, ApiGetKernelRequest
    request = ApiSaveKernelRequest()
    request.slug = spec['ref']; request.new_title = spec['title']; request.text = source
    request.language = 'python'; request.kernel_type = 'script'; request.is_private = True
    request.enable_gpu = False; request.enable_tpu = False; request.enable_internet = True
    request.docker_image = IMAGE; request.docker_image_pinning_type = 'original'
    request.session_timeout_seconds = spec['timeout_s']
    request.dataset_data_sources = spec.get('datasets', [])
    request.kernel_data_sources = spec.get('kernels', [])
    request.competition_data_sources = []
    session = None
    result = dict(utc=now(), ref=spec['ref'], retry_allowed=False, new_gpu_hours=0)
    try:
        session = Session(spec['account'],folder/'submission-transport',{'SaveKernel','GetKernel'})
        stop()
        put(folder/'submission-intent.json',dict(utc=now(),spec=artifact(folder/'spec.json'),script=artifact(spec['script']),single_call=True))
        watch=BASE/'kaggle-runs.json'; data=json.loads(watch.read_text())
        assert not any(r['ref']==spec['ref'] for r in data['runs'])
        data['runs'].append(dict(ref=spec['ref'],account=spec['account'],folder=str(folder),gpu=False))
        temp=watch.with_suffix('.tmp'); temp.write_text(json.dumps(data,indent=2)+'\n'); temp.replace(watch)
        session.operation='v20_create_private_cpu_once'
        with session.api.build_kaggle_client() as c: saved=c.kernels.kernels_api_client.save_kernel(request)
        put(folder/'submission.json',dict(ref=saved.ref,version=saved.version_number,kernel_id=saved.kernel_id,error=redact(saved.error or ''),invalid_kernels=list(saved.invalid_kernel_sources),invalid_datasets=list(saved.invalid_dataset_sources)))
        assert not saved.error and not saved.invalid_kernel_sources and not saved.invalid_dataset_sources
        actual_ref=saved.ref.removeprefix('/code/')
        assert saved.version_number==1 and actual_ref.startswith(spec['account']+'/')
        req=ApiGetKernelRequest(); req.user_name,req.kernel_slug=actual_ref.split('/')
        session.operation='v20_verify_private_cpu_identity'
        with session.api.build_kaggle_client() as c: remote=c.kernels.kernels_api_client.get_kernel(req)
        meta=remote.metadata
        assert meta.is_private and not meta.enable_gpu and not meta.enable_tpu
        assert hashlib.sha256(remote.blob.source.encode()).hexdigest()==spec['script_sha256']
        assert meta.docker_image==IMAGE, 'Image differs; worker must remain inventory-only'
        result.update(status='SUBMITTED_VERIFIED_PRIVATE_CPU',ref=actual_ref,image=meta.docker_image)
    except BaseException as e:
        result.update(status='BLOCKED_RECONCILE_NO_RESUBMIT',error_type=type(e).__name__,message=redact(str(e)),http_status=getattr(e,'status',None))
    finally:
        if session: session.close()
        put(folder/'submission-result.json',result)
        registry(dict(run_id=folder.name,utc=now(),kind='cpu_kaggle',account=spec['account'],ref=spec['ref'],status=result['status'],t4_hours=0,evidence=artifact(folder/'submission-result.json')))
    print(json.dumps(result),flush=True)

def poll(folder,spec,collect,metadata_only=False):
    # Kaggle derives a new kernel slug from its title, even with slug supplied.
    saved=json.loads((folder/'submission.json').read_text())
    rejected_path=folder/'rejected-no-job.json'
    if rejected_path.exists():
        rejection=json.loads(rejected_path.read_text())
        assert rejection['status']=='REJECTED_NO_JOB'
        assert not saved['ref'] and saved['kernel_id']==0 and saved['version']==0
        assert artifact(folder/'submission.json')==rejection['original_submission']
        assert rejection['ref']==spec['ref']
        print(json.dumps(dict(utc=now(),ref=spec['ref'],status='REJECTED_NO_JOB',remote_calls=0)),flush=True)
        return
    spec=dict(spec,ref=saved['ref'].removeprefix('/code/'))
    assert spec['ref'].startswith(spec['account']+'/')
    dest=folder/'polls'/now().replace(':',''); dest.mkdir(parents=True)
    session=None
    http=None
    try:
        session=Session(spec['account'],dest,{'GetKernelSessionStatus','ListKernelSessionOutput'},read_only_account_lock=True)
        session.operation='v20_status_only'
        status=session.api.kernels_status(spec['ref']).status.name
        row=dict(utc=now(),ref=spec['ref'],status=status)
        put(dest/'status.json',row)
        tmp=folder/'latest-status.tmp'; tmp.write_text(json.dumps(row)+'\n'); tmp.replace(folder/'latest-status.json')
        last_account_poll = 0.0
        def refresh_account():
            # Status and collection remain serialized under the same account lock.
            nonlocal last_account_poll
            if time.monotonic()-last_account_poll < 180:
                return
            for item in json.loads((BASE/'kaggle-runs.json').read_text())['runs']:
                if item['account'] != spec['account']:
                    continue
                peer = Path(item['folder'])
                if not (peer/'submission.json').exists():
                    continue
                previous = json.loads((peer/'latest-status.json').read_text()) if (peer/'latest-status.json').exists() else {}
                if previous.get('status') in ('COMPLETE','ERROR','CANCELLED'):
                    continue
                if (peer/'rejected-no-job.json').exists():
                    rejection=json.loads((peer/'rejected-no-job.json').read_text())
                    assert rejection['status']=='REJECTED_NO_JOB'
                    assert artifact(peer/'submission.json')==rejection['original_submission']
                    continue
                identity = json.loads((peer/'submission.json').read_text())['ref'].removeprefix('/code/')
                session.operation = 'v21_serialized_status_during_collection'
                current = dict(utc=now(), ref=identity, status=session.api.kernels_status(identity).status.name)
                observation = peer/'polls'/('collection-monitor-'+now().replace(':',''))
                put(observation/'status.json',current)
                temp = peer/'latest-status.tmp'
                temp.write_text(json.dumps(current)+'\n'); temp.replace(peer/'latest-status.json')
            last_account_poll = time.monotonic()
        receipt=folder/('summary-collection.json' if metadata_only=='summary' else 'metadata-collection.json' if metadata_only else 'collection.json')
        if collect and status in ('COMPLETE','ERROR','CANCELLED') and not receipt.exists():
            from kagglesdk.kernels.types.kernels_api_service import ApiListKernelSessionOutputRequest
            req=ApiListKernelSessionOutputRequest(); req.user_name,req.kernel_slug=spec['ref'].split('/')
            output=folder/'collected'; output.mkdir(exist_ok=True); files=[]; logs=[]
            http=session.requests.Session()
            refresh_account()
            while True:
                session.operation='v20_list_terminal_outputs'
                with session.api.build_kaggle_client() as c: listing=c.kernels.kernels_api_client.list_kernel_session_output(req)
                logs.append(listing.log or '')
                (output/'kernel.redacted.log').write_text(redact('\n'.join(logs)))
                for entry in listing.files:
                    rel=Path(entry.file_name); assert not rel.is_absolute() and '..' not in rel.parts
                    if metadata_only and rel.suffix not in ('.json','.jsonl','.txt','.log'): continue
                    if metadata_only=='summary' and len(rel.parts)>2: continue
                    url=urlsplit(entry.url)
                    assert url.scheme=='https' and (url.hostname=='www.kaggleusercontent.com' or url.hostname.endswith(('.googleusercontent.com','.googleapis.com')))
                    session.storage_hosts.add(url.hostname); session.operation='v20_collect_terminal_output'
                    target=output/rel; target.parent.mkdir(parents=True,exist_ok=True)
                    if not target.exists():
                        partial=target.with_name(target.name+'.download-partial')
                        if partial.exists():
                            partial.rename(partial.with_name(partial.name+'.interrupted-'+now().replace(':','')))
                        with http.get(entry.url,stream=True) as response:
                            assert response.status_code==200
                            with partial.open('xb') as f:
                                for block in response.iter_content(1024*1024):
                                    if block: f.write(block)
                            partial.replace(target)
                    files.append(dict(path=str(target),sha256=sha(target),bytes=target.stat().st_size))
                    refresh_account()
                if not listing.next_page_token: break
                req.page_token=listing.next_page_token
            (output/'kernel.redacted.log').write_text(redact('\n'.join(logs)))
            put(receipt,dict(utc=now(),status=status,files=files,metadata_only=metadata_only))
        print(json.dumps(row),flush=True)
    finally:
        if http: http.close()
        if session: session.close()

def main():
    p=argparse.ArgumentParser(); p.add_argument('action',choices=['submit','poll','collect','collect-json','collect-summary']); p.add_argument('folder')
    a=p.parse_args(); folder=Path(a.folder); spec=json.loads((folder/'spec.json').read_text())
    assert spec['account'] in ACCOUNTS and spec['ref'].startswith(spec['account']+'/')
    stop()
    if a.action=='submit': submit(folder,spec)
    else: poll(folder,spec,a.action.startswith('collect'),'summary' if a.action=='collect-summary' else a.action=='collect-json')

if __name__=='__main__': main()
