"""One private validation GPU launch, hard cap and ledger reservation first."""
from common import *
from remote import Session
from quota_sdk import fetch_quota


def main():
    ctx=launch('submit-val64','scripts/v16/submit_val64.py',device='network',
        parameters={'account':'lquangnhtt','new_ws4_cap_t4_hours':1.0,'selection':False})
    folder=OUT/'kaggle-val64';assert not (folder/'submission-intent.json').exists()
    prep=read(folder/'prepared-v2.json');meta=prep['metadata']
    for key in ['script','spec']:assert sha(prep[key]['path'])==prep[key]['sha256']
    paths=[V8/'budget-ledger-accounts.jsonl',Path('registry/v15-gpu-ledger.jsonl'),Path('registry/v16-gpu-ledger.jsonl')]
    entries=[json.loads(l) for p in paths for l in p.read_text().splitlines() if l.strip()]
    total=sum(r['t4_hours'] for r in entries)
    assert not any(r.get('entry_id')=='v16_ws4_val64_reservation' for r in entries)
    assert total+1<=58
    session=None;outcome={'utc':now(),'kernel':meta['id'],'resubmit_allowed':False}
    try:
        session=Session('lquangnhtt',folder/'transport',
            {'GetAcceleratorQuotaStatistics','GetDataset','ListDatasetFiles','SaveKernel','GetKernel'})
        session.operation='fresh_quota_before_ws4_val_launch';q=fetch_quota(session.api);g=q.gpu_quota
        available=(g.total_time_allowed-g.time_used-g.time_reserved).total_seconds()/3600
        assert available>=2
        from kagglesdk.datasets.types.dataset_api_service import ApiGetDatasetRequest
        for i,ref in enumerate(meta['datasets']):
            req=ApiGetDatasetRequest();req.owner_slug,req.dataset_slug=ref.split('/')
            session.operation='verify_existing_authorized_private_val_input'
            with session.api.build_kaggle_client() as client:r=client.datasets.dataset_api_client.get_dataset(req)
            assert r.is_private and r.ref==ref
            listing=session.api.dataset_list_files(ref,page_size=100);assert not listing.next_page_token
            put(folder/('dataset-'+str(i)+'.json'),{'utc':now(),'ref':ref,'private':True,
                'files':[{'name':f.name,'bytes':f.total_bytes} for f in listing.dataset_files]})
        put(folder/'budget-gate.json',{'utc':now(),'status':'PASS','prior_ledgers':[artifact(p) for p in paths],
            'total_encumbered_before':total,'new_reservation_t4_hours':1.0,'total_after':total+1,
            'available_account_hours':available,'worker_timeout_s':900,'session_timeout_s':1200,
            'allocated_t4_max':2,'startup_finalization_margin_s':600,'ws4_cap_t4_hours':1.0})
        from kagglesdk.kernels.types.kernels_api_service import ApiSaveKernelRequest,ApiGetKernelRequest
        req=ApiSaveKernelRequest();req.slug=meta['id'];req.new_title=meta['title']
        req.text=Path(prep['script']['path']).read_text();req.language='python';req.kernel_type='script'
        req.is_private=True;req.enable_gpu=True;req.enable_tpu=False;req.enable_internet=True
        req.machine_shape='NvidiaTeslaT4';req.session_timeout_seconds=1200
        req.dataset_data_sources=meta['datasets'];req.kernel_data_sources=[];req.competition_data_sources=[]
        stop()
        ledger=Path('registry/v16-gpu-ledger.jsonl')
        entry={'entry_id':'v16_ws4_val64_reservation','utc':now(),'account':'lquangnhtt',
            'kind':'reservation','t4_hours':1.0,'kernel':meta['id'],'scope':'WS4 official_val generation',
            'budget_gate':artifact(folder/'budget-gate.json')}
        with ledger.open('a') as f:
            fcntl.flock(f,fcntl.LOCK_EX);f.write(json.dumps(entry)+chr(10));f.flush();os.fsync(f.fileno())
        put(folder/'submission-intent.json',{'utc':now(),'kernel':meta['id'],'script':prep['script'],
            'spec':prep['spec'],'private':True,'machine_shape':'NvidiaTeslaT4','session_timeout_seconds':1200,
            'budget_gate':artifact(folder/'budget-gate.json'),'single_call':True})
        session.operation='submit_private_official_val_once'
        with session.api.build_kaggle_client() as client:r=client.kernels.kernels_api_client.save_kernel(req)
        submitted={'utc':now(),'ref':r.ref,'version':r.version_number,'kernel_id':r.kernel_id,
            'error':redact(r.error or ''),'invalid_dataset_sources':list(r.invalid_dataset_sources)}
        put(folder/'submission.json',submitted)
        assert not submitted['error'] and not submitted['invalid_dataset_sources']
        assert submitted['version']==1 and submitted['ref'].removeprefix('/code/')==meta['id']
        verify=ApiGetKernelRequest();verify.user_name,verify.kernel_slug=meta['id'].split('/')
        session.operation='verify_new_private_val_kernel'
        with session.api.build_kaggle_client() as client:r=client.kernels.kernels_api_client.get_kernel(verify)
        assert r.metadata.is_private and r.metadata.enable_gpu and not r.metadata.enable_tpu
        assert r.metadata.machine_shape=='NvidiaTeslaT4'
        assert hashlib.sha256(r.blob.source.encode()).hexdigest()==prep['script']['sha256']
        put(folder/'identity-verified.json',{'utc':now(),'ref':r.metadata.ref,'private':True,
            'machine_shape':r.metadata.machine_shape,'script_sha256':prep['script']['sha256']})
        outcome['status']='submitted_verified_private'
    except BaseException as e:
        outcome.update(status='blocked_reconcile_no_resubmit',error_type=type(e).__name__,
            http_status=getattr(e,'status',None),message=redact(str(e)),
            operation=session.operation if session else 'local_preflight')
    finally:
        if session:session.close()
        outcome['utc']=now();put(folder/'submission-outcome.json',outcome)
        record(ctx,'v16_submit_val64',[folder/'submission-outcome.json'],status=outcome['status'],split='official_val',seed=0)
    print(json.dumps(outcome),flush=True)


if __name__=='__main__':main()
