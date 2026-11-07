"""One-shot private metadata read. Any HTTP 403/429 blocks the entire account."""
from common import *
from budget import decide
import contextlib,io,fcntl
ctx=launch('B1_remote','scripts/v12/reconcile_remote.py',90)
assert not (OUT/'remote-H9.json').exists()
lock=(OUT/'.remote-controller.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
records=[];transport=[];account='aajayagh';buffer=io.StringIO();operation='authenticate';result={}
def save():
 put(OUT/'remote-reconcile.json',{'utc':now(),'account':account,'operations':records,'http_requests':transport,'result':result,'retry':False,'new_uploads':0,'new_submissions':0,'prereg_commit':artifact(OUT/'prereg-commit.json')})
 record(ctx,'remote_reconcile',{'account':account,'write_api':False,'automatic_retries_disabled':True},[OUT/'remote-reconcile.json'],split='not_applicable',status='blocked' if result.get('blocked') else 'complete')
# Catch forbidden responses before the SDK can swallow/retry authentication errors.
import requests
from urllib.parse import urlsplit
class RemoteStop(BaseException):
 def __init__(self,status):self.status=status
original_send=requests.Session.send
blocked=False
def guarded_send(session,request,**kwargs):
 global blocked
 if blocked:raise RemoteStop(None)
 endpoint=urlsplit(request.url).path
 allowed=('IntrospectToken','GetAcceleratorQuotaStatistics','GetDatasetMetadata','ListDatasetFiles')
 if not any(endpoint.lower().endswith(x.lower()) for x in allowed):
  blocked=True;raise RemoteStop(None)
 kwargs['timeout']=45;kwargs['allow_redirects']=False
 response=original_send(session,request,**kwargs)
 transport.append({'utc':now(),'operation':operation,'endpoint':endpoint,'method':request.method,'http_status':response.status_code})
 if response.status_code in (403,429) or 300<=response.status_code<400:
  blocked=True;raise RemoteStop(response.status_code)
 return response
requests.Session.send=guarded_send
try:
 with contextlib.redirect_stdout(buffer),contextlib.redirect_stderr(buffer):
  from sonic_panel.kaggle_accounts import authenticate
  api=authenticate(account)
  records.append({'operation':'authenticate','status':'OK','verified_username':account})
  # Disable SDK adaptive retries, including 429 retry. Do not log captured auth text.
  api.with_retry=lambda fn,*a,**kw:fn
  operation='quota_view';q=api.quota_view();g=q.gpu_quota
  snap={'utc':now(),'account':account,'total_hours':g.total_time_allowed.total_seconds()/3600,'used_hours':g.time_used.total_seconds()/3600,'reserved_hours':g.time_reserved.total_seconds()/3600,'available_hours':(g.total_time_allowed-g.time_used-g.time_reserved).total_seconds()/3600,'reset_utc':str(q.quota_refresh_time)}
  put(OUT/'quota-aajayagh.json',snap);records.append({'operation':operation,'status':'OK','receipt':artifact(OUT/'quota-aajayagh.json')})
  rows=[json.loads(x) for x in (V8/'budget-ledger-accounts.jsonl').read_text().splitlines()];budget=decide(rows,account=account,estimate=5.6,intent='prospective_entire_R2_only_not_submission',authorized_accounts=[account],account_caps={account:snap['total_hours']-1},remote_available=snap['available_hours'])
  put(OUT/'r2-whole-budget-check.json',{'utc':now(),'decision':budget,'quota':artifact(OUT/'quota-aajayagh.json'),'scope':'all474 before anyGPU; cumulative attribution conservatively charged against account cap'});result['whole_R2_budget']=budget
  for index in [1,2]:
   stop();ref=f'aajayagh/sc203-v8-inputs-20261107-s{index}';operation=f'dataset_metadata_s{index}';dest=OUT/f'remote-s{index}';dest.mkdir()
   path=api.dataset_metadata(ref,str(dest));info=read(path);info=info.get('info',info)
   assert info['isPrivate'] and info['ownerUser']+'/'+info['datasetSlug']==ref
   # Keep only relevant identity metadata; original returned file not committed.
   meta={'dataset':ref,'private':True};operation=f'dataset_inventory_s{index}'
   inventory=api.dataset_list_files(ref,page_size=100).to_dict()['datasetFiles'];files={x['name']:x['totalBytes'] for x in inventory};build=read(V8/f'dataset-s{index}/build.json')
   complete=files=={'SC203_v8_inputs.bin':build['bytes']};records.append({'shard':index,'identity':meta,'inventory':files,'state':'a_localhash_remote_inventory_only' if complete else 'b_incomplete','local_archive_sha256':build['sha256'],'transport_hash_verified':False})
  result['blocked']=not budget['allowed'];result['next']='B2 after exact state evidence and budget; no implicit retry' if budget['allowed'] else 'CPU backlog; R2 account cap refuses whole cohort'
except BaseException as e:
 code=getattr(e,'status',getattr(getattr(e,'response',None),'status_code',None))
 result.update(blocked=True,operation=operation,error_type=type(e).__name__,http_status=code,next='CPU backlog; no further account remote operations')
 records.append({'operation':operation,'error_type':type(e).__name__,'http_status':code})
 put(OUT/'remote-H9.json',{'utc':now(),'account':account,'operation':operation,'http_status':code,'error_type':type(e).__name__,'action':'BLOCK_ALL_REMOTE_ON_THIS_ACCOUNT; no retry/ref/account switch','response_text_not_logged':True})
finally:save()
print(json.dumps(result,ensure_ascii=False))
