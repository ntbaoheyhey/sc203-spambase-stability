from common import *
from remote import Session
import contextlib,io
ctx=launch('s1-owner-list-endpointfix','scripts/v15/list_s1_endpointfix.py');stop()
dest=OUT/'s1-reconcile/owner-list-endpointfix';session=None
result={'utc':now(),'account':'aajayagh','target_ref':'aajayagh/sc203-v14-inputs-s1-20261107','operation':'dataset_list(mine=True), paginated until empty','create_calls':0}
try:
    session=Session('aajayagh',dest,{'ListDatasets'});session.operation='owner_dataset_list'
    items=[];pages=[]
    for page in range(1,101):
        stop()
        with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
            datasets=session.api.dataset_list(mine=True,page=page)
        rows=[{'ref':d.ref,'private':d.is_private,'bytes':d.total_bytes,'version':d.current_version_number} for d in datasets]
        put(dest/('page-'+str(page)+'.json'),{'utc':now(),'page':page,'rows':rows})
        pages.append(page);items+=rows
        if not rows:break
    else:raise RuntimeError('Incomplete pagination')
    matches=[d for d in items if d['ref']==result['target_ref']]
    result.update(status='complete',listing_complete=True,pages=pages,owner_dataset_count=len(items),matches=matches,dataset_exists=bool(matches),next='VERIFY_REMOTE_HASH_NO_CREATE' if matches else 'BLOCKED_S1_CREATE_PERMISSION_BLANK')
except BaseException as e:
    result.update(status='blocked',error_type=type(e).__name__,http_status=getattr(e,'status',None),listing_complete=False,next='STOP_S1_BRANCH_NO_RETRY')
finally:
    if session:session.close()
    result['finished_utc']=now();put(OUT/'s1-reconcile/owner-list-endpointfix-result.json',result)
    record(ctx,'v15_s1_owner_list_endpointfix',[OUT/'s1-reconcile/owner-list-endpointfix-result.json'],status=result['status'])
print(json.dumps(result))
