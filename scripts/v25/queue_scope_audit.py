"""Read-only, fully paginated SC203 latest-version status audit; no sessions cancelled."""
import json,sys,shutil
from pathlib import Path
from datetime import datetime,timezone
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'v24'))
from kaggle_access import authenticate,quota
from kagglesdk.kernels.types.kernels_api_service import ApiListKernelsRequest,KernelsListViewType,ApiGetKernelRequest

owner=sys.argv[1];assert owner in ['lquangnhtt','aajayagh']
assert not Path('STOP').exists() and not Path('../../STOP').exists() and shutil.disk_usage('.').free>=50_000_000_000
api=authenticate(owner);refs=set();dropped=0
for page in range(1,31):
    q=ApiListKernelsRequest();q.group=KernelsListViewType.PROFILE;q.search='sc203';q.user=owner;q.page=page;q.page_size=100
    with api.build_kaggle_client() as client:rows=client.kernels.kernels_api_client.list_kernels(q).kernels or []
    for r in rows:
        if not r.ref.startswith(owner+'/sc203-'):dropped+=1;continue
        refs.add(r.ref)
    if not rows:break
else:raise RuntimeError('Pagination incomplete; no global claim')
out=dict(account=owner,observed_utc=datetime.now(timezone.utc).isoformat(),pages=page,refs_listed=len(refs),refs_checked=0,dropped_out_of_scope=dropped,
    quota=quota(api),active=[],terminal_counts={},scope='latest notebook versions only; not an inventory of all live sessions',mutations=0)
for ref in sorted(refs):
    try:s=api.kernels_status(ref)
    except Exception as error:
        out['error']=dict(error_type=type(error).__name__,http_status=getattr(getattr(error,'response',None),'status_code',None))
        out['status']='INCOMPLETE_PLATFORM_ERROR';break
    status=s.status.name;out['refs_checked']+=1
    if status in ['QUEUED','RUNNING','CANCEL_REQUESTED']:
        q=ApiGetKernelRequest();q.user_name,q.kernel_slug=ref.split('/')
        with api.build_kaggle_client() as client:m=client.kernels.kernels_api_client.get_kernel(q).metadata
        out['active'].append(dict(ref=ref,status=status,gpu=m.enable_gpu,private=m.is_private))
    else:out['terminal_counts'][status]=out['terminal_counts'].get(status,0)+1
target=Path('outputs/v25/provenance')/('queue_full_scope_'+owner+'_20261116.json')
out.setdefault('status','COMPLETE_LATEST_VERSION_AUDIT')
assert not target.exists();target.write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out),flush=True)
