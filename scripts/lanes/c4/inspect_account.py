"""Read-only feasibility snapshot; submissions still require fresh admission."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

from guards import ROOT, check_local, c4_guard
from kaggle_access import authenticate, quota
from live_capacity_c4 import live_capacity


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--account', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    check_local(ROOT); c4_guard(args.account)
    assert args.output.parent == Path('outputs/lanes/c4/provenance') and not args.output.exists()
    record = dict(account=args.account,utc=datetime.now(timezone.utc).isoformat(),read_only=True,
                  submission_admission_granted=False)
    try:
        # Kaggle uses process-global authentication. One account per process.
        api = authenticate(args.account)
        record['quota'] = quota(api)
        record['capacity'] = live_capacity(args.account,api)
        record['status'] = 'OBSERVED'
    except Exception as error:
        record.update(status='READ_FAILED',error_type=type(error).__name__,
            http_status=getattr(getattr(error,'response',None),'status_code',None))
    args.output.write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps(record),flush=True)
