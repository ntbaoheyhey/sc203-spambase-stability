"""Read-only, credential-safe exact-ref and full-capacity diagnosis."""
from datetime import datetime, timezone
import json
import sys
from pathlib import Path
from guard_c3 import guard
from dispatch_io import exact_ref_before_submit
from live_capacity import live_capacity


def main():
    name=sys.argv[1] if len(sys.argv)>1 else 'c3-fad-cutoff-h1-raw-r1'
    folder=Path('outputs/lanes/c3/jobs')/name
    guard(folder=folder)
    manifest=json.loads((folder/'manifest.json').read_text())
    account=manifest['account'];ref=manifest['kernel_ref']
    row = dict(utc=datetime.now(timezone.utc).isoformat(), read_only=True,
               lease_version=guard(account, ref)['version'], kernel_ref=ref)
    try:
        row['stage'] = 'exact_ref'
        state, proof = exact_ref_before_submit(account, ref)
        row.update(exact_state=state, exact_proof=proof)
        row['stage'] = 'live_capacity'
        row['capacity'] = live_capacity(account)
        row['status'] = 'VERIFIED'
    except Exception as error:
        row.update(status='BLOCKED', error_type=type(error).__name__,
                   http_status=getattr(getattr(error, 'response', None), 'status_code', None))
    Path('outputs/lanes/c3/process/'+name+'_admission_diagnostic.json').write_text(json.dumps(row, indent=2)+'\n')
    print(json.dumps(row), flush=True)


if __name__ == '__main__':
    main()
