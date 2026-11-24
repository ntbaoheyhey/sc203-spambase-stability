"""Package the single CPU dependency remedy; no local model imports."""
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zlib

sys.path[:0] = ['scripts/v25', 'scripts/v24']
from prepare_t0 import unpack


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    assert shutil.disk_usage('.').free >= 50_000_000_000
    root = Path('outputs/v29/provenance')
    failure = root / 'v26-generality-audiosr-cost-r1_verified.json'
    assert read(failure)['status'] == 'VERIFIED_INFRASTRUCTURE_FAILURE'
    proof = root / 'audiosr_environment_verified.json'; base = read(proof)
    assert base['status'] == 'PASS_CPU_IMPORT_ONLY'
    folder = Path('outputs/v25/jobs/v26-generality-audiosr-env-r1')
    old = read(folder / 'manifest.json')
    assert old['status'] == 'COMPLETE' and old['end_utc']
    for pin in old['outputs']: assert sha(pin['path']) == pin['sha256']
    cost = unpack(Path('outputs/v25/jobs/v26-generality-audiosr-cost-r1/run.py'))['spec']
    source = Path('.qa/v29/audiosr-source') / ('versatile_audio_super_resolution-' + base['source_commit'])
    for name, digest in cost['upstream_file_hashes'].items(): assert sha(source / name) == digest
    tree = ast.parse((source / 'audiosr/utils.py').read_text())
    func = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'get_basic_config')
    config = ast.literal_eval(func.body[0].value)
    def targets(value):
        if isinstance(value, dict):
            if 'target' in value: yield value['target']
            for child in value.values(): yield from targets(child)
        elif isinstance(value, list):
            for child in value: yield from targets(child)
    assets = root / 'audiosr_dependency_remedy_assets.json'
    wheels = read(assets)['wheels']
    assert len(wheels) == 6 and {p['name'] for p in wheels} == {'matplotlib', 'contourpy', 'cycler', 'fonttools', 'kiwisolver', 'pyparsing'}
    imported = folder / 'collected/audiosr-env/import-result.json'
    worker = Path('scripts/v29/audiosr_dependency_repair_worker.py')
    files = {worker.name: worker.read_text()}; ast.parse(files[worker.name])
    hashes = {n: hashlib.sha256(v.encode()).hexdigest() for n, v in files.items()}
    spec = dict(source_commit=base['source_commit'], base_result_sha256=base['result_sha256'],
        base_archive=base['environment_archive'], base_lock_sha256=base['requirements_lock_sha256'],
        base_packages=read(imported)['packages'], upstream_file_hashes=cost['upstream_file_hashes'],
        config_targets=sorted(set(targets(config))), wheels=wheels, assets_sha256=sha(assets), source_hashes=hashes)
    blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files, spec=spec)).encode(), 9)).decode()
    code = ('import base64,json,sys,zlib\nfrom pathlib import Path\nBLOB="' + blob + '"\n'
        'if __name__=="__main__":\n    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n'
        '    for n,s in b["files"].items():Path(n).write_text(s)\n    sys.path.insert(0,str(Path.cwd()))\n'
        '    from audiosr_dependency_repair_worker import main\n    main(b["spec"])\n')
    ast.parse(code)
    job = 'v26-generality-audiosr-env-r2'; owner = 'mnhcutephoomaique'; ref = owner + '/sc203-' + job
    dest = Path('outputs/v25/jobs') / job; dest.mkdir(exist_ok=False)
    (dest / 'run.py').write_text(code)
    inputs = [failure, proof, imported, assets, worker, Path('scripts/v29/prepare_audiosr_dependency_repair.py'),
        Path('docs/v29/AUDIOSR_DEPENDENCY_REMEDY.md'), Path('docs/v26/prereg/AUDIOSR_FEASIBILITY.md')]
    metadata = dict(id=ref, title='SC203 ' + job, code_file='run.py', language='python', kernel_type='script',
        is_private=True, enable_gpu=False, enable_internet=True, dataset_sources=[], kernel_sources=[old['kernel_ref']])
    manifest = dict(account=owner, kernel_ref=ref, code_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
        inputs=[dict(ref=str(p), sha256=sha(p)) for p in inputs], source_hashes=hashes, script_sha256=sha(dest / 'run.py'),
        outputs=[], start_utc=None, end_utc=None, gpu_hours=0, cpu_hours=0, status='PREPARED', failure_cause=None,
        timeout_s=3600, attempt=2, infrastructure_remedy=1, created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='audiosr-env/result.json', collect_roots=['audiosr-env'], source_ids=[],
        phase='generality_environment', audio_access=False, model_weights_access=False, runtime_assets_only=True)
    for name, value in [('manifest.json', manifest), ('kernel-metadata.json', metadata)]:
        (dest / name).write_text(json.dumps(value, indent=2) + '\n')
    print(json.dumps(dict(job=job, ref=ref, config_targets=spec['config_targets'], new_wheels=len(wheels), submitted=False)))


if __name__ == '__main__':
    main()
