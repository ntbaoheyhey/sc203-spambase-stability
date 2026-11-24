"""Reconcile local owners and inspect the failed original I/O log, no recovery."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from common import redact

def main():
    docs = reenter()
    root = Path('outputs/v16_20261108T162135Z')
    base = root/'v20b'
    dest = root/'v22/io-log-diagnosis'/utc().replace(':', '')
    dest.mkdir(parents=True, exist_ok=False)
    progress('PRE-STEP v22/cache I/O original-log diagnosis: authority=v22 sections 2,5b,5c,5e; duplicate check=committed original f0-cache-io identity, no new job or metric; account=lquangnhtt, CPU observation only/GPU=0. Read original terminal log before any recovery; preserve all existing collectors and receipts.')
    jobs = []
    for folder in sorted(base.iterdir()):
        if not folder.name.startswith(('train-audio-', 'train-ec-', 'f0-', 'blend-dev-')) or not (folder/'spec.json').is_file():
            continue
        spec = read(folder/'spec.json')
        row = dict(job=folder.name, account=spec['account'], status='UNSUBMITTED', collected=(folder/'metadata-collection.json').exists())
        if (folder/'latest-status.json').exists():
            row.update(read(folder/'latest-status.json'))
        jobs.append(row)
    processes = []
    for line in subprocess.check_output(['ps', '-axo', 'pid,ppid,etime,command'], text=True).splitlines():
        if ' -lc ' in line or ' -c ' in line or str(Path.home()/'.config/') in line:
            continue
        if any(x in line for x in ('.qa/v21/scripts/', 'tools/v16_watch.py', 'scripts/v20/kaggle_job.py')):
            processes.append(re.sub(r'KGAT_[A-Za-z0-9]+', '<REDACTED>', line.replace(str(Path.home()), '<HOME>')))
    folder = base/'f0-cache-io-v22'
    spec = read(folder/'spec.json')
    saved = read(folder/'submission.json')
    for p in (folder/'spec.json', folder/'submission.json'):
        assert subprocess.check_output(['git', 'show', 'HEAD:'+str(p)]) == p.read_bytes()
    from remote_v20c import Session
    from kagglesdk.kernels.types.kernels_api_service import ApiListKernelSessionOutputRequest
    import requests
    old_send = requests.adapters.HTTPAdapter.send
    def bounded(adapter, request, **kwargs):
        kwargs['timeout'] = (20, 45)
        return old_send(adapter, request, **kwargs)
    requests.adapters.HTTPAdapter.send = bounded
    session = None
    record = dict(utc=utc(), documents=docs, jobs=jobs, processes=processes, free_bytes=shutil.disk_usage('.').free, new_jobs=0, metric_calls=0, gpu_hours=0)
    try:
        session = Session(spec['account'], dest/'transport', {'GetKernelSessionStatus', 'ListKernelSessionOutput'}, read_only_account_lock=True)
        ref = saved['ref'].removeprefix('/code/')
        session.operation = 'v22_original_io_status'
        status = session.api.kernels_status(ref).status.name
        record['status'] = status
        assert status in ('ERROR', 'COMPLETE', 'CANCELLED', 'CANCEL_ACKNOWLEDGED')
        request = ApiListKernelSessionOutputRequest()
        request.user_name, request.kernel_slug = ref.split('/')
        session.operation = 'v22_original_io_log_before_recovery'
        with session.api.build_kaggle_client() as client:
            listing = client.kernels.kernels_api_client.list_kernel_session_output(request)
        log = redact(listing.log or '').replace(str(Path.home()), '<HOME>')
        (dest/'kernel.redacted.log').write_text(log)
        record['first_page'] = [dict(name=f.file_name) for f in listing.files]
        record['more_pages'] = bool(listing.next_page_token)
        record['log'] = dict(path=str(dest/'kernel.redacted.log'), sha256=sha(dest/'kernel.redacted.log'))
    except Exception as exc:
        record['observation_error'] = dict(type=type(exc).__name__, message=redact(str(exc)).replace(str(Path.home()), '<HOME>'))
    finally:
        if session:
            session.close()
        requests.adapters.HTTPAdapter.send = old_send
    (dest/'receipt.json').write_text(json.dumps(record, indent=2)+'\n')
    shutil.copyfile(__file__, dest/Path(__file__).name)
    progress('RESULT v22/cache I/O original-log observation: '+str(record.get('status', record.get('observation_error')))+'; evidence='+str(dest/'receipt.json')+'; no recovery submitted.')
    checkpoint('v22 reconcile and diagnose original cache I/O log', 'Read the saved I/O traceback, repair collection transport preserving received metadata, and collect original train owners before matched F0.', [dest])
    print(json.dumps(dict(receipt=str(dest/'receipt.json'), status=record.get('status'), error=record.get('observation_error'), processes=processes, jobs=jobs)), flush=True)
    if (dest/'kernel.redacted.log').exists():
        print((dest/'kernel.redacted.log').read_text()[-12000:], flush=True)

if __name__ == '__main__':
    main()
