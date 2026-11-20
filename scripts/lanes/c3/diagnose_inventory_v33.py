"""Find unreadable owned session entries without weakening admission guards."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
from guard_c3 import guard
from kaggle_access import authenticate
from live_capacity import read_only_retry


def main(account):
    from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest
    guard(account)
    api = authenticate(account)
    record = dict(account=account, observed_utc=datetime.now(timezone.utc).isoformat(),
                  admission_granted=False, read_only=True, stage='list', failures=[])
    refs, states = set(), {}
    try:
        for page in range(1, 101):
            rows = read_only_retry(lambda: api.kernels_list(mine=True, user=account, page=page, page_size=100)) or []
            refs.update(row.ref for row in rows if (row.ref or '').startswith(account + '/'))
            if not rows:
                break
        else:
            raise RuntimeError('Incomplete inventory')
        record.update(pages=page, inventory_count=len(refs), fully_paginated=True, stage='status')
        for ref in sorted(refs):
            try:
                state = read_only_retry(lambda: api.kernels_status(ref)).status.name
                states[state] = states.get(state, 0) + 1
            except Exception as error:
                issue = dict(kernel_ref=ref if ref.startswith(account + '/sc203-') else 'OUT_OF_SCOPE_REF_REDACTED',
                             http_status=getattr(getattr(error, 'response', None), 'status_code', None),
                             error_type=type(error).__name__)
                if ref.startswith(account + '/sc203-'):
                    request = ApiGetKernelRequest()
                    request.user_name, request.kernel_slug = ref.split('/')
                    try:
                        with api.build_kaggle_client() as client:
                            meta = client.kernels.kernels_api_client.get_kernel(request).metadata
                        issue['get_kernel'] = dict(version=meta.current_version_number,
                                                   private=meta.is_private, enable_gpu=meta.enable_gpu,
                                                   last_run_time=str(meta.last_run_time))
                    except Exception as secondary:
                        issue['get_kernel'] = dict(error_type=type(secondary).__name__,
                            http_status=getattr(getattr(secondary, 'response', None), 'status_code', None))
                record['failures'].append(issue)
        record['status_counts'] = states
        record['status'] = 'UNRESOLVED_NO_ADMISSION' if record['failures'] else 'ALL_STATUS_READABLE'
    except Exception as error:
        record.update(status='UNREADABLE_NO_ADMISSION', error_type=type(error).__name__,
                      http_status=getattr(getattr(error, 'response', None), 'status_code', None))
    target = Path('outputs/lanes/c3/provenance') / (account + '_inventory_diagnosis_v33.json')
    target.write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps(record), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('account')
    main(parser.parse_args().account)
