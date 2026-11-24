"""One prospective allocation-only recovery, within total WS4 two-T4-hour cap."""
from common import *
from remote import Session
from second_model_quota_sdk import fetch_quota
from submit_apollo_gpu import build_request

ctx=launch('apollo-allocator-submit','scripts/v15/submit_apollo_allocator.py',device='network')
folder=OUT/'second-model/gpu-attempt-a2';old=OUT/'second-model/gpu-attempt-a1'
assert not (folder/'submission-intent.json').exists()
prepared=read(folder/'prepared.json')
for key in ['script','metadata','spec','recovery_lock']:assert sha(prepared[key]['path'])==prepared[key]['sha256']
assert subprocess.check_output(['git','show','HEAD:docs/v15/WS4_ALLOCATOR_RECOVERY.md']) == Path(prepared['recovery_lock']['path']).read_bytes()
meta=read(folder/'kernel-metadata.json');ref=meta['id'];assert meta['is_private']
request=build_request(meta,Path(prepared['script']['path']).read_text())
rows=[json.loads(l) for p in [V8/'budget-ledger-accounts.jsonl',Path('registry/v15-gpu-ledger.jsonl')] for l in p.read_text().splitlines() if l]
used={a:sum(r['t4_hours'] for r in rows if r['account']==a) for a in ['aajayagh','lquangnhtt']}
ws4=sum(r['t4_hours'] for r in rows if r.get('entry_id','').startswith('v15_apollo'))
session=None;result={'utc':now(),'kernel':ref,'expected_version':2,'resubmit_allowed':False}
try:
    session=Session('lquangnhtt',folder/'transport',{'GetAcceleratorQuotaStatistics','GetKernelSessionStatus','SaveKernel','GetKernel'})
    session.operation='verify_previous_version_terminal'
    assert session.api.kernels_status(ref).status.name=='COMPLETE'
    session.operation='fresh_quota_for_memory_recovery'
    q=fetch_quota(session.api);g=q.gpu_quota
    quota={'utc':now(),'total_hours':g.total_time_allowed.total_seconds()/3600,'used_hours':g.time_used.total_seconds()/3600,
        'reserved_hours':g.time_reserved.total_seconds()/3600,'available_hours':(g.total_time_allowed-g.time_used-g.time_reserved).total_seconds()/3600,'refresh_utc':str(q.quota_refresh_time)}
    put(folder/'quota-before.json',quota)
    other=read(folder/'quota-aajayagh.json')
    assert dt.datetime.now(dt.timezone.utc)-dt.datetime.fromisoformat(other['utc'])<dt.timedelta(minutes=15)
    assert quota['available_hours']>other['available_hours']
    margin=1.25*1.5
    assert sum(used.values())+margin<=58 and used['lquangnhtt']+margin<=quota['total_hours']-1
    assert quota['available_hours']>=margin+1 and ws4+margin<=2
    put(folder/'budget-gate.json',{'utc':now(),'decision':'PASS','by_account_before':used,'total_before':sum(used.values()),
        'estimate_t4_hours':1.5,'margin_estimate':margin,'total_projected':sum(used.values())+margin,
        'account_cap':quota['total_hours']-1,'ws4_spent':ws4,'ws4_projected':ws4+margin,'ws4_cap':2,
        'fresh_quota':quota,'other_account_fresh_quota':other})
    stop()
    put(folder/'submission-intent.json',{'utc':now(),'kernel':ref,'expected_version':2,'private':True,'script':prepared['script'],
        'operation':'one new SaveKernel for allocator recovery; not resending first intent','budget_gate':artifact(folder/'budget-gate.json')})
    session.operation='submit_private_allocator_recovery_once'
    with session.api.build_kaggle_client() as client:r=client.kernels.kernels_api_client.save_kernel(request)
    receipt={'utc':now(),'ref':r.ref,'version':r.version_number,'url':r.url,'error':redact(r.error or ''),'invalid_dataset_sources':list(r.invalid_dataset_sources)}
    put(folder/'submission.json',receipt)
    assert not r.error and not r.invalid_dataset_sources and r.version_number==2 and r.ref.removeprefix('/code/')==ref
    from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest
    verify=ApiGetKernelRequest();verify.user_name,verify.kernel_slug=ref.split('/')
    session.operation='verify_private_allocator_version'
    with session.api.build_kaggle_client() as client:r=client.kernels.kernels_api_client.get_kernel(verify)
    digest=hashlib.sha256(r.blob.source.encode()).hexdigest()
    assert r.metadata.is_private and r.metadata.machine_shape=='NvidiaTeslaT4' and digest==prepared['script']['sha256']
    put(folder/'identity-verified.json',{'utc':now(),'kernel':ref,'version':2,'status':'verified_private','script_sha256':digest})
    result['status']='submitted_verified_private'
except BaseException as error:
    result.update(status='blocked_reconcile_no_resubmit',error_type=type(error).__name__,http_status=getattr(error,'status',None),message=redact(str(error)))
finally:
    if session:session.close()
    put(folder/'submission-outcome.json',result);record(ctx,'v15_apollo_allocator_submission',list(folder.glob('*.json')),status=result['status'])
print(json.dumps(result))
