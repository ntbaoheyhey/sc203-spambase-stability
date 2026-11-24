"""Submit one private CPU notebook; never resubmit an unknown create state."""
from common import *
from remote import Session
from quota_sdk import fetch_quota


def build_request(meta,source):
    from kagglesdk.kernels.types.kernels_api_service import ApiSaveKernelRequest
    r=ApiSaveKernelRequest()
    r.slug=meta['id'];r.new_title=meta['title'];r.text=source
    r.language='python';r.kernel_type='script';r.is_private=True
    r.enable_gpu=False;r.enable_tpu=False;r.enable_internet=True
    r.session_timeout_seconds=meta['session_timeout_seconds']
    r.dataset_data_sources=[];r.competition_data_sources=[]
    r.kernel_data_sources=meta['kernel_sources']
    return r


def main():
    ctx=launch('submit-kaggle-cpu-parity','scripts/v16/submit_kaggle_parity.py',device='network',
        parameters={'account':'aajayagh','new_gpu_hours':0,'read_baseline_only':True})
    folder=OUT/'kaggle-cpu-parity';assert not (folder/'submission-intent.json').exists()
    prep=read(folder/'prepared.json');meta=prep['metadata']
    assert sha(prep['script']['path'])==prep['script']['sha256']
    req=build_request(meta,Path(prep['script']['path']).read_text())
    assert req.is_private and not req.enable_gpu and not req.enable_tpu
    paths=[V8/'budget-ledger-accounts.jsonl',Path('registry/v15-gpu-ledger.jsonl'),Path('registry/v16-gpu-ledger.jsonl')]
    entries=[json.loads(l) for p in paths for l in p.read_text().splitlines() if l.strip()]
    total=sum(r['t4_hours'] for r in entries);assert total<58
    session=None;outcome={'utc':now(),'kernel':meta['id'],'resubmit_allowed':False}
    try:
        session=Session('aajayagh',folder/'transport',
            {'IntrospectToken','GetAcceleratorQuotaStatistics','SaveKernel','GetKernel'},cpu_parity_lock=True)
        session.operation='fresh_quota_before_cpu_only_launch'
        q=fetch_quota(session.api);g=q.gpu_quota
        put(folder/'budget-gate.json',{'utc':now(),'ledger_inputs':[artifact(p) for p in paths],
            'total_encumbered_before':total,'new_t4_hours':0,'enable_gpu':False,'enable_tpu':False,
            'available_hours':(g.total_time_allowed-g.time_used-g.time_reserved).total_seconds()/3600})
        put(folder/'submission-intent.json',{'utc':now(),'kernel':meta['id'],'script':prep['script'],
            'private':True,'gpu':False,'tpu':False,'kernel_sources':meta['kernel_sources'],
            'single_call':True,'new_methods_scored':False,'budget_gate':artifact(folder/'budget-gate.json')})
        session.operation='create_private_cpu_parity_once'
        with session.api.build_kaggle_client() as client:response=client.kernels.kernels_api_client.save_kernel(req)
        submitted={'utc':now(),'ref':response.ref,'version':response.version_number,
            'kernel_id':response.kernel_id,'error':redact(response.error or ''),
            'invalid_kernel_sources':list(response.invalid_kernel_sources)}
        put(folder/'submission.json',submitted)
        assert not submitted['error'] and not submitted['invalid_kernel_sources']
        assert submitted['version']==1 and submitted['ref'].removeprefix('/code/')==meta['id']
        from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest
        verify=ApiGetKernelRequest();verify.user_name,verify.kernel_slug=meta['id'].split('/')
        session.operation='verify_new_private_cpu_notebook'
        with session.api.build_kaggle_client() as client:r=client.kernels.kernels_api_client.get_kernel(verify)
        assert r.metadata.is_private and not r.metadata.enable_gpu and not r.metadata.enable_tpu
        assert hashlib.sha256(r.blob.source.encode()).hexdigest()==prep['script']['sha256']
        put(folder/'identity-verified.json',{'utc':now(),'private':True,'gpu':False,'tpu':False,
            'ref':r.metadata.ref,'version':r.metadata.current_version_number,'script_sha256':prep['script']['sha256']})
        outcome['status']='submitted_verified_private_cpu'
    except BaseException as e:
        outcome.update(status='blocked_reconcile_no_resubmit',error_type=type(e).__name__,
            http_status=getattr(e,'status',None),message=redact(str(e)),
            operation=session.operation if session else 'local_preflight')
    finally:
        if session:session.close()
        outcome['utc']=now();put(folder/'submission-outcome.json',outcome)
        record(ctx,'v16_submit_kaggle_cpu_parity',[folder/'submission-outcome.json'],status=outcome['status'])
    print(json.dumps(outcome),flush=True)


if __name__=='__main__':main()
