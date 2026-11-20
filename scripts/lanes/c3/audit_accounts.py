"""Read quota/live inventory and ensure private input mounts for leased C3 accounts."""
import json
from pathlib import Path
from datetime import datetime,timezone
from guard_c3 import guard,ROOT
from account_pool_c3 import ensure_inputs,ready_accounts
from kaggle_access import authenticate,quota
from live_capacity import live_capacity

def main():
    record=guard();destination=ROOT/"outputs/lanes/c3/accounts";destination.mkdir(parents=True,exist_ok=True)
    for account in record["leases"]["C3"]:
        guard(account)
        row={"account":account,"utc":datetime.now(timezone.utc).isoformat(),"lease_version":record["version"]}
        try:
            api=authenticate(account)
            row["gpu_quota"]=quota(api)
            row["live_capacity"]=live_capacity(account,api)
            row["input_receipts"]=ensure_inputs(account,datasets=["lquangnhtt/sc203-v21-pinned-metric-wheels-20261110"],
                                                bootstrap=account not in ready_accounts())
            row["status"]="INPUT_ACCESS_VERIFIED"
        except Exception as error:
            response=getattr(error,"response",None)
            row["status"]="BLOCKED";row["error_type"]=type(error).__name__
            row["http_status"]=getattr(response,"status_code",None)
            # Do not log request URLs, credential bodies or platform exception text.
        (destination/(account+".json")).write_text(json.dumps(row,indent=2)+"\n")
        print(json.dumps({k:row.get(k) for k in ("account","status","gpu_quota","http_status","error_type")}),flush=True)

if __name__=="__main__":main()
