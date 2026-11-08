"""Read the approved second account in a fresh process; no mutations."""
from common import *
from remote import Session
from quota_sdk import fetch_quota


def main():
    ctx=launch('quota-lquangnhtt-v2','scripts/v16/quota_lquangnhtt.py',device='network',
        parameters={'account':'lquangnhtt','read_only':True,'new_submissions':0})
    dest=OUT/'quota-lquangnhtt-v2';dest.mkdir()
    session=None
    try:
        session=Session('lquangnhtt',dest/'transport',{'GetAcceleratorQuotaStatistics'},read_only_account_lock=True)
        session.operation='fresh_lquangnhtt_quota'
        q=fetch_quota(session.api);g=q.gpu_quota
        result={'utc':now(),'status':'PASS','account':'lquangnhtt',
            'used_hours':g.time_used.total_seconds()/3600,
            'reserved_hours':g.time_reserved.total_seconds()/3600,
            'total_hours':g.total_time_allowed.total_seconds()/3600,
            'available_hours':(g.total_time_allowed-g.time_used-g.time_reserved).total_seconds()/3600,
            'reset_utc':str(q.quota_refresh_time),'new_submissions':0}
    except BaseException as e:
        result={'utc':now(),'status':'BLOCKED','http_status':getattr(e,'status',None),
            'type':type(e).__name__,'message':redact(str(e)),'new_submissions':0}
    finally:
        if session:session.close()
    put(dest/'result.json',result)
    record(ctx,'v16_quota_lquangnhtt_v2',[dest/'result.json'],status=result['status'])
    print(json.dumps(result),flush=True)


if __name__=='__main__':main()
