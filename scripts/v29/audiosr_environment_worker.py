"""CPU-only isolated upstream environment; no audio, model or numerical probe."""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import time
import zipfile


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024*1024), b''):
            digest.update(block)
    return digest.hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists()
    assert not spec['audio_access'] and not spec['model_weights_access']
    started = time.perf_counter()
    out = Path('audiosr-env'); out.mkdir()
    runtime = Path('audiosr-runtime').absolute(); runtime.mkdir()
    downloads = Path('.audiosr-downloads'); downloads.mkdir()
    assets = spec['assets']; steps = []; transferred = 0
    env = dict(os.environ, PYTHONNOUSERSITE='1', UV_NO_CONFIG='1',
               PIP_CONFIG_FILE='/dev/null', UV_CACHE_DIR=str(downloads.absolute()/'uv-cache'))

    def fetch(asset, target, limit):
        nonlocal transferred
        import requests
        digest = hashlib.sha256(); size = 0
        with requests.get(asset['url'], stream=True, timeout=90) as response:
            response.raise_for_status()
            with target.open('wb') as stream:
                for block in response.iter_content(1024*1024):
                    size += len(block); assert size <= limit
                    digest.update(block); stream.write(block)
        if asset.get('sha256'):
            assert digest.hexdigest() == asset['sha256']
        if asset.get('blobId'):
            blob = target.read_bytes()
            assert hashlib.sha1(b'blob '+str(len(blob)).encode()+b'\0'+blob).hexdigest() == asset['blobId']
        transferred += size
        return dict(path=str(target), bytes=size, sha256=digest.hexdigest())

    def command(label, args, timeout=1800, cwd=None, extra_env=None):
        begin = time.perf_counter()
        with (out/(label+'.log')).open('w') as log:
            result = subprocess.run(args, stdout=log, stderr=subprocess.STDOUT, timeout=timeout,
                                    cwd=cwd, env=dict(env, **(extra_env or {})))
        steps.append(dict(step=label, returncode=result.returncode, wall_s=time.perf_counter()-begin))
        print('AUDIOSR_ENV_STEP', label, result.returncode, flush=True)
        assert result.returncode == 0, label+' failed; retained log'

    status = 'ERROR_AUDIOSR_ENVIRONMENT'; error = None; archive = None; imported = None
    try:
        assert shutil.disk_usage('.').free > 12_000_000_000
        python_tar = downloads/'python.tar.gz'
        python_pin = fetch(assets['python'], python_tar, 100_000_000)
        with tarfile.open(python_tar) as bundle:
            bundle.extractall(runtime, filter='data')
        python = runtime/'python/bin/python3.10'; assert python.exists()
        wheel = downloads/'uv.whl'; uv_pin = fetch(assets['uv'], wheel, 50_000_000)
        with zipfile.ZipFile(wheel) as bundle:
            names = [n for n in bundle.namelist() if Path(n).name == 'uv']
            assert len(names) == 1
            uv = downloads.absolute()/'uv'; uv.write_bytes(bundle.read(names[0])); uv.chmod(0o755)
        command('uv-version', [str(uv), '--version'], timeout=30)
        source_tar = downloads/'audiosr.tar.gz'
        source_pin = fetch(assets['source'], source_tar, 200_000_000)
        source_dir = runtime/'source'; source_dir.mkdir()
        with tarfile.open(source_tar) as bundle:
            bundle.extractall(source_dir, filter='data')
        roots = [p for p in source_dir.iterdir() if (p/'audiosr/pipeline.py').exists()]
        assert len(roots) == 1
        source = roots[0]
        tokenizer = runtime/'roberta-base'; tokenizer.mkdir(); tokenizer_pins = []
        for pin in assets['tokenizer']['files']:
            url = 'https://huggingface.co/'+assets['tokenizer']['repo']+'/resolve/'+assets['tokenizer']['revision']+'/'+pin['rfilename']
            tokenizer_pins.append(fetch(dict(pin, url=url), tokenizer/pin['rfilename'], 3_000_000))
        command('create-venv', [str(python), '-m', 'venv', '--copies', str(runtime/'venv')], timeout=180)
        executable = runtime/'venv/bin/python'
        requirements = [r for r in assets['upstream_requirements']
                        if not r.startswith(('torch>=', 'torchaudio>=', 'torchvision>='))]
        requirements.extend(assets['additional_constraints'])
        requirements.extend(r['name']+' @ '+r['url']+'#sha256='+r['sha256'] for r in assets['torch_wheels'])
        (out/'requirements-input.txt').write_text('\n'.join(requirements)+'\n')
        lock = out/'requirements-lock.txt'
        command('resolve', [str(uv), 'pip', 'compile', str(out/'requirements-input.txt'),
            '--python', str(executable), '--generate-hashes', '--output-file', str(lock)])
        command('sync', [str(uv), 'pip', 'sync', '--python', str(executable), '--require-hashes', str(lock)])
        command('pip-check', [str(uv), 'pip', 'check', '--python', str(executable)], timeout=120)
        import_script = runtime/'import_probe.py'
        import_script.write_text('''import importlib.metadata as md,json,sys
from pathlib import Path
from audiosr.pipeline import build_model,super_resolution_long_audio
report=dict(python=sys.version,imports_pass=True,model_instantiated=False,audio_accessed=False,
 packages={d.metadata['Name']:d.version for d in md.distributions()})
Path('import-result.json').write_text(json.dumps(report,indent=2)+'\\n')
''')
        offline = dict(PYTHONPATH=str(source), HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1',
                       HF_HOME=str(runtime/'hf-cache'), CUDA_VISIBLE_DEVICES='')
        command('import', [str(executable), str(import_script)], timeout=240, cwd=runtime, extra_env=offline)
        imported = json.loads((runtime/'import-result.json').read_text())
        shutil.copyfile(runtime/'import-result.json', out/'import-result.json')
        shutil.copyfile(lock, runtime/'requirements.lock')
        (runtime/'assets.json').write_text(json.dumps(assets,indent=2)+'\n')
        (out/'download-receipt.json').write_text(json.dumps(dict(python=python_pin,uv=uv_pin,
            source=source_pin,tokenizer=tokenizer_pins),indent=2)+'\n')
        archive_path = out/'runtime.tar.gz'
        with tarfile.open(archive_path, 'w:gz', compresslevel=1) as bundle:
            bundle.add(runtime, arcname=runtime.name)
        archive = dict(path='runtime.tar.gz',sha256=sha(archive_path),bytes=archive_path.stat().st_size)
        status = 'COMPLETE_AUDIOSR_ENVIRONMENT'
    except Exception as exc:
        error = dict(type=type(exc).__name__, detail=str(exc)[:2000])
    result = dict(status=status, utc=datetime.now(timezone.utc).isoformat(), steps=steps,
        source_commit=assets['source']['commit'], assets_sha256=spec['assets_sha256'],
        environment_archive=archive, imported=imported, error=error, direct_asset_download_bytes=transferred,
        wall_s=time.perf_counter()-started, gpu_h=0, model_calls=0, metric_calls=0,
        audio_accessed=False, model_weights_accessed=False, official_test_accessed=False,
        quality_verdict='NOT_MEASURED', cpu_feasibility_only=True,
        files=[dict(path=str(p.relative_to(out)),sha256=sha(p),bytes=p.stat().st_size)
               for p in sorted(out.iterdir()) if p.is_file() and p.name!='runtime.tar.gz'])
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    if error:
        raise RuntimeError('AudioSR environment failed; see audiosr-env/result.json')
