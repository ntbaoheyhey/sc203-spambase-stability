"""Read only the four authorized teammate kernels and the two approved quotas."""
from common import *
from remote import Session
from quota_sdk import fetch_quota
from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest, ApiListKernelSessionOutputRequest


def main():
    ctx=launch('reconcile-gpu-budget','scripts/v16/reconcile_gpu_budget.py',device='network',
        parameters={'new_submissions':0,'kernel_refs':[f'aajayagh/sonicmaster-1400-infer-{k}' for k in range(1,5)]})
    dest=OUT/'gpu-budget';dest.mkdir();local=OUT/'local-only/gpu-budget';local.mkdir()
    ledger_paths=[V8/'budget-ledger-accounts.jsonl',Path('registry/v15-gpu-ledger.jsonl')]
    prior=[json.loads(l) for p in ledger_paths for l in p.read_text().splitlines() if l.strip()]
    assert all(r['account'] in ['aajayagh','lquangnhtt'] for r in prior)
    used={a:sum(r['t4_hours'] for r in prior if r['account']==a) for a in ['aajayagh','lquangnhtt']}
    put(dest/'intent.json',{'utc':now(),'prior_ledgers':[artifact(p) for p in ledger_paths],
        'prior_by_account':used,'read_only':True,'new_submissions':0})
    results=[];quotas={};session=None;failure=None
    try:
        session=Session('aajayagh',dest/'aajayagh',{'GetKernel','GetKernelSessionStatus','ListKernelSessionOutput','GetAcceleratorQuotaStatistics'})
        for k in range(1,5):
            stop();ref=f'aajayagh/sonicmaster-1400-infer-{k}'
            req=ApiGetKernelRequest();req.user_name,req.kernel_slug=ref.split('/')
            session.operation='read_authorized_run1400_metadata'
            with session.api.build_kaggle_client() as client:r=client.kernels.kernels_api_client.get_kernel(req)
            assert r.metadata.is_private and r.metadata.machine_shape=='NvidiaTeslaT4'
            meta=r.metadata.to_dict();put(local/f'k{k}-metadata.json',meta)
            session.operation='read_authorized_terminal_status';status=session.api.kernels_status(ref).status.name
            assert status=='COMPLETE'
            req=ApiListKernelSessionOutputRequest();req.user_name,req.kernel_slug=ref.split('/');req.page_size=1
            session.operation='read_existing_session_log_for_runtime'
            with session.api.build_kaggle_client() as client:listing=client.kernels.kernels_api_client.list_kernel_session_output(req)
            log=listing.log or '';p=local/f'k{k}.log';p.write_text(log)
            times=[float(x) for x in re.findall(r'"time"\s*:\s*([0-9.]+)',log)]
            assert times and max(times)>0
            seconds=max(times)
            # The public SDK has no billed duration field. Reserve two T4s plus
            # 10 minutes of startup/finalization; do not label this an actual bill.
            previous=[r for r in prior if r.get('kernel')==ref or ref in str(r.get('ref',''))]
            row={'kernel':ref,'version':meta['currentVersionNumber'],'status':status,
                'last_run_utc':meta['lastRunTime'],'logged_runtime_seconds':seconds,
                'already_in_prior_ledger':bool(previous),'assumed_allocated_t4_count':2,
                'extra_startup_finalization_margin_seconds':600,
                'reservation_t4_hours':0 if previous else 2*(seconds+600)/3600,
                'billed_runtime_exact':False,'metadata':artifact(local/f'k{k}-metadata.json'),'log':artifact(p)}
            results.append(row);put(dest/f'k{k}.json',row)
        session.operation='fresh_aajayagh_quota';q=fetch_quota(session.api);g=q.gpu_quota
        quotas['aajayagh']={'utc':now(),'used_hours':g.time_used.total_seconds()/3600,
            'reserved_hours':g.time_reserved.total_seconds()/3600,'total_hours':g.total_time_allowed.total_seconds()/3600,
            'available_hours':(g.total_time_allowed-g.time_used-g.time_reserved).total_seconds()/3600,'reset_utc':str(q.quota_refresh_time)}
        session.close();session=None
        session=Session('lquangnhtt',dest/'lquangnhtt',{'GetAcceleratorQuotaStatistics'})
        session.operation='fresh_lquangnhtt_quota';q=fetch_quota(session.api);g=q.gpu_quota
        quotas['lquangnhtt']={'utc':now(),'used_hours':g.time_used.total_seconds()/3600,
            'reserved_hours':g.time_reserved.total_seconds()/3600,'total_hours':g.total_time_allowed.total_seconds()/3600,
            'available_hours':(g.total_time_allowed-g.time_used-g.time_reserved).total_seconds()/3600,'reset_utc':str(q.quota_refresh_time)}
    except BaseException as e:failure={'type':type(e).__name__,'http_status':getattr(e,'status',None),'message':redact(str(e))}
    finally:
        if session:session.close()
    result={'utc':now(),'status':'PASS_WITH_PROVISIONAL_RESERVATION' if len(results)==4 and len(quotas)==2 else 'BLOCKED',
        'prior_by_account':used,'run1400':results,'quota':quotas,'error':failure,
        'total_prior_actual':sum(used.values()),'run1400_reservation':sum(r['reservation_t4_hours'] for r in results),
        'new_gpu_launched':False,'limitation':'SDK metadata/status expose no exact billed duration; log-derived reservation is explicitly conservative and provisional.'}
    result['total_budget_encumbered']=result['total_prior_actual']+result['run1400_reservation']
    put(dest/'result.json',result)
    if result['status'].startswith('PASS'):
        with Path('registry/v16-gpu-ledger.jsonl').open('a+') as f:
            fcntl.flock(f,fcntl.LOCK_EX);f.seek(0);existing=[json.loads(l) for l in f if l.strip()]
            for k,r in enumerate(results,1):
                entry={'entry_id':f'v16_run1400_k{k}_reservation','utc':now(),'account':'aajayagh',
                    'kind':'provisional_reservation','t4_hours':r['reservation_t4_hours'],**r}
                assert entry['entry_id'] not in [x['entry_id'] for x in existing]
                f.write(json.dumps(entry)+'\n')
            f.flush();os.fsync(f.fileno())
    record(ctx,'v16_gpu_budget_reconcile',[dest/'intent.json',dest/'result.json'],status=result['status'])
    print(json.dumps(result),flush=True)


if __name__=='__main__':main()
