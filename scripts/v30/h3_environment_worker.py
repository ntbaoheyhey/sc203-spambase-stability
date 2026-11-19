"""Kaggle CPU environment build; no audio, model construction or metrics."""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import time
import zipfile
from package_h3 import sha


def main(spec):
    assert Path('/kaggle/input').is_dir() and spec['source_ids'] == []
    started = time.perf_counter(); out = Path('h3-environment'); out.mkdir(exist_ok=False)
    runtime = Path('h3-runtime').absolute(); runtime.mkdir(exist_ok=False)
    downloads = Path('.h3-downloads').absolute(); downloads.mkdir(exist_ok=False)
    assets = spec['assets']; steps = []; pins = []; archive = None; imported = None; error = None
    for name, digest in spec['source_hashes'].items(): assert sha(name) == digest
    env = dict(os.environ, PYTHONNOUSERSITE='1', PIP_CONFIG_FILE='/dev/null',
        UV_NO_CONFIG='1', UV_CACHE_DIR=str(downloads/'uv-cache'), DS_BUILD_OPS='0',
        CUDA_VISIBLE_DEVICES='', OMP_NUM_THREADS='2', MKL_NUM_THREADS='2')

    def fetch(pin, path, limit):
        import requests
        with requests.get(pin['url'], stream=True, timeout=90) as response:
            response.raise_for_status(); size = 0
            with path.open('wb') as stream:
                for block in response.iter_content(1024*1024):
                    size += len(block); assert size <= limit; stream.write(block)
        assert sha(path) == pin['sha256']
        pins.append(dict(path=path.name, sha256=sha(path), bytes=size))

    def command(label, args, cwd=None, extra=None, timeout=1800):
        begin = time.perf_counter()
        with (out/(label+'.log')).open('w') as log:
            p = subprocess.run(args, cwd=cwd, env=dict(env, **(extra or {})),
                stdout=log, stderr=subprocess.STDOUT, timeout=timeout)
        steps.append(dict(step=label, returncode=p.returncode, wall_s=time.perf_counter()-begin))
        print('H3_ENVIRONMENT_STEP', label, p.returncode, flush=True)
        assert p.returncode == 0, label + ' failed; retain log'

    try:
        assert shutil.disk_usage('.').free >= 15_000_000_000
        py_tar = downloads/'python.tar.gz'; fetch(assets['python'], py_tar, 100_000_000)
        with tarfile.open(py_tar) as tar: tar.extractall(runtime, filter='data')
        python = runtime/'python/bin/python3.10'; assert python.is_file()
        wheel = downloads/'uv.whl'; fetch(assets['uv'], wheel, 50_000_000)
        with zipfile.ZipFile(wheel) as z:
            names = [n for n in z.namelist() if Path(n).name=='uv']; assert len(names)==1
            uv = downloads/'uv'; uv.write_bytes(z.read(names[0])); uv.chmod(0o755)
        command('create-venv', [str(python), '-m', 'venv', '--copies', str(runtime/'venv')], timeout=180)
        executable = runtime/'venv/bin/python'
        torch_pins = [r['name']+' @ '+r['url']+'#sha256='+r['sha256'] for r in assets['torch_wheels']]
        # DeepSpeed's metadata build imports torch even with all CUDA ops disabled.
        bootstrap = ['setuptools==75.6.0', 'wheel==0.45.1', 'packaging==24.2',
            'ninja==1.11.1.3', 'psutil==5.9.8', 'py-cpuinfo==9.0.0', *torch_pins]
        command('build-dependencies', [str(uv), 'pip', 'install', '--python', str(executable), *bootstrap])
        requirements = out/'requirements-input.txt'
        requirements.write_text('\n'.join([*assets['requirements'], *torch_pins])+'\n')
        lock = out/'requirements-lock.txt'
        command('resolve', [str(uv), 'pip', 'compile', str(requirements), '--python', str(executable),
            '--no-build-isolation', '--generate-hashes', '--output-file', str(lock)])
        command('sync', [str(uv), 'pip', 'sync', '--python', str(executable),
            '--no-build-isolation', '--require-hashes', str(lock)])
        command('pip-check', [str(uv), 'pip', 'check', '--python', str(executable)], timeout=120)
        source_paths = []
        for pin in assets['source_pins']:
            path = downloads/(pin['model']+'.tar.gz'); fetch(pin['archive'], path, 150_000_000)
            root = runtime/'source'/pin['model']; root.mkdir(parents=True)
            with tarfile.open(path) as tar:
                for member in tar.getmembers():
                    relative = Path(*Path(member.name).parts[1:])
                    assert '..' not in relative.parts and not relative.is_absolute()
                    if not member.isfile() or (relative.suffix not in ['.py','.txt','.toml','.yaml','.yml'] and relative.name!='LICENSE'):
                        continue
                    dest = root/relative; dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(tar.extractfile(member).read())
            for file in pin['files']:
                if (root/file['path']).is_file(): assert sha(root/file['path'])==file['sha256']
            source_paths.append(str(root))
        probe = runtime/'import_only.py'
        probe.write_text('''import importlib.metadata as md,json,sys
from pathlib import Path
from resemble_enhance.enhancer.inference import load_enhancer
from resemble_enhance.inference import inference,inference_chunk,merge_chunks
from look2hear.models import Apollo,BaseModel
Path('import-result.json').write_text(json.dumps(dict(python=sys.version,
 imports_pass=True,model_instantiated=False,audio_accessed=False,
 packages={d.metadata['Name']:d.version for d in md.distributions()}),indent=2)+'\\n')
''')
        command('import-only', [str(executable), str(probe)], cwd=runtime, timeout=240,
            extra=dict(PYTHONPATH=os.pathsep.join(source_paths), HF_HUB_OFFLINE='1'))
        imported = json.loads((runtime/'import-result.json').read_text())
        shutil.copyfile(runtime/'import-result.json', out/'import-result.json')
        shutil.copyfile(lock, runtime/'requirements.lock')
        (out/'downloads.json').write_text(json.dumps(pins, indent=2)+'\n')
        archive_path = out/'runtime.tar.gz'
        with tarfile.open(archive_path, 'w:gz', compresslevel=1) as tar:
            tar.add(runtime, arcname=runtime.name)
        archive = dict(path=archive_path.name, sha256=sha(archive_path), bytes=archive_path.stat().st_size)
    except Exception as exc:
        error = dict(type=type(exc).__name__, detail=str(exc)[:1500])
    result = dict(status='ERROR_H3_ENVIRONMENT' if error else 'COMPLETE_H3_ENVIRONMENT',
        utc=datetime.now(timezone.utc).isoformat(), source_ids=[], n_sources=0, study='H3',
        source_hashes=spec['source_hashes'], cohort_sha256=spec['cohort_sha256'],
        prereg_sha256=spec['prereg_sha256'], source_pin_sha256=spec['source_pin_sha256'],
        environment_archive=archive, imported=imported, error=error, steps=steps,
        model_calls=0, metric_calls=0, bootstrap_calls=0, audio_accessed=False,
        test_accessed=False, model_weights_accessed=False, wall_s=time.perf_counter()-started,
        files=[dict(path=p.name, sha256=sha(p)) for p in sorted(out.iterdir()) if p.is_file() and p.suffix!='.gz'])
    (out/'result.json').write_text(json.dumps(result, indent=2)+'\n')
    if error: raise RuntimeError('H3 environment failed; retained metadata and logs')
