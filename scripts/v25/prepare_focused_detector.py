"""Package the fixed TRAIN assets without executing audio or metric code locally."""
import argparse
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib
from prepare_t0 import unpack


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verified(job, rel):
    folder = Path('outputs/v25/jobs') / job; path = folder / 'collected' / rel
    manifest = json.loads((folder / 'manifest.json').read_text())
    assert manifest['status'] == 'COMPLETE'
    assert any(o['path'] == str(path) and o['sha256'] == sha(path) for o in manifest['outputs'])
    return path, manifest, json.loads(path.read_text())


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('code', choices=['E1', 'E9']); args = parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    assets, parent, result = verified('t5-assets-r2', 't5-assets/result.json')
    models, _, wheels = verified('machine-assets-r1', 'machine-assets/result.json')
    receipt = json.loads(Path('outputs/v25/provenance/machine_wheels_lquangnhtt.json').read_text())
    assert receipt['private_verified'] and receipt['archive_sha256'] == wheels['wheel_archive_sha256']
    cohort = Path('outputs/v25/cohorts/t5_train40.json')
    assert result['cohort_sha256'] == sha(cohort)
    ids = [r['source_id'] for r in sorted(result['rows'], key=lambda r:
        hashlib.sha256(('20261115:ML-pilot:' + r['source_id']).encode()).hexdigest())]
    phase = 'pilot' if args.code == 'E1' else 'validation'
    if phase == 'pilot': ids = ids[:4]
    old = unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'))
    files = {n: old['files'][n] for n in ['offline_bootstrap_worker.py', 'kaggle_runtime.py', 'wheels-expected.json']}
    for name, path in {
        'artifact_features.py': 'src/v25/toolkit/artifact_features.py', 'detectors.py': 'src/v25/toolkit/detectors.py',
        'align.py': 'src/v25/toolkit/align.py', 'injections.py': 'src/v25/toolkit/injections.py',
        'ear_validation.py': 'src/v25/toolkit/ear_validation.py', 'runlog.py': 'src/v25/engine/runlog.py',
        'test_ear_validation.py': 'tests/v25/test_ear_validation.py',
        'focused_detector_worker.py': 'scripts/v25/focused_detector_worker.py'}.items():
        files[name] = Path(path).read_text()
    for name, source in files.items():
        if name.endswith('.py'): ast.parse(source, filename=name)
    job = 't5-focus-' + args.code.lower() + '-' + phase + '-r1'
    ref = 'lquangnhtt/sc203-v25-' + job
    spec = dict(job=job, account='lquangnhtt', kernel_ref=ref,
        code_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
        phase=phase, code=args.code, source_ids=ids, cohort_sha256=sha(cohort), assets_sha256=sha(assets),
        bootstrap=old['spec']['offline_bootstrap'], machine_wheels=wheels,
        source_hashes={name: hashlib.sha256(source.encode()).hexdigest() for name, source in files.items()})
    blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files, spec=spec)).encode(), 9)).decode()
    code = '''import base64,json,sys,zlib,subprocess,tarfile,hashlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    bundle=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for name,source in bundle['files'].items():Path(name).write_text(source)
    sys.path.insert(0,str(Path.cwd()))
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(bundle['spec']['bootstrap'])
    def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
    if bundle['spec']['code']=='E1':
        pin=bundle['spec']['machine_wheels']
        archives=sorted(p for p in Path('/kaggle/input').rglob('machine-wheels.bin') if sha(p)==pin['wheel_archive_sha256'])
        assert archives
        wheels=Path('focus-wheels');wheels.mkdir()
        with tarfile.open(archives[0]) as tar:
            assert all(m.isfile() and Path(m.name).name==m.name for m in tar.getmembers())
            tar.extractall(wheels,filter='data')
        for item in pin['wheels']:assert sha(wheels/item['filename'])==item['sha256']
        required=[str(wheels/item['filename']) for item in pin['wheels'] if item['filename'].startswith('pyworld-')]
        assert len(required)==1
        subprocess.run([sys.executable,'-m','pip','install','-q','--no-index','--no-deps',*required],check=True)
    import torch
    torch.set_num_threads(2)
    with Path('focus-gate-tests.log').open('w') as log:
        subprocess.run([sys.executable,'test_ear_validation.py'],stdout=log,stderr=subprocess.STDOUT,check=True)
    from focused_detector_worker import main
    main(bundle['spec'])
'''.replace('__BLOB__', blob)
    ast.parse(code); folder = Path('outputs/v25/jobs') / job; folder.mkdir(exist_ok=False)
    (folder / 'run.py').write_text(code)
    metadata = dict(id=ref, title='SC203 v25 ' + job, code_file='run.py', language='python', kernel_type='script',
        is_private=True, enable_gpu=False, enable_internet=False,
        dataset_sources=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'] + ([receipt['ref']] if args.code == 'E1' else []),
        kernel_sources=[parent['kernel_ref']])
    manifest = dict(account='lquangnhtt', kernel_ref=ref, code_commit=spec['code_commit'],
        inputs=[dict(ref=str(p), sha256=sha(p)) for p in [assets, models, cohort]],
        source_hashes=spec['source_hashes'], script_sha256=sha(folder / 'run.py'), outputs=[],
        start_utc=None, end_utc=None, gpu_hours=0, cpu_hours=0, status='PREPARED', failure_cause=None,
        timeout_s=7200 if args.code == 'E1' else 3600, attempt=1, created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='focused-detector/result.json', collect_roots=['focused-detector', 'focus-gate-tests.log', 'runtime-lock.json'],
        source_ids=ids, code=args.code, phase=phase)
    for name, value in [('manifest.json', manifest), ('kernel-metadata.json', metadata)]:
        (folder / name).write_text(json.dumps(value, indent=2) + '\n')
    print(job, len(ids), 'PREPARED')


if __name__ == '__main__': main()
