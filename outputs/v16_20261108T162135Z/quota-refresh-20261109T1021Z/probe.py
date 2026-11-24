import sys, os, json
from pathlib import Path
sys.path.insert(0, str(Path("scripts/v16").resolve()))
from common import now, put, artifact, launch, record, redact
from remote import Session
from quota_sdk import fetch_quota
account=sys.argv[1]
assert account in ("aajayagh", "lquangnhtt")
os.environ["KAGGLE_CONFIG_DIR"]=str(Path.home()/".config/sc203")
folder=Path(__file__).parent/account
folder.mkdir()
ctx=launch("user-quota-"+Path(__file__).parent.name+"-"+account,__file__,device="network-read-only",parameters={"account":account,"new_submissions":0,"read_only":True})
put(folder/"intent.json",{"utc":now(),"account":account,"read_only":True,"allowed_endpoint":"GetAcceleratorQuotaStatistics","automatic_retries":0,"new_submissions":0,"helper_sources":[artifact("scripts/v16/remote.py"),artifact("scripts/v16/quota_sdk.py")]})
session=None
try:
 session=Session(account,folder/"transport",{"GetAcceleratorQuotaStatistics"},read_only_account_lock=True)
 session.operation="user_requested_quota_check"
 q=fetch_quota(session.api); g=q.gpu_quota
 result={"utc":now(),"status":"PASS","account":account,"used_hours":g.time_used.total_seconds()/3600,"reserved_hours":g.time_reserved.total_seconds()/3600,"total_hours":g.total_time_allowed.total_seconds()/3600,"available_hours":(g.total_time_allowed-g.time_used-g.time_reserved).total_seconds()/3600,"reset_utc":str(q.quota_refresh_time),"new_submissions":0}
except BaseException as e:
 result={"utc":now(),"status":"BLOCKED","account":account,"http_status":getattr(e,"status",None),"type":type(e).__name__,"message":redact(str(e)),"new_submissions":0}
finally:
 if session: session.close()
put(folder/"result.json",result)
record(ctx,"v16_"+ctx["phase"],[folder/"intent.json",folder/"result.json"],status=result["status"])
print(json.dumps(result))
