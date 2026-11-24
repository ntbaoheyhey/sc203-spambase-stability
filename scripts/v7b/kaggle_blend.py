"""Offline, bounded transport for validation blend metrics only."""

import base64
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import tarfile
import time
import zipfile

BUNDLE_BASE64 = '__BUNDLE_BASE64__'
BUNDLE_SHA256 = '__BUNDLE_SHA256__'
OUT_REL = '__OUT_REL__'
ASSET_MANIFEST_SHA256 = '__ASSET_MANIFEST_SHA256__'
STARTED = time.monotonic()
WORK = Path.cwd()
TEMP = WORK.parent / 'temp/sc203-v7b-blend'
OUT = WORK / OUT_REL


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def save(name, record):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(json.dumps(record, sort_keys=True) + '\n')


def unique(name):
    matches = list((WORK.parent / 'input').rglob(name))
    if len(matches) != 1:
        raise ValueError('Input must be unique: ' + name)
    return matches[0]


def command(argv, label):
    process = subprocess.Popen(list(map(str, argv)), cwd=TEMP / 'code', env=os.environ,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               text=True, start_new_session=True)
    try:
        output, _ = process.communicate(timeout=max(1, 3300 - (time.monotonic() - STARTED)))
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGTERM)
        try:
            output, _ = process.communicate(timeout=15)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            output, _ = process.communicate()
        raise TimeoutError('Session work limit reached') from None
    finally:
        if 'output' in locals():
            output = output.replace(str(TEMP), 'runtime').replace(str(WORK), '.')
            output = output.replace(str(WORK.parent / 'input'), 'inputs')
            (OUT / (label + '.log')).write_text(output)
    if process.returncode:
        raise RuntimeError(label + ' failed: ' + str(process.returncode))
    print(label + ' complete', flush=True)


def main():
    OUT.mkdir(parents=True, exist_ok=False)
    code = TEMP / 'code'
    code.mkdir(parents=True, exist_ok=True)
    data = base64.b64decode(BUNDLE_BASE64)
    if hashlib.sha256(data).hexdigest() != BUNDLE_SHA256:
        raise ValueError('Code bundle changed')
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        for name in archive.namelist():
            if not (code / name).resolve().is_relative_to(code):
                raise ValueError('Unsafe bundle member')
        archive.extractall(code)
    spec = json.loads((code / 'spec.json').read_text())
    for name, expected in spec['source_files'].items():
        if sha(code / name) != expected:
            raise ValueError('Source hash mismatch')
    assets = unique('model-pins.json').parent
    if sha(assets / 'manifest.json') != ASSET_MANIFEST_SHA256:
        raise ValueError('Offline assets changed')
    for name, record in json.loads((assets / 'manifest.json').read_text())['files'].items():
        if sha(assets / name) != record['sha256']:
            raise ValueError('Offline asset hash mismatch')
    runtime = TEMP / 'python'
    runtime.mkdir(parents=True, exist_ok=True)
    with tarfile.open(assets / 'python-runtime.tar.gz') as archive:
        archive.extractall(runtime, filter='data')
    python = list(runtime.glob('*/bin/python3.11'))
    assert len(python) == 1
    command([python[0], '-m', 'venv', TEMP / 'env'], 'python')
    python = TEMP / 'env/bin/python'
    command([python, '-m', 'pip', 'install', '--no-index', '--find-links', assets / 'wheelhouse',
             '-r', assets / 'requirements.txt'], 'packages')
    metric_assets = TEMP / 'metric-assets'
    metric_assets.mkdir(parents=True, exist_ok=True)
    with tarfile.open(assets / 'huggingface.tar.gz') as archive:
        archive.extractall(metric_assets, filter='data')
    for name in ['model-pins.json', 'manifest.json']:
        shutil.copyfile(assets / name, metric_assets / name)
    os.environ.update(PYTHONPATH=str(code / 'src'), HF_HOME=str(metric_assets / 'huggingface'),
                      HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', HF_HUB_DISABLE_TELEMETRY='1',
                      TOKENIZERS_PARALLELISM='false', PYTHONUNBUFFERED='1',
                      NUMBA_CACHE_DIR=str(TEMP / 'numba-cache'), OMP_NUM_THREADS='2',
                      MKL_NUM_THREADS='2', OPENBLAS_NUM_THREADS='2')
    command([python, 'scripts/v7b/blend_worker.py', '--out', OUT, '--b1', unique('b1-lock.json').parent,
             '--assets', metric_assets, '--spec', code / 'spec.json', '--max-seconds',
             max(1, int(3200 - (time.monotonic() - STARTED)))], 'metrics')
    shutil.copyfile(code / 'spec.json', OUT / 'spec.json')


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        save('failure.json', {'error': type(exc).__name__, 'message': str(exc).replace(str(TEMP), 'runtime')})
        raise SystemExit(1)
    finally:
        elapsed = time.monotonic() - STARTED
        save('session.json', {'wall_seconds': elapsed, 'conservative_t4_hours': elapsed * 2 / 3600,
                             'allocated_gpu_count_budgeted': 2, 'hard_seconds': 3600,
                             'purpose': 'Validation blend metric scoring; no SonicMaster inference'})
