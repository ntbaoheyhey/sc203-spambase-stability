"""Read only the two authorized Kaggle usernames; no submissions or GPU work."""
import json
from pathlib import Path
import sys
sys.path.insert(0,'scripts/v16')
from common import now,put,redact
from remote import Session
from quota_sdk import fetch_quota
account=sys.argv[1]
assert account in ('aajayagh','lquangnhtt')
dest=Path('outputs/v16_20261108T162135Z/v20b/accounts')/account
dest.mkdir(parents=True,exist_ok=False)
session=None
try:
 session=Session(account,dest/'transport',{'GetAcceleratorQuotaStatistics','GetKernel'},read_only_account_lock=True)
 session.operation='v20b_initial_quota'
 q=fetch_quota(session.api);g=q.gpu_quota
 result=dict(utc=now(),status='PASS',account=account,used_hours=g.time_used.total_seconds()/3600,reserved_hours=g.time_reserved.total_seconds()/3600,available_hours=(g.total_time_allowed-g.time_used-g.time_reserved).total_seconds()/3600,new_submissions=0)
 if account=='aajayagh':
  from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest
  req=ApiGetKernelRequest();req.user_name=account;req.kernel_slug='sonicmaster-1400-infer-1'
  session.operation='v20b_existing_generation_environment'
  with session.api.build_kaggle_client() as client:r=client.kernels.kernels_api_client.get_kernel(req)
  result['baseline_kernel']={k:getattr(r.metadata,k,None) for k in ('ref','is_private','docker_image','docker_image_pinning_type','current_version_number','enable_gpu','machine_shape')}
except BaseException as e:
 result=dict(utc=now(),status='BLOCKED',account=account,type=type(e).__name__,http_status=getattr(e,'status',None),message=redact(str(e)),new_submissions=0)
finally:
 if session:session.close()
result=json.loads(json.dumps(result,default=str))
put(dest/'result.json',result);print(json.dumps(result))
