"""Collect only original partial seals; no metric call or repeated submission."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from urllib.parse import urlsplit

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

base = Path('outputs/v16_20261108T162135Z')
folder = base / 'v20b' / sys.argv[1]
documents = reenter()
spec, inputs, identity = (read(folder / n) for n in ('spec.json', 'inputs.json', 'submission.json'))
assert spec['account'] == 'lquangnhtt' and not spec['gpu']
assert read(folder / 'summary-collection.json')['status'] == 'ERROR'
root = 'blend-parallel-scored' if inputs['scorer_kind'] == 'blend' else 'f0-supplemental-pq'
failure = read(folder / 'collected-summary' / root / 'failure.json')
lock = read(folder / 'collected-summary' / root / 'run-lock.json')
assert failure['error_type'] == 'FileNotFoundError' and failure['completed_requests'] == 1
assert lock['owner'] == inputs['render_owner']
dest = base / 'v23/partial-pareto-seals' / folder.name
assert not dest.exists()
for n in ('spec.json', 'inputs.json', 'submission.json', 'summary-collection.json'):
    p = folder / n
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(p)]) == p.read_bytes()
free = shutil.disk_usage('.').free
assert free >= 60_000_000_000 and free - 5_000_000 >= 50_000_000_000
progress('PRE-STEP v23/partial Pareto seal preservation: authority=5c one post-metric recovery/W.4/W.6; duplicate check=original ERROR owner, one completed request, no seal collection or recovery; account=lquangnhtt/CPU/GPU=0. Collect at most 5 MB original JSON with original request/seal validation; no audio or metric replay.')
dest.mkdir(parents=True)
os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home() / '.config/sc203')
from common import redact
from remote_v20c import Session
from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest, ApiListKernelSessionOutputRequest
import requests
original_send = requests.adapters.HTTPAdapter.send
def bounded(adapter, request, **kwargs):
    kwargs['timeout'] = (20, 45)
    return original_send(adapter, request, **kwargs)
requests.adapters.HTTPAdapter.send = bounded
session = None
record = dict(utc=utc(), documents=documents, original_folder=str(folder),
              original_ref=identity['ref'].removeprefix('/code/'), original_kernel_id=identity['kernel_id'],
              original_version=identity['version'], original_script_sha256=spec['script_sha256'],
              render_owner=inputs['render_owner'], scorer_kind=inputs['scorer_kind'],
              request_freeze=inputs['request_freeze'], render_result=inputs['render_result'],
              completed_requests=1, files=[], records=[], metric_calls=0, gpu_hours=0)
try:
    session = Session(spec['account'], dest / 'transport', {'GetKernelSessionStatus', 'GetKernel', 'ListKernelSessionOutput'}, read_only_account_lock=True)
    ref = record['original_ref']
    assert session.api.kernels_status(ref).status.name == 'ERROR'
    req = ApiGetKernelRequest()
    req.user_name, req.kernel_slug = ref.split('/')
    with session.api.build_kaggle_client() as client:
        kernel = client.kernels.kernels_api_client.get_kernel(req)
    assert kernel.metadata.is_private and not kernel.metadata.enable_gpu
    assert kernel.metadata.current_version_number == identity['version']
    assert hashlib.sha256(kernel.blob.source.encode()).hexdigest() == spec['script_sha256']
    req = ApiListKernelSessionOutputRequest()
    req.user_name, req.kernel_slug = ref.split('/')
    urls, seen = {}, set()
    for _ in range(1000):
        with session.api.build_kaggle_client() as client:
            page = client.kernels.kernels_api_client.list_kernel_session_output(req)
        for item in page.files:
            if item.file_name.split('/')[0] in ('metrics', 'alignment-metrics', 'visqol-metrics'):
                assert item.file_name not in urls
                urls[item.file_name] = item.url
        if not page.next_page_token:
            break
        assert page.next_page_token not in seen
        seen.add(page.next_page_token)
        req.page_token = page.next_page_token
    else:
        raise ValueError('Partial owner inventory was not complete')
    key = lock['expected_keys'][0]
    wanted = {key + '/' + n for n in ('intent.json', 'result.json', 'complete.json')}
    assert set(urls) == wanted, 'Unexpected, missing or unsealed metric files: preserve without replay'
    total = 0
    for name in sorted(wanted):
        url = urlsplit(urls[name])
        assert url.scheme == 'https' and (url.hostname == 'www.kaggleusercontent.com' or url.hostname.endswith(('.googleapis.com', '.googleusercontent.com')))
        session.storage_hosts.add(url.hostname)
        p = dest / 'seals' / name
        p.parent.mkdir(parents=True, exist_ok=True)
        with session.requests.Session() as http, http.get(urls[name], stream=True) as response:
            assert response.status_code == 200
            with p.open('xb') as stream:
                for block in response.iter_content(65536):
                    total += len(block)
                    assert total <= 5_000_000 and not Path('STOP').exists()
                    stream.write(block)
        record['files'].append(dict(relative_path=name, path=str(p), bytes=p.stat().st_size, sha256=sha(p)))
    request, value, seal = (read(dest / 'seals' / key / n) for n in ('intent.json', 'result.json', 'complete.json'))
    assert hashlib.sha256(json.dumps(request, sort_keys=True).encode()).hexdigest() == key.split('/')[1]
    assert value['request'] == request and seal['result_sha256'] == sha(dest / 'seals' / key / 'result.json')
    record['records'] = [dict(key=key, request=request, result_sha256=seal['result_sha256'], value=value['value'])]
    record.update(status='PASS_PARTIAL_PARETO_SEALS_PRESERVED', bytes=total, full_metric_inventory_verified=True)
except BaseException as exc:
    record.update(status='PARKED_PARTIAL_PARETO_SEAL_COLLECTION', error_type=type(exc).__name__, message=redact(str(exc)).replace(str(Path.home()), '<HOME>'))
finally:
    if session:
        session.close()
    requests.adapters.HTTPAdapter.send = original_send
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/partial Pareto preservation: ' + record['status'] + '; evidence=' + str(dest / 'receipt.json'))
with Path('docs/v21/BLOCKED.md').open('a') as stream:
    stream.write('\n## ' + utc() + ' — Pareto report directory after first metric\n\nOriginal ' + folder.name + ' completed one request, then its report write failed because owned/ was absent. Evidence: `' + str(dest / 'receipt.json') + '`. Preserve the original request and use only one diagnosed post-metric recovery after Kaggle tests. Never repeat the completed request. Other unsubmitted scorers require the same output-directory fix before launch. No gate changes or user decision required.\n')
checkpoint('v23 preserve partial Pareto seal ' + folder.name,
           'Certify owned-directory creation and exact original-seal reuse on Kaggle, then one missing-only post-metric recovery per failed owner. Original F0 gates remain active.',
           [dest, 'docs/v21/BLOCKED.md'])
print(json.dumps(dict(status=record['status'], receipt=str(dest / 'receipt.json'))), flush=True)
if record['status'] != 'PASS_PARTIAL_PARETO_SEALS_PRESERVED':
    raise SystemExit(2)
