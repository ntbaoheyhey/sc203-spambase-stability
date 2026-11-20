"""Read all leased account inventories and quotas without granting admission."""
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timezone
import json
from pathlib import Path
from dispatch_io import write_json
from guard_c3 import guard
from kaggle_access import authenticate, quota
from live_capacity import live_capacity


def probe(account):
    guard(account)
    result = dict(account=account, observed_utc=datetime.now(timezone.utc).isoformat(),
                  read_only=True, admission_granted=False, authentication_isolation='separate_process')
    try:
        api = authenticate(account)
        result['capacity'] = live_capacity(account, api)
        result['quota'] = quota(api)
        result['status'] = 'INVENTORY_AND_QUOTA_READABLE'
    except Exception as error:
        result.update(status='UNREADABLE_NO_ADMISSION', error_type=type(error).__name__,
                      http_status=getattr(getattr(error, 'response', None), 'status_code', None))
    return result


if __name__ == '__main__':
    accounts = ['lquangnhtt', 'tietietie', 'cementtttt', 'tnpham1710']
    # authenticate() changes process environment and the Kaggle singleton.
    # Threads would race credentials; isolate each read in its own process.
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    with ProcessPoolExecutor(max_workers=4) as executor:
        for future in as_completed([executor.submit(probe, account) for account in accounts]):
            row = future.result()
            write_json(Path('outputs/lanes/c3/provenance') /
                       ('v33_capacity_' + row['account'] + '_' + stamp + '.json'), row)
            print(json.dumps(row), flush=True)
