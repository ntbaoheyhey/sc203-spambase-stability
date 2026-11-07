"""Fail-closed account and aggregate gate; old ledger rows are immutable."""
import math
TOTAL_GATE=58.0
DEFAULT_ACCOUNT_CAP=28.0
MARGIN=1.25

def decide(rows,*,account,estimate,intent,authorized_accounts,account_caps=None,remote_available=None,blocked_accounts=(),outstanding=0):
 def deny(reason):return {'allowed':False,'reason':reason}
 if account not in authorized_accounts or account in blocked_accounts:return deny('account_not_authorized_or_H9')
 if not intent:return deny('missing_new_intent')
 if any('account' not in r for r in rows):return deny('missing_account')
 values=[estimate,outstanding]+[r.get('t4_hours',float('nan')) for r in rows]
 if any(not isinstance(v,(int,float)) or not math.isfinite(v) or v<0 for v in values):return deny('invalid_number')
 if any(not isinstance(r['account'],str) or not r['account'] for r in rows):return deny('invalid_account')
 cap=(account_caps or {}).get(account,DEFAULT_ACCOUNT_CAP)
 if not isinstance(cap,(int,float)) or not math.isfinite(cap) or cap<0:return deny('invalid_account_cap')
 total=sum(r['t4_hours'] for r in rows);personal=sum(r['t4_hours'] for r in rows if r['account'] in (account,'unattributed'));reserved=estimate*MARGIN+outstanding
 if total+reserved>TOTAL_GATE:return deny('total_gate')
 if personal+reserved>cap:return deny('account_cap')
 if remote_available is not None and (not math.isfinite(remote_available) or reserved>max(0,remote_available-1)):return deny('remote_quota_reserve')
 return {'allowed':True,'total_spent':total,'account_spent_conservative':personal,'estimate_with_margin':reserved,'total_gate':TOTAL_GATE,'account_cap':cap}
