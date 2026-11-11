"""Collect only the original W.1 reports; never transfer audio or latents."""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from urllib.parse import urlsplit

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

base = Path('outputs/v16_20261108T162135Z')
folder = base / 'v20b/f0-sampler-v23'
documents = reenter()
assert not (folder / 'summary-collection.json').exists()
assert not (folder / 'metadata-collection.json').exists()
for name in ('spec.json', 'inputs.json', 'submission.json'):
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(folder / name)]) == (folder / name).read_bytes()
for line in subprocess.check_output(['ps', '-axo', 'pid,command'], text=True).splitlines()[1:]:
    pid, command = line.strip().split(None, 1)
    if int(pid) not in (os.getpid(), os.getppid()) and ' -lc ' not in command:
        assert not ('collect_sampler_summary_v23.py' in command), 'Preserve original collector'
spec, identity, inputs = (read(folder / n) for n in ('spec.json', 'submission.json', 'inputs.json'))
assert spec['account'] == 'lquangnhtt' and not spec['gpu']
wanted = {'f0-sampler-replay/result.json', 'f0-sampler-replay/tests.log', 'prepared-f0-v23/manifest.json'}
free = shutil.disk_usage('.').free
cap = 25_000_000
assert free >= 60_000_000_000 and free - cap * len(wanted) >= 50_000_000_000
dest = base / 'v23/sampler-summary-collection' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('PRE-STEP v23/W.1 selected summary collection: authority=W.1/W.4/W.6 and 5b; duplicate check=committed original COMPLETE identity, no receipt/live sampler collector; account=lquangnhtt CPU observations/quota=0 GPU. Wait on the original account lock without interrupting the Pareto collector. At most 75 MB metadata; projected free bytes=' + str(free - cap * len(wanted)) + '; zero audio/latent downloads.')
(dest / 'intent.json').write_text(json.dumps(dict(utc=utc(), folder=str(folder), documents=documents,
    wanted=sorted(wanted), disk_free_bytes=free, maximum_transfer_bytes=cap * len(wanted),
    projected_free_bytes=free - cap * len(wanted), metric_calls=0, new_jobs=0), indent=2) + '\n')
checkpoint('v23 queue original sampler metadata collection',
    'Preserve the original sampler collector while it waits for the serialized account lock; monitor W2 dataset job and CPU pilots. Prepare GPU recovery only after collected W1 PASS.',
    [dest])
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

remote.mutex = wait_for_account
requests.adapters.HTTPAdapter.send = bounded
session = None
files = []
record = dict(utc=utc(), original_identity=identity, requested_files=sorted(wanted),
              metric_calls=0, model_calls=0, gpu_hours=0, new_jobs=0, local_mac_audio_bytes=0)
try:
    session = Session(spec['account'], dest / 'transport',
                      {'GetKernel', 'GetKernelSessionStatus', 'ListKernelSessionOutput'},
                      read_only_account_lock=True)
    status = session.api.kernels_status(spec['ref']).status.name
    assert status == 'COMPLETE'
    query = ApiGetKernelRequest()
    query.user_name, query.kernel_slug = spec['ref'].split('/')
    with session.api.build_kaggle_client() as client:
        kernel = client.kernels.kernels_api_client.get_kernel(query)
    assert kernel.metadata.is_private and not kernel.metadata.enable_gpu
    assert kernel.metadata.current_version_number == identity['version'] == 1
    assert hashlib.sha256(kernel.blob.source.encode()).hexdigest() == spec['script_sha256']
    query = ApiListKernelSessionOutputRequest()
    query.user_name, query.kernel_slug = spec['ref'].split('/')
    urls, cursors = {}, set()
    for _ in range(100):
        with session.api.build_kaggle_client() as client:
            listing = client.kernels.kernels_api_client.list_kernel_session_output(query)
        for item in listing.files:
            if item.file_name in wanted:
                urls.setdefault(item.file_name, item.url)
        if set(urls) == wanted or not listing.next_page_token:
            break
        assert listing.next_page_token not in cursors
        cursors.add(listing.next_page_token)
        query.page_token = listing.next_page_token
    assert set(urls) == wanted, 'Original summaries missing'
    output = folder / 'collected-summary'
    output.mkdir(exist_ok=True)
    downloads = folder / 'summary-downloads.jsonl'
    previous = {r['path']: r for r in map(json.loads, downloads.read_text().splitlines())} if downloads.exists() else {}
    for name in sorted(wanted):
        target = output / name
        if target.exists():
            pin = previous[str(target)]
            assert sha(target) == pin['sha256'] and target.stat().st_size == pin['bytes']
            files.append(pin)
            continue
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
        assert not target.exists()
        partial.rename(target)
        pin = dict(path=str(target), sha256=sha(target), bytes=target.stat().st_size)
        with downloads.open('a') as stream:
            stream.write(json.dumps(pin) + '\n')
        files.append(pin)
    value = read(output / 'f0-sampler-replay/result.json')
    assert value['status'] == 'PASS_EXACT_ORIGINAL_F0_SAMPLER_REPLAY'
    assert value['tests'] == 9 and value['violations'] == [] and value['hop'] == 2048
    assert value['source_hashes'] == inputs['source_hashes']
    assert value['original_submission_pins'] == inputs['original_submission_pins']
    assert value['arms']['FGD'] == value['arms']['DFT']
    assert value['arms']['FGD']['steps'] == 77 and value['arms']['FGD']['windows'] == 308
    assert sha(output / value['prepared_manifest']['path']) == value['prepared_manifest']['sha256']
    for name in ('model_calls', 'metric_calls', 'training_steps', 'gpu_hours'):
        assert value[name] == 0
    receipt = dict(utc=utc(), status='COMPLETE', files=files, metadata_only='selected W1 verification summaries',
        original_ref=spec['ref'], original_kernel_id=identity['kernel_id'], original_version=1,
        full_output_inventory_collected=False, new_jobs=0, metric_calls=0, gpu_hours=0)
    with (folder / 'summary-collection.json').open('x') as stream:
        json.dump(receipt, stream, indent=2)
        stream.write('\n')
    record.update(status=value['status'], result_sha256=sha(output / 'f0-sampler-replay/result.json'),
                  summary_receipt=receipt, arms=value['arms'], violations=[])
except BaseException as exc:
    record.update(status='PARKED_SAMPLER_SUMMARY_DIAGNOSE', error_type=type(exc).__name__,
                  message=redact(str(exc)).replace(str(Path.home()), '<HOME>'))
finally:
    if session:
        session.close()
    remote.mutex = original_mutex
    requests.adapters.HTTPAdapter.send = original_send
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
paths = [dest]
for name in ('summary-collection.json', 'summary-downloads.jsonl', 'collected-summary'):
    if (folder / name).exists():
        paths.append(folder / name)
doc = Path('docs/v23/RECONCILE_v23.md')
with doc.open('a') as stream:
    stream.write('\n## ' + utc() + ' — original W.1 summary observation\n\nStatus: ' + record['status']
                 + '. Evidence: `' + str(dest / 'receipt.json') + '`. No model, metric or training replay; '
                 'no audio or latent transferred. CUDA root cause is not inferred from a bounds pass.\n')
paths.append(doc)
progress('RESULT v23/W.1 selected summaries: ' + record['status'] + '; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 collect original sampler summaries',
    'Read the original W1 verdict and W2 dataset result; verify every mounted cache hash before a matched single-T4 recovery. Preserve original CPU pilots and all scientific gates.',
    paths)
print(json.dumps(dict(status=record['status'], receipt=str(dest / 'receipt.json'))), flush=True)
