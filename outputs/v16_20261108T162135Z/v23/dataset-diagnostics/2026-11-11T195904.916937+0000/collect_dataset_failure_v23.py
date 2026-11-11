"""Read original W.2 diagnostics after the existing account collector finishes."""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
from urllib.parse import urlsplit

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

base = Path('outputs/v16_20261108T162135Z')
folder = base / 'v20b/f0-dataset-v2-v23'
documents = reenter()
assert not (folder / 'diagnostic-collection.json').exists()
for line in subprocess.check_output(['ps', '-axo', 'pid,command'], text=True).splitlines()[1:]:
    pid, command = line.strip().split(None, 1)
    if int(pid) not in (os.getpid(), os.getppid()) and ' -lc ' not in command:
        assert 'collect_dataset_failure_v23.py' not in command, 'Preserve original diagnostic collector'
for name in ('spec.json', 'inputs.json', 'submission.json'):
    path = folder / name
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
spec, identity = read(folder / 'spec.json'), read(folder / 'submission.json')
assert spec['account'] == 'lquangnhtt' and not spec['gpu'] and identity['version'] == 1
dest = base / 'v23/dataset-diagnostics' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
wanted = {'prepared-dataset-contracts.log'} | {
    'prepared-dataset-v23/' + name for name in ('failure.json', 'source-receipt.json',
    'package-manifest.json', 'creation-intent.json', 'created.json', 'result.json')}
free = shutil.disk_usage('.').free
cap = 25_000_000
assert free >= 60_000_000_000 and free - len(wanted) * cap >= 50_000_000_000
progress('PRE-STEP v23/W.2 original diagnostics: authority=W.2/W.4/W.6 and 5b; duplicate check=original ERROR identity, no diagnostic receipt or live duplicate; account=lquangnhtt/quota=0 GPU. Queue behind the original account collector without interruption. Only small JSON/logs, maximum 175 MB; projected free bytes=' + str(free - len(wanted) * cap) + '. No audio/latent/archive transfer.')
(dest / 'intent.json').write_text(json.dumps(dict(utc=utc(), documents=documents,
    original_identity=identity, requested_files=sorted(wanted), disk_free_bytes=free,
    maximum_transfer_bytes=len(wanted) * cap, new_jobs=0, metric_calls=0), indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
checkpoint('v23 queue original dataset diagnostics',
           'Preserve the original sampler, Pareto and W2 diagnostic collectors; all API reads serialize by account. Continue encoder-X ablation implementation and native-dev evaluation preparation while CPU pilots run.', [dest])
os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home() / '.config/sc203')
from common import redact
import remote
from remote_v20c import Session
from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest, ApiListKernelSessionOutputRequest
import requests

original_mutex = remote.mutex
original_send = requests.adapters.HTTPAdapter.send

def wait_for_account(kind='cpu-worker'):
    if kind != 'remote-read-' + spec['account']:
        return original_mutex(kind)
    lock = (base / ('.' + kind + '.lock')).open('a')
    while True:
        assert not Path('STOP').exists() and shutil.disk_usage('.').free >= 50_000_000_000
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return lock
        except BlockingIOError:
            time.sleep(2)

def bounded(adapter, request, **kwargs):
    kwargs['timeout'] = (20, 45)
    return original_send(adapter, request, **kwargs)

def safe(value):
    return re.sub(r'https?://[^\s\"\)]+', '<URL_REDACTED>', redact(value)).replace(str(Path.home()), '<HOME>')

remote.mutex = wait_for_account
requests.adapters.HTTPAdapter.send = bounded
session = None
record = dict(utc=utc(), original_identity=identity, new_jobs=0, model_calls=0,
              metric_calls=0, gpu_hours=0, local_mac_audio_bytes=0)
files = []
try:
    session = Session(spec['account'], dest / 'transport',
                      {'GetKernel', 'GetKernelSessionStatus', 'ListKernelSessionOutput'},
                      read_only_account_lock=True)
    status = session.api.kernels_status(spec['ref']).status.name
    assert status in ('ERROR', 'COMPLETE', 'CANCELLED')
    query = ApiGetKernelRequest()
    query.user_name, query.kernel_slug = spec['ref'].split('/')
    with session.api.build_kaggle_client() as client:
        kernel = client.kernels.kernels_api_client.get_kernel(query)
    assert kernel.metadata.is_private and not kernel.metadata.enable_gpu
    assert kernel.metadata.current_version_number == identity['version'] == 1
    assert hashlib.sha256(kernel.blob.source.encode()).hexdigest() == spec['script_sha256']
    query = ApiListKernelSessionOutputRequest()
    query.user_name, query.kernel_slug = spec['ref'].split('/')
    urls, names, logs, cursors = {}, [], [], set()
    for _ in range(100):
        with session.api.build_kaggle_client() as client:
            listing = client.kernels.kernels_api_client.list_kernel_session_output(query)
        logs.append(listing.log or '')
        for item in listing.files:
            names.append(item.file_name)
            if item.file_name in wanted:
                assert item.file_name not in urls
                urls[item.file_name] = item.url
        if not listing.next_page_token:
            break
        assert listing.next_page_token not in cursors
        cursors.add(listing.next_page_token)
        query.page_token = listing.next_page_token
    else:
        raise ValueError('Incomplete original output inventory')
    (dest / 'kernel.redacted.log').write_text(safe('\n'.join(logs)))
    output = folder / 'collected-diagnostics'
    output.mkdir(exist_ok=True)
    for name in sorted(urls):
        target = output / name
        assert not target.exists(), 'Original diagnostic file exists; reconcile rather than overwrite'
        url = urlsplit(urls[name])
        assert url.scheme == 'https' and (url.hostname == 'www.kaggleusercontent.com'
            or url.hostname.endswith(('.googleusercontent.com', '.googleapis.com')))
        session.storage_hosts.add(url.hostname)
        target.parent.mkdir(parents=True, exist_ok=True)
        partial = target.with_name(target.name + '.partial-' + utc().replace(':', ''))
        with session.requests.Session() as http, http.get(urls[name], stream=True) as response:
            assert response.status_code == 200
            with partial.open('xb') as stream:
                size = 0
                for chunk in response.iter_content(1024 * 1024):
                    size += len(chunk)
                    assert size <= cap and not Path('STOP').exists()
                    stream.write(chunk)
        partial.rename(target)
        files.append(dict(path=str(target), sha256=sha(target), bytes=target.stat().st_size))
    receipt = dict(utc=utc(), status=status, files=files, output_inventory=names,
                   missing_optional_reports=sorted(wanted - set(urls)),
                   original_ref=spec['ref'], original_kernel_id=identity['kernel_id'],
                   original_version=1, diagnostics_only=True, new_jobs=0, metric_calls=0)
    with (folder / 'diagnostic-collection.json').open('x') as stream:
        json.dump(receipt, stream, indent=2)
        stream.write('\n')
    record.update(status='ORIGINAL_DATASET_DIAGNOSTICS_COLLECTED', collection=receipt)
except BaseException as exc:
    record.update(status='PARKED_DATASET_DIAGNOSTIC_OBSERVER', error_type=type(exc).__name__, message=safe(str(exc)))
finally:
    if session:
        session.close()
    remote.mutex = original_mutex
    requests.adapters.HTTPAdapter.send = original_send
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
paths = [dest]
for name in ('diagnostic-collection.json', 'collected-diagnostics'):
    if (folder / name).exists():
        paths.append(folder / name)
progress('RESULT v23/W.2 diagnostics: ' + record['status'] + '; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 collect original dataset failure evidence',
           'Read original W2 error and creation-stage receipts; check dataset existence before any distinct diagnosed recovery. Preserve original CPU pair and all F0 gates.', paths)
print(json.dumps(dict(status=record['status'], receipt=str(dest / 'receipt.json'))), flush=True)
