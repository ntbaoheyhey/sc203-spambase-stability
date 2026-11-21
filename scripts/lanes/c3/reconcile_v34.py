"""List C3's owned Kaggle sessions and completed jobs that still need collection."""
import argparse
import csv
import json
import time
from pathlib import Path

from guard_c3 import guard
from kaggle_access import authenticate
from live_capacity import read_only_retry


def inventory(owner):
    guard(owner)
    api = authenticate(owner)
    prefix = owner + '/sc203-c3-'
    refs = set()
    for page in range(1, 101):
        batch = read_only_retry(lambda: api.kernels_list(
            mine=True, user=owner, page=page, page_size=100)) or []
        refs.update(row.ref for row in batch if (row.ref or '').startswith(prefix))
        if not batch:
            break
    else:
        raise RuntimeError('Owner inventory has more than 100 pages')
    manifests = {}
    for path in Path('outputs/lanes/c3/jobs').glob('*/manifest.json'):
        row = json.loads(path.read_text())
        if row.get('account') == owner:
            manifests[row['kernel_ref']] = row
    collected_refs, logged_failures = set(), set()
    runs = Path('outputs/lanes/c3/RUNS.csv')
    if runs.exists():
        with runs.open(newline='') as stream:
            for row in csv.DictReader(stream):
                result = row.get('result_path')
                ref = row.get('kaggle_ref')
                if result == f'https://www.kaggle.com/code/{ref}/log':
                    logged_failures.add(ref)
                if result and Path(result).is_file():
                    collected_refs.add(ref)
    active, pending, failed_uncollected, unreadable = {}, [], {}, {}
    for ref in sorted(refs):
        try:
            state = read_only_retry(lambda: api.kernels_status(ref)).status.name
        except Exception as error:
            unreadable[ref] = [type(error).__name__,
                               getattr(getattr(error, 'response', None), 'status_code', None)]
            continue
        if state == 'COMPLETE':
            if ref not in collected_refs and not manifests.get(ref, {}).get('end_utc'):
                pending.append(ref)
        elif state in {'ERROR', 'CANCELLED', 'CANCEL_ACKNOWLEDGED'}:
            if ref.startswith(prefix+'v34-') and ref not in collected_refs and ref not in logged_failures:
                failed_uncollected[ref] = state
        else:
            active[ref] = state
        time.sleep(0.8)
    print(json.dumps(dict(owner=owner, total=len(refs), active=active,
                          complete_to_collect=pending, failed_to_check=failed_uncollected,
                          unreadable=unreadable)), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('owner')
    inventory(parser.parse_args().owner)
