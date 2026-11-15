"""Package T0 from verified train assets; Mac orchestration only."""
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import random
import subprocess
import zlib

ROOT = Path('outputs/v16_20261108T162135Z/v20b')


def unpack(path):
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and len(node.value) > 1000:
            try:
                return json.loads(zlib.decompress(base64.b64decode(node.value)))
            except (ValueError, zlib.error):
                pass
    raise ValueError('No prior job bundle: '+str(path))


def main():
    assert not Path('STOP').exists()
    job = 't0-acceptance-r1'
    folder = Path('outputs/v25/jobs')/job; folder.mkdir(parents=True, exist_ok=True)
    manifest_path = folder/'manifest.json'
    if manifest_path.exists():
        assert json.loads(manifest_path.read_text())['status'] == 'PREPARED', 'Reconcile existing submitted job'
    names = ['baseline-gen-dev-pilot']+[f'baseline-gen-dev{i}-assets' for i in range(1, 5)]
    old = [unpack(ROOT/n/'run.py') for n in names]
    boot = unpack(ROOT/'bootstrap-sir-offline/run.py')
    rows = [r for b in old for r in b['spec']['rows']]
    assert len(rows) == 448 and len({r['source_id'] for r in rows}) == 64
    rng = random.Random(20261115)
    by_source = {}
    for row in rows:
        assert row['official_split'] == 'train'
        by_source.setdefault(row['source_id'], []).append(row)
    sources = sorted(by_source); rng.shuffle(sources)
    first = [rng.choice(sorted(by_source[s], key=lambda r:r['id'])) for s in sources]
    used = {r['id'] for r in first}
    rest = [r for r in sorted(rows, key=lambda r:r['id']) if r['id'] not in used]; rng.shuffle(rest)
    items = first+rest[:136]
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    spec = dict(job=job, account='lquangnhtt', code_commit=commit,
        dataset_revision=old[0]['spec']['dataset_revision'], assets=old[0]['spec']['assets'],
        input_results=[b['spec']['input_result_sha256'] for b in old],
        items=items, selection_seed=20261115, bootstrap=boot['spec'])
    files = {n:old[0]['files'][n] for n in ['model.py','utils.py','configs/tangoflux_config.yaml']}
    for name in ['offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json']:
        files[name] = boot['files'][name]
    for name in ['core.py','reference.py','runlog.py']:
        files[name] = (Path('src/v25/engine')/name).read_text()
    files['t0_worker.py'] = Path('scripts/v25/t0_worker.py').read_text()
    files['test_engine.py'] = Path('tests/v25/test_engine.py').read_text()
    files['t0-spec.json'] = json.dumps(spec, indent=2)+'\n'
    for name, source in files.items():
        if name.endswith('.py'):
            ast.parse(source, filename=name)
    blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files, spec=spec)).encode(),9)).decode()
    code = '''import base64,json,zlib,sys
from pathlib import Path
BLOB = "__BLOB__"
if __name__ == '__main__':
    bundle=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for name,source in bundle['files'].items():
        p=Path(name);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(source)
    sys.path.insert(0,str(Path.cwd()))
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(bundle['spec']['bootstrap'])
    import subprocess
    with Path('t0-unit-tests.log').open('w') as log:
        subprocess.run([sys.executable,'-m','unittest','test_engine','-v'],stdout=log,stderr=log,check=True)
    from t0_worker import main
    main(bundle['spec'])
'''.replace('__BLOB__',blob)
    (folder/'run.py').write_text(code)
    (folder/'items.json').write_text(json.dumps(items,indent=2)+'\n')
    kernels = [json.loads((ROOT/n/'spec.json').read_text())['kernels'][0] for n in names]
    # Reuse the already verified private bootstrap output, including offline-wheels.bin.
    kernels.append('sirvesta128/sc203-v20-bootstrap-sir-offline-20261110')
    metadata = dict(id='lquangnhtt/sc203-v25-t0-acceptance-r1',
        title='SC203 v25 T0 acceptance r1', code_file='run.py', language='python',
        kernel_type='script', is_private=True, enable_gpu=True, enable_internet=False,
        dataset_sources=['lquangnhtt/sc203-frozen-assets-20261106'], kernel_sources=kernels)
    (folder/'kernel-metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
    manifest = dict(account='lquangnhtt', kernel_ref=metadata['id'], code_commit=commit,
        inputs=[dict(ref=str(ROOT/n/'run.py'),sha256=hashlib.sha256((ROOT/n/'run.py').read_bytes()).hexdigest()) for n in names],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},
        script_sha256=hashlib.sha256(code.encode()).hexdigest(),
        item_list_sha256=hashlib.sha256((folder/'items.json').read_bytes()).hexdigest(),
        outputs=[], start_utc=None, end_utc=None, gpu_hours=0, cpu_hours=0,
        created_utc=datetime.now(timezone.utc).isoformat(), status='PREPARED',
        failure_cause=None, timeout_s=5400, attempt=1)
    manifest_path.write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(dict(job=job, n_items=len(items), precision_sources=len(first),
        parity_items=16, kernel_sources=len(kernels), script_bytes=len(code))))


if __name__ == '__main__':
    main()
