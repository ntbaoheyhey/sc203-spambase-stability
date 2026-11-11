"""Verify private original inputs as a recipient without launching or downloading."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.path[:0] = ['scripts/v20', 'scripts/v16']
from common import now, put, read, artifact, redact
from remote_v20c import Session, ACCOUNTS
from quota_sdk import fetch_quota


def collection_relative_path(path, owner_folder, receipt):
    """Map either original collection format to the unchanged remote filename."""
    owner, receipt = Path(owner_folder), Path(receipt)
    if receipt.parent != owner or receipt.name not in (
            'summary-collection.json', 'metadata-collection.json', 'collection.json'):
        raise ValueError('Original owner collection receipt required')
    # The original summary collector wrote into collected; the later bounded
    # collector used collected-summary. Receipt hashes and owner roots are fixed.
    roots = ('collected-summary', 'collected') if receipt.name == 'summary-collection.json' else ('collected',)
    for root_name in roots:
        try:
            relative = Path(path).relative_to(owner / root_name)
        except ValueError:
            continue
        if relative.is_absolute() or '..' in relative.parts or not relative.parts:
            raise ValueError('Collected evidence must stay inside its original owner root')
        return str(relative)
    raise ValueError('Collected evidence must stay inside its original owner root')


def main(plan_path, account):
    from kagglesdk.kernels.types.kernels_api_service import (
        ApiGetKernelRequest, ApiListKernelSessionOutputRequest)
    assert account in ACCOUNTS
    assert subprocess.check_output(['git', 'show', 'HEAD:'+str(plan_path)]) == plan_path.read_bytes()
    jobs = [j for j in read(plan_path)['jobs'] if j['account'] == account]
    assert len(jobs) == 1
    base = Path(Path('docs/v16/OUTPUT').read_text().strip())
    dest = base/'v21/recipient-verification'/now().replace(':', '')
    dest.mkdir(parents=True, exist_ok=False)
    result = dict(utc=now(), account=account, plan=artifact(plan_path),
                  inputs=[], new_jobs=0, metric_calls=0, gpu_hours=0, downloads=0)
    session = None
    try:
        session = Session(account, dest/'transport',
            {'GetKernel', 'ListKernelSessionOutput', 'GetAcceleratorQuotaStatistics'},
            read_only_account_lock=True)
        session.operation = 'v21_recipient_quota'
        quota = fetch_quota(session.api).gpu_quota
        result['gpu_quota_hours'] = dict(used=quota.time_used.total_seconds()/3600,
            reserved=quota.time_reserved.total_seconds()/3600,
            available=(quota.total_time_allowed-quota.time_used-quota.time_reserved).total_seconds()/3600)
        with session.api.build_kaggle_client() as client:
            for ref in jobs[0]['source_refs']:
                originals = [p for p in (base/'v20b').glob('*/submission.json')
                    if read(p)['ref'].removeprefix('/code/') == ref]
                assert len(originals) == 1
                saved_path = originals[0]
                saved, spec = read(saved_path), read(saved_path.with_name('spec.json'))
                req = ApiGetKernelRequest()
                req.user_name, req.kernel_slug = ref.split('/')
                session.operation = 'v21_recipient_original_metadata'
                kernel = client.kernels.kernels_api_client.get_kernel(req)
                assert kernel.metadata.is_private
                assert kernel.metadata.current_version_number == saved['version']
                assert hashlib.sha256(kernel.blob.source.encode()).hexdigest() == spec['script_sha256']
                req = ApiListKernelSessionOutputRequest()
                req.user_name, req.kernel_slug = ref.split('/')
                files, pages = [], 0
                while True:
                    session.operation = 'v21_recipient_output_listing'
                    listing = client.kernels.kernels_api_client.list_kernel_session_output(req)
                    pages += 1
                    for entry in listing.files:
                        name = Path(entry.file_name)
                        assert not name.is_absolute() and '..' not in name.parts
                        files.append(str(name))
                    if not listing.next_page_token:
                        break
                    assert pages < 1000
                    req.page_token = listing.next_page_token
                assert files and len(files) == len(set(files))
                receipt_paths = [saved_path.with_name(n) for n in
                    ('metadata-collection.json', 'collection.json', 'summary-collection.json')]
                receipt = next((p for p in receipt_paths if p.exists()), None)
                assert receipt is not None, 'No pinned source collection receipt'
                verified = []
                for f in read(receipt)['files']:
                    path = Path(f['path'])
                    assert hashlib.sha256(path.read_bytes()).hexdigest() == f['sha256']
                    relative = collection_relative_path(path, saved_path.parent, receipt)
                    assert relative in files, 'Pinned collected file absent from recipient listing'
                    verified.append(dict(path=relative, sha256=f['sha256']))
                assert verified
                item = dict(ref=ref, private=True, version=saved['version'],
                    original_submission=artifact(saved_path), source_sha256=spec['script_sha256'],
                    collection=artifact(receipt), files=files, pages=pages,
                    local_pins_verified=verified, remote_file_bytes_verified=False)
                put(dest/(saved_path.parent.name+'.json'), item)
                result['inputs'].append(dict(ref=ref, files=len(files), pins=len(verified),
                    receipt=artifact(dest/(saved_path.parent.name+'.json'))))
        result['status'] = 'RECIPIENT_METADATA_LISTINGS_AND_LOCAL_PINS_VERIFIED'
    except BaseException as exc:
        result.update(status='BLOCKED_DIAGNOSE', error_type=type(exc).__name__,
            http_status=getattr(exc, 'status', None), message=redact(str(exc)))
    finally:
        if session:
            session.close()
        put(dest/'result.json', result)
    print(json.dumps(dict(receipt=str(dest/'result.json'), **result)), flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('plan', type=Path)
    p.add_argument('account', choices=ACCOUNTS)
    a = p.parse_args()
    main(a.plan, a.account)
