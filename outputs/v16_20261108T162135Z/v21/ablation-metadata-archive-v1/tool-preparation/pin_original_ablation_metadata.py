"""Pin original terminal metadata inventories and result bytes without scoring."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from urllib.parse import urlsplit
sys.path[:0]=['scripts/v21','scripts/v20','scripts/v16']
from phase_r_step import reenter,progress,checkpoint,read,sha,utc
from remote_v20c import Session
from common import redact

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('names',nargs='+')
args=p.parse_args()
base=Path('outputs/v16_20261108T162135Z/v20b')
root=base.parent/'v21/ablation-metadata-archive-v1'
os.environ['KAGGLE_CONFIG_DIR']=str(Path.home()/'.config/sc203')
from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest,ApiListKernelSessionOutputRequest
for name in args.names:
    docs=reenter()
    folder=base/name
    spec=read(folder/'spec.json');saved=read(folder/'submission.json')
    assert name in {'ablation-score-1-'+str(i) for i in range(1, 5)}
    assert not (folder/'metadata-collection.json').exists()
    active=subprocess.check_output(['ps','-axo','command'],text=True)
    assert not any('collect-json' in line and str(folder) in line
                   and ' -lc ' not in line for line in active.splitlines()),'Preserve active collector'
    dest=root/'sources'/name
    assert not dest.exists(),'Reconcile existing archive-source receipt before another collection'
    progress('PRE-STEP R/original metadata archive inventory '+name+': authority=Phase R collection and AUTHORIZATION.md fix-3; duplicate check=terminal original owner, no metadata receipt or live collector; account='+spec['account']+', CPU/GPU=0. Read only original status, source identity, metadata listing and result bytes; no metric or audio transfer.')
    dest.mkdir(parents=True)
    session=None
    result=dict(utc=utc(),name=name,documents=docs,new_jobs=0,metric_calls=0,gpu_hours=0, account=spec['account'])
    try:
        session=Session(spec['account'],dest/'transport',{'GetKernel','GetKernelSessionStatus','ListKernelSessionOutput'},read_only_account_lock=True)
        ref=saved['ref'].removeprefix('/code/')
        session.operation='v21_pin_original_terminal_source'
        assert session.api.kernels_status(ref).status.name=='COMPLETE'
        req=ApiGetKernelRequest();req.user_name,req.kernel_slug=ref.split('/')
        with session.api.build_kaggle_client() as client:
            remote=client.kernels.kernels_api_client.get_kernel(req)
        import hashlib
        assert remote.metadata.is_private and remote.metadata.current_version_number == saved['version']
        assert hashlib.sha256(remote.blob.source.encode()).hexdigest()==spec['script_sha256']
        query=ApiListKernelSessionOutputRequest();query.user_name,query.kernel_slug=ref.split('/')
        files=[];logs=[];summary=None
        while True:
            session.operation='v21_list_original_metadata'
            with session.api.build_kaggle_client() as client:
                listing=client.kernels.kernels_api_client.list_kernel_session_output(query)
            logs.append(listing.log or '')
            for item in listing.files:
                rel=Path(item.file_name)
                assert not rel.is_absolute() and '..' not in rel.parts
                if rel.suffix not in ('.json','.jsonl','.txt','.log'):continue
                # File size is recorded from the listing; exact bytes are pinned below in the export.
                files.append(dict(path=rel.as_posix()))
                if rel.as_posix()=='ablation-scored/result.json':
                    assert summary is None
                    url=urlsplit(item.url)
                    assert url.scheme=='https' and (url.hostname=='www.kaggleusercontent.com' or url.hostname.endswith(('.googleusercontent.com','.googleapis.com')))
                    session.storage_hosts.add(url.hostname);session.operation='v21_collect_original_summary'
                    with session.requests.Session() as http:
                        with http.get(item.url,stream=True) as response:
                            assert response.status_code==200
                            path=dest/'original-result.json'
                            with path.open('xb') as stream:
                                for block in response.iter_content(1024*1024):
                                    if block:stream.write(block)
                    summary=read(path)
            if not listing.next_page_token:break
            query.page_token=listing.next_page_token
        assert summary is not None and summary['status']=='COMPLETE'
        assert summary['official_split']=='train' and summary['sources']==5
        assert len({item['path'] for item in files})==len(files)
        (dest/'kernel.redacted.log').write_text(redact('\n'.join(logs)))
        result.update(status='PINNED_ORIGINAL_METADATA_INVENTORY',ref=ref,kernel_id=saved['kernel_id'],
            version=saved['version'],script_sha256=spec['script_sha256'],private=True,
            files=sorted(files,key=lambda x:x['path']),
            original_result=dict(path=str(dest/'original-result.json'),sha256=sha(dest/'original-result.json')),
            original_log_sha256=sha(dest/'kernel.redacted.log'),selection=False,audio_downloaded=False)
    except Exception as exc:
        result.update(status='PARKED_ORIGINAL_INVENTORY_DIAGNOSE',error_type=type(exc).__name__,message=redact(str(exc)))
    finally:
        if session:session.close()
    (dest/'receipt.json').write_text(json.dumps(result,indent=2)+'\n')
    if result['status'].startswith('PARKED'):
        with Path('docs/v21/BLOCKED.md').open('a') as stream:
            stream.write('\n## '+utc()+' — codec metadata archive inventory parked\n\n- Item: '+name+'.\n- Evidence: `'+str(dest/'receipt.json')+'`.\n- Attempts: one read-only original inventory.\n- Next alternative: diagnose retained transport, then original serialized collect-json or another allowed private export.\n- User decision: none; original scores remain unchanged.\n')
    progress('RESULT R/original metadata inventory '+name+': '+result['status']+'; evidence='+str(dest/'receipt.json'))
    checkpoint('v21 pin original codec metadata '+name,
        'Prepare a private CPU archive of only these exact original metadata bytes; no scorer is rerun, no new audio, and all existing source identities remain unchanged.',
        [dest]+(['docs/v21/BLOCKED.md'] if result['status'].startswith('PARKED') else []))
    print(json.dumps(dict(name=name,status=result['status'],metadata_files=len(result.get('files',[])))),flush=True)
