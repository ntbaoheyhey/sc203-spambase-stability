"""Fresh read of the other authorized account in its own process."""
from common import *
from remote import Session
from second_model_quota_sdk import fetch_quota
ctx=launch('apollo-recovery-other-quota','scripts/v15/apollo_recovery_other_quota.py',device='network')
folder=OUT/'second-model/gpu-attempt-a2'
s=Session('aajayagh',folder/'other-quota-transport',{'GetAcceleratorQuotaStatistics'})
try:
    s.operation='fresh_quota_ws4_account_comparison'
    q=fetch_quota(s.api);g=q.gpu_quota
    result={'utc':now(),'total_hours':g.total_time_allowed.total_seconds()/3600,'used_hours':g.time_used.total_seconds()/3600,
        'reserved_hours':g.time_reserved.total_seconds()/3600,'available_hours':(g.total_time_allowed-g.time_used-g.time_reserved).total_seconds()/3600,'refresh_utc':str(q.quota_refresh_time)}
    put(folder/'quota-aajayagh.json',result)
    record(ctx,'v15_apollo_recovery_other_quota',[folder/'quota-aajayagh.json'])
    print('Fresh comparison quota recorded; no submission')
finally:s.close()
