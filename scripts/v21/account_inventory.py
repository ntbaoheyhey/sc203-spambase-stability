"""Read-only explicit-account quota and private dependency access inventory."""
import argparse
import json
from pathlib import Path
import sys

sys.path[:0] = ['scripts/v20', 'scripts/v16']
from remote_v20c import Session, ACCOUNTS
from common import now, put, redact
from quota_sdk import fetch_quota


def main(account):
    assert account in ACCOUNTS
    folder = Path('outputs/v16_20261108T162135Z/v21/accounts') / account
    folder.mkdir(parents=True, exist_ok=False)
    result = dict(utc=now(), account=account, new_jobs=0, metric_calls=0)
    session = None
    try:
        session = Session(account, folder/'transport',
                          {'GetAcceleratorQuotaStatistics', 'GetKernel', 'ListDatasets'},
                          read_only_account_lock=True)
        session.operation = 'v21_verify_real_account_quota'
        q = fetch_quota(session.api).gpu_quota
        result['gpu_hours'] = dict(used=q.time_used.total_seconds()/3600,
            reserved=q.time_reserved.total_seconds()/3600,
            available=(q.total_time_allowed-q.time_used-q.time_reserved).total_seconds()/3600)
        result['verified_identity'] = account
        session.operation = 'v21_inventory_own_private_assets'
        datasets = []
        for page in range(1, 21):
            rows = session.api.dataset_list(mine=True, page=page)
            datasets.extend(dict(ref=r.ref, private=r.is_private,
                version=r.current_version_number) for r in rows
                if 'sc203' in r.ref or 'sonicmaster' in r.ref)
            if not rows:
                break
        else:
            raise RuntimeError('Owner inventory incomplete')
        result['sc203_datasets'] = datasets
        from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest
        req = ApiGetKernelRequest()
        req.user_name = 'aajayagh'
        req.kernel_slug = 'sc203-v20-codec-generate-1-20261110'
        session.operation = 'v21_read_existing_private_source_access'
        with session.api.build_kaggle_client() as client:
            kernel = client.kernels.kernels_api_client.get_kernel(req)
        result['source_access'] = dict(ref=kernel.metadata.ref,
            private=kernel.metadata.is_private, version=kernel.metadata.current_version_number)
        result['status'] = 'IDENTITY_QUOTA_AND_SOURCE_ACCESS_VERIFIED'
    except BaseException as exc:
        result.update(status='SOURCE_ACCESS_UNVERIFIED', error_type=type(exc).__name__,
                      http_status=getattr(exc, 'status', None), message=redact(str(exc)))
    finally:
        if session:
            session.close()
        put(folder/'inventory.json', result)
    print(json.dumps(result))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('account', choices=ACCOUNTS)
    main(p.parse_args().account)
