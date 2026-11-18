"""One CPU dependency remedy; preserve the completed runtime and model sources."""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tarfile
import time


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists()
    started = time.perf_counter()
    out = Path('audiosr-env'); out.mkdir()
    runtime = Path('audiosr-runtime').absolute()
    record = dict(status='ERROR_AUDIOSR_ENVIRONMENT', utc=datetime.now(timezone.utc).isoformat(),
        remedy=1, model_calls=0, metric_calls=0, gpu_h=0, audio_accessed=False,
        model_weights_accessed=False, official_test_accessed=False, quality_verdict='NOT_MEASURED',
        cpu_feasibility_only=True, source_commit=spec['source_commit'], source_hashes=spec['source_hashes'],
        base_result_sha256=spec['base_result_sha256'], assets_sha256=spec['assets_sha256'], steps=[])
    env = dict(os.environ, PYTHONNOUSERSITE='1', PIP_CONFIG_FILE='/dev/null',
               CUDA_VISIBLE_DEVICES='', PIP_DISABLE_PIP_VERSION_CHECK='1')

    def command(label, args, cwd=None, extra=None):
        begin = time.perf_counter()
        with (out / (label + '.log')).open('w') as log:
            proc = subprocess.run(args, cwd=cwd, env=dict(env, **(extra or {})),
                stdout=log, stderr=subprocess.STDOUT, timeout=600)
        record['steps'].append(dict(step=label, returncode=proc.returncode, wall_s=time.perf_counter()-begin))
        assert proc.returncode == 0, label + ' failed; retained log'

    try:
        assert shutil.disk_usage('.').free > 12_000_000_000 and not runtime.exists()
        matches = [p for p in Path('/kaggle/input').rglob('audiosr-env/result.json')
                   if sha(p) == spec['base_result_sha256']]
        assert len(matches) == 1
        old = json.loads(matches[0].read_text())
        assert old['environment_archive'] == spec['base_archive']
        archive = matches[0].parent / spec['base_archive']['path']
        assert sha(archive) == spec['base_archive']['sha256']
        assert archive.stat().st_size == spec['base_archive']['bytes']
        record['base_archive_verified'] = spec['base_archive']
        with tarfile.open(archive) as bundle:
            assert all(p.name == 'audiosr-runtime' or p.name.startswith('audiosr-runtime/') for p in bundle.getmembers())
            bundle.extractall(Path.cwd(), filter='data')
        source_roots = [p for p in (runtime / 'source').iterdir() if (p / 'audiosr/pipeline.py').exists()]
        assert len(source_roots) == 1
        source = source_roots[0]
        for name, digest in spec['upstream_file_hashes'].items():
            assert sha(source / name) == digest, name
        record['upstream_source_hashes_verified'] = len(spec['upstream_file_hashes'])
        old_lock = runtime / 'requirements.lock'
        assert sha(old_lock) == spec['base_lock_sha256']
        old_lock_text = old_lock.read_text()
        executable = runtime / 'venv/bin/python'
        downloads = Path('.audiosr-repair-wheels').absolute(); downloads.mkdir()
        import requests
        pins = []
        for pin in spec['wheels']:
            target = downloads / pin['filename']
            with requests.get(pin['url'], stream=True, timeout=90) as response:
                response.raise_for_status()
                size = 0
                with target.open('wb') as stream:
                    for block in response.iter_content(1024 * 1024):
                        size += len(block); assert size <= pin['bytes']; stream.write(block)
            assert size == pin['bytes'] and sha(target) == pin['sha256']
            pins.append(dict(name=pin['name'], version=pin['version'], sha256=sha(target), bytes=size))
        install = out / 'repair-input.txt'
        install.write_text(''.join(p['name'] + ' @ ' + (downloads / p['filename']).as_uri()
            + ' --hash=sha256:' + p['sha256'] + '\n' for p in spec['wheels']))
        command('install', [str(executable), '-m', 'pip', 'install', '--no-deps', '--no-index',
            '--require-hashes', '-r', str(install)])
        command('pip-check', [str(executable), '-m', 'pip', 'check'])
        probe = runtime / 'config_import_probe.py'
        probe.write_text('''import importlib,importlib.metadata as md,json,sys
from pathlib import Path
from audiosr.pipeline import build_model,super_resolution_long_audio
from audiosr.utils import get_basic_config
def targets(value):
    if isinstance(value,dict):
        if 'target' in value: yield value['target']
        for child in value.values(): yield from targets(child)
    elif isinstance(value,list):
        for child in value: yield from targets(child)
names=sorted(set(targets(get_basic_config())))
for name in names:
    module,cls=name.rsplit('.',1)
    assert callable(getattr(importlib.import_module(module),cls)),name
report=dict(python=sys.version,imports_pass=True,model_instantiated=False,audio_accessed=False,
 config_targets=names,packages={d.metadata['Name']:d.version for d in md.distributions()})
Path('import-result.json').write_text(json.dumps(report,indent=2)+'\\n')
''')
        command('config-import', [str(executable), str(probe)], cwd=runtime,
            extra=dict(PYTHONPATH=str(source), HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1',
                       HF_HOME=str(runtime / 'hf-cache'), MPLBACKEND='Agg'))
        imported = json.loads((runtime / 'import-result.json').read_text())
        normalize = lambda values: {re.sub(r'[-_.]+', '-', k).lower(): v for k, v in values.items()}
        before = normalize(spec['base_packages']); after = normalize(imported['packages'])
        added = {p['name']: p['version'] for p in spec['wheels']}
        assert not set(before).intersection(added)
        assert all(after.get(k) == v for k, v in before.items())
        assert after == dict(before, **added), 'Only pinned missing packages may be added'
        assert imported['config_targets'] == spec['config_targets']
        assert imported['model_instantiated'] is imported['audio_accessed'] is False
        shutil.copyfile(runtime / 'import-result.json', out / 'import-result.json')
        lock = old_lock_text + '\n# Bounded dependency remedy 1; original packages unchanged\n'
        lock += ''.join(p['name'] + '==' + p['version'] + ' --hash=sha256:' + p['sha256'] + '\n' for p in spec['wheels'])
        old_lock.write_text(lock); (out / 'requirements-lock.txt').write_text(lock)
        (out / 'download-receipt.json').write_text(json.dumps(pins, indent=2) + '\n')
        record.update(imported=imported, base_packages_unchanged=True, added_packages=added,
                      requirements_lock_sha256=sha(old_lock))
        archive = out / 'runtime.tar.gz'
        with tarfile.open(archive, 'w:gz', compresslevel=1) as bundle:
            bundle.add(runtime, arcname=runtime.name)
        record['environment_archive'] = dict(path=archive.name, sha256=sha(archive), bytes=archive.stat().st_size)
        record['status'] = 'COMPLETE_AUDIOSR_ENVIRONMENT'
    except Exception as exc:
        record['error'] = dict(type=type(exc).__name__, detail=re.sub(r'https?://\S+', '[URL]', str(exc))[:2000])
    record['wall_s'] = time.perf_counter() - started
    record['files'] = [dict(path=p.name, sha256=sha(p), bytes=p.stat().st_size)
        for p in sorted(out.iterdir()) if p.is_file() and p.name != 'runtime.tar.gz']
    (out / 'result.json').write_text(json.dumps(record, indent=2) + '\n')
    if record['status'].startswith('ERROR'):
        raise RuntimeError('AudioSR dependency remedy failed; retained result and logs')
