"""Single private T4 submission with an exclusive controller and budget ledger."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
sys.path[:0] = ['scripts/v20', 'scripts/v16']
from common import now,put,artifact,sha,stop,redact
from remote_v20c import Session, ACCOUNTS
from quota_sdk import fetch_quota
from kaggle_job import IMAGE,BASE,registry

def gate(prior,new,reservation):
    # v20c authorization removes research caps; fresh real quota stays mandatory.
    assert prior>=0 and new>=0 and reservation>0
    return prior+new+reservation

def main():
    folder=Path(sys.argv[1]);spec=json.loads((folder/'spec.json').read_text())
    assert spec['gpu'] and spec['account'] in ACCOUNTS
    assert spec['ref'].startswith(spec['account']+'/')
    assert not (folder/'submission-intent.json').exists()
    prior=json.loads((folder/'submission-result.json').read_text())
    assert prior['error_type']=='BlockingIOError' and prior['http_status'] is None
    assert not (folder/'budget-gate.json').exists() and not (folder/'submission.json').exists()
    assert not list((folder/'submission-transport').glob('http-*.json'))
    assert not list((folder/'submission-transport').glob('identity.json'))
    assert not (folder/'submission-result-after-local-lock.json').exists()
    source=Path(spec['script']).read_text()
    assert sha(spec['script'])==spec['script_sha256']
    assert subprocess.check_output(['git','show','HEAD:'+spec['script']])==source.encode()
    if spec['account'] not in ('aajayagh','lquangnhtt'):
        mapping=json.loads(Path(spec['asset_mapping']).read_text())
        assert mapping['account']==spec['account'] and mapping['status']=='verified_private'
        assert all(ref in mapping['dataset_sources'] for ref in spec['datasets'])
        for receipt in mapping['receipts']:
            assert artifact(receipt['path'])==receipt
    ledger=Path('registry/v20-gpu-ledger.jsonl')
    historical=[Path('outputs/v8_20261107T051659Z/budget-ledger-accounts.jsonl'),
        Path('registry/v15-gpu-ledger.jsonl'),Path('registry/v16-gpu-ledger.jsonl')]
    session=None;result=dict(utc=now(),ref=spec['ref'],resubmit_allowed=False)
    try:
        session=Session(spec['account'],folder/'submission-transport',
            {'GetAcceleratorQuotaStatistics','SaveKernel','GetKernel'})
        reservation=2*(spec['timeout_s']+600)/3600
        prior=sum(json.loads(l)['t4_hours'] for p in historical for l in p.read_text().splitlines() if l.strip())
        with ledger.open('a+') as f:
            fcntl.flock(f,fcntl.LOCK_EX);f.seek(0)
            entries=[json.loads(l) for l in f if l.strip()]
            assert not any(r['entry_id']==folder.name+'-reservation' for r in entries)
            new=sum(r['t4_hours'] for r in entries)
            total=gate(prior,new,reservation)
            session.operation='v20_gpu_fresh_quota'
            q=fetch_quota(session.api).gpu_quota
            available=(q.total_time_allowed-q.time_used-q.time_reserved).total_seconds()/3600
            assert available>=reservation
            budget=dict(utc=now(),historical=prior,new_before=new,reservation_t4_hours=reservation,
                total_after=total,new_after=new+reservation,limits='real weekly account quota only; v20c',
                quota_used=q.time_used.total_seconds()/3600,quota_reserved=q.time_reserved.total_seconds()/3600,
                available_hours=available,timeout_s=spec['timeout_s'],allocated_t4_max=2,finalization_margin_s=600)
            put(folder/'budget-gate.json',budget);stop()
            entry=dict(entry_id=folder.name+'-reservation',utc=now(),kind='reservation',
                account=spec['account'],kernel=spec['ref'],t4_hours=reservation,
                running_total_t4_hours=total,
                evidence=artifact(folder/'budget-gate.json'))
            f.write(json.dumps(entry)+chr(10));f.flush();os.fsync(f.fileno())
        from kagglesdk.kernels.types.kernels_api_service import ApiSaveKernelRequest,ApiGetKernelRequest
        req=ApiSaveKernelRequest();req.slug=spec['ref'];req.new_title=spec['title'];req.text=source
        req.language='python';req.kernel_type='script';req.is_private=True
        req.enable_gpu=True;req.enable_tpu=False;req.enable_internet=True
        req.machine_shape='NvidiaTeslaT4';req.session_timeout_seconds=spec['timeout_s']
        req.docker_image=IMAGE;req.docker_image_pinning_type='original'
        req.dataset_data_sources=spec['datasets'];req.kernel_data_sources=spec['kernels'];req.competition_data_sources=[]
        put(folder/'submission-intent.json',dict(utc=now(),single_call=True,spec=artifact(folder/'spec.json'),budget=artifact(folder/'budget-gate.json')))
        watch=BASE/'kaggle-runs.json';data=json.loads(watch.read_text())
        assert not any(r['ref']==spec['ref'] for r in data['runs'])
        data['runs'].append(dict(ref=spec['ref'],account=spec['account'],folder=str(folder),gpu=True))
        tmp=watch.with_suffix('.tmp');tmp.write_text(json.dumps(data,indent=2)+chr(10));tmp.replace(watch)
        session.operation='v20_submit_authorized_private_t4_once'
        with session.api.build_kaggle_client() as c: saved=c.kernels.kernels_api_client.save_kernel(req)
        put(folder/'submission.json',dict(ref=saved.ref,version=saved.version_number,kernel_id=saved.kernel_id,
            error=redact(saved.error or ''),invalid_kernels=list(saved.invalid_kernel_sources),invalid_datasets=list(saved.invalid_dataset_sources)))
        assert not saved.error and not saved.invalid_kernel_sources and not saved.invalid_dataset_sources
        actual=saved.ref.removeprefix('/code/')
        assert saved.version_number==1 and actual.startswith(spec['account']+'/')
        get=ApiGetKernelRequest();get.user_name,get.kernel_slug=actual.split('/')
        session.operation='v20_verify_private_t4_identity'
        with session.api.build_kaggle_client() as c: remote=c.kernels.kernels_api_client.get_kernel(get)
        meta=remote.metadata
        assert meta.is_private and meta.enable_gpu and not meta.enable_tpu and meta.machine_shape=='NvidiaTeslaT4'
        assert meta.docker_image==IMAGE
        assert hashlib.sha256(remote.blob.source.encode()).hexdigest()==spec['script_sha256']
        result.update(status='SUBMITTED_VERIFIED_PRIVATE_T4',ref=actual,reserved_t4_hours=reservation)
    except BaseException as e:
        result.update(status='BLOCKED_RECONCILE_NO_RESUBMIT',error_type=type(e).__name__,message=redact(str(e)),http_status=getattr(e,'status',None))
    finally:
        if session: session.close()
        put(folder/'submission-result-after-local-lock.json',result)
        registry(dict(run_id=folder.name+'-after-local-lock',utc=now(),kind='gpu_kaggle',account=spec['account'],ref=result.get('ref',spec['ref']),
            status=result['status'],gpu_ledger=str(ledger),evidence=artifact(folder/'submission-result-after-local-lock.json')))
    print(json.dumps(result),flush=True)

if __name__=='__main__':main()
