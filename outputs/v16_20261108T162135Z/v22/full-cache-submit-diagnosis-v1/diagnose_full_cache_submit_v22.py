"""Read-only reconciliation of the original HTTP400, with serialized account reads."""
import fcntl
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from common import redact


def main():
    reenter()
    root = Path('outputs/v16_20261108T162135Z')
    folder = root / 'v20b/full-train-cache-v22'
    dest = root / 'v22/full-cache-submit-diagnosis-v1'
    assert not dest.exists()
    assert not (folder / 'submission.json').exists()
    spec = read(folder / 'spec.json')
    assert read(folder / 'submission-result.json')['http_status'] == 400
    progress('PRE-STEP v22/full-cache HTTP400 identity diagnosis: authority=v22 sections 5b/5c/5e; duplicate check=single original HTTP400 intent, no returned identity, no recovery; account=lquangnhtt/GPU=0. Wait for the original metadata collector account lock, then inspect exact identity and own SC203 inventory only. Never resubmit an ambiguous request.')
    dest.mkdir(parents=True)
    os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home() / '.config/sc203')
    import common
    import remote
    from remote_v20c import Session
    from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest
    import requests
    original_mutex = remote.mutex
    original_send = requests.adapters.HTTPAdapter.send

    def serialized(kind='cpu-worker'):
        if kind != 'remote-read-' + spec['account']:
            return original_mutex(kind)
        handle = (common.OUT / ('.' + kind + '.lock')).open('a')
        tick = time.monotonic()
        while True:
            common.stop()
            try:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return handle
            except BlockingIOError:
                if time.monotonic() - tick > 1200:
                    handle.close()
                    raise
                time.sleep(0.5)

    def bounded(adapter, request, **kwargs):
        kwargs['timeout'] = (20, 45)
        return original_send(adapter, request, **kwargs)

    remote.mutex = serialized
    requests.adapters.HTTPAdapter.send = bounded
    record = dict(utc=utc(), original_ref=spec['ref'], source_bytes=Path(spec['script']).stat().st_size,
        source_sha256=spec['script_sha256'], kernel_inputs=len(spec['kernels']), dataset_inputs=len(spec['datasets']),
        title_length=len(spec['title']), new_jobs=0, metric_calls=0, gpu_hours=0)
    session = None
    try:
        session = Session(spec['account'], dest / 'inventory', {'ListKernels'}, read_only_account_lock=True)
        matches, listed = [], []
        for page in range(1, 100):
            rows = session.api.kernels_list(mine=True, user=spec['account'], search='full train cache', page=page, page_size=100)
            for row in rows or []:
                ref = row.ref.removeprefix('/code/')
                if ref.startswith(spec['account'] + '/sc203'):
                    listed.append(dict(ref=ref, title=row.title))
                    if ref == spec['ref']:
                        matches.append(ref)
            if not rows:
                break
        else:
            raise ValueError('Incomplete own-kernel inventory')
        record.update(inventory_complete=True, exact_matches=matches, listed=listed)
    except BaseException as exc:
        record.update(inventory_error=type(exc).__name__, inventory_message=redact(str(exc)))
    finally:
        if session:
            session.close()
    session = None
    try:
        session = Session(spec['account'], dest / 'exact', {'GetKernel'}, read_only_account_lock=True)
        req = ApiGetKernelRequest()
        req.user_name, req.kernel_slug = spec['ref'].split('/')
        with session.api.build_kaggle_client() as client:
            result = client.kernels.kernels_api_client.get_kernel(req)
        record.update(exact_ref_exists=True, version=result.metadata.current_version_number)
    except BaseException as exc:
        record.update(exact_ref_status=getattr(exc, 'status', None), exact_error=type(exc).__name__)
    finally:
        if session:
            session.close()
        remote.mutex = original_mutex
        requests.adapters.HTTPAdapter.send = original_send
    absent = record.get('inventory_complete') and not record.get('exact_matches') and record.get('exact_ref_status') == 404
    record['status'] = 'REJECTED_NO_REMOTE_IDENTITY' if absent else 'PARKED_AMBIGUOUS_SUBMISSION'
    record['diagnosis'] = 'Original safety transport retained HTTP400 but not the response body. Server rejection reason is unconfirmed. The original source embeds 42 already-mounted result documents; a smaller owner-hash-verified transport is an operational alternative, not a proven server diagnosis.'
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    with Path('docs/v21/BLOCKED.md').open('a') as stream:
        stream.write('\n## ' + utc() + ' — full-cache first submission rejected\n\n- Item: HTTP400 before identity; ' + record['status'] + '.\n- Evidence: `' + str(dest / 'receipt.json') + '` and original submit transport.\n- Attempts: one original; zero recoveries; no model, metric or GPU.\n- Next alternative: after proven absence, use a separate smaller bundle that stages unchanged result JSON from original hash-verified owner mounts; preserve all 42 input identities. Capture sanitized error body on any later rejection.\n- User decision: none for allowed infrastructure recovery; unresolved identity forbids any recovery.\n')
    progress('RESULT v22/full-cache submit identity diagnosis: ' + record['status'] + '; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 reconcile rejected full-cache identity', 'Use a smaller immutable full-cache bundle only after proven original absence; preserve sparse bootstrap collector and finish its distinct CPU recovery.', [dest, 'docs/v21/BLOCKED.md'])
    print(json.dumps(record), flush=True)


if __name__ == '__main__':
    main()
