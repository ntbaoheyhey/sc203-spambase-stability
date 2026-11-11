"""Bind a metadata-only certification to the original sparse blend seals."""
import ast
import base64
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zlib

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'src']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import BASE, pack


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), str(path)
    return dict(path=str(path), sha256=sha(path))


def main():
    reenter()
    root = BASE.parent
    dest = root / 'v22/blend-sparse-bootstrap-binding-v1'
    name = 'blend-sparse-check-v22'
    assert not dest.exists() and not (BASE / name).exists()
    original = BASE / 'blend-dev-source-01-v22'
    original_spec = read(pin(original / 'spec.json')['path'])
    assert read(pin(original / 'submission-result.json')['path'])['status'] == 'SUBMITTED_VERIFIED_PRIVATE_CPU'
    source = Path(original_spec['script'])
    assert pin(source)['sha256'] == original_spec['script_sha256']
    tree = ast.parse(source.read_text())
    encoded, = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
        and isinstance(n.func, ast.Attribute) and n.func.attr == 'b64decode']
    payload = json.loads(zlib.decompress(base64.b64decode(encoded)))
    old = read(pin(original / 'inputs.json')['path'])
    assert old == payload['spec']
    prepared_pin = pin(root / 'v22/blend-sparse-cache-preparation-v2/receipt.json')
    prepared = read(prepared_pin['path'])
    assert prepared['tests'] == 12
    audit_pin = pin(root / 'v22/blend-sparse-original-audit-v2/receipt.json')
    audit = read(audit_pin['path'])
    assert audit['status'] == 'PASS_ORIGINAL_SPARSE_BLEND_SEALS'
    assert audit['preparation'] == prepared_pin
    collection_pin = audit['owner']['collection']
    assert pin(collection_pin['path']) == collection_pin
    collection = read(collection_pin['path'])
    assert all(sha(p['path']) == p['sha256'] for p in collection['files'])
    progress('PRE-STEP v22/bind sparse metadata runtime certification: authority=v22 V change 2 and 5b/5e; duplicate check=original sparse collection and 10864-seal audit pinned, no certification intent; account=lquangnhtt CPU/GPU=0. Reuse original private binary metadata and twelve tested seal contracts; no model, audio or metric request.')
    dest.mkdir(parents=True, exist_ok=False)
    files = {}
    for filename, content in payload['files'].items():
        path = dest / 'package' / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
        files[filename] = str(path)
    sparse_hashes = {}
    for filename, digest in prepared['source_hashes'].items():
        path = root / 'v22/blend-sparse-cache-preparation-v2' / filename
        assert pin(path)['sha256'] == digest
        files[filename] = str(path)
        sparse_hashes[filename] = digest
    worker = dest / 'blend_sparse_bootstrap_v22.py'
    shutil.copyfile('.qa/v21/scripts/blend_sparse_bootstrap_v22.py', worker)
    files[worker.name] = str(worker)
    sparse_hashes[worker.name] = sha(worker)
    for item in [collection_pin, audit_pin, *collection['files']]:
        path = Path(item['path'])
        assert pin(path)['sha256'] == item['sha256']
        files[str(path)] = str(path)
    spec = {key: old[key] for key in ('account', 'offline_bootstrap', 'runtime_bootstrap',
        'metadata_certification', 'metadata_dataset')}
    spec.update(sparse_source_hashes=sparse_hashes, original_sparse_owner=audit['owner'],
        original_sparse_audit=audit_pin)
    assert spec['account'] == 'lquangnhtt'
    subprocess.run(['python3', '-m', 'py_compile', *[p for n, p in files.items() if n.endswith('.py')]], check=True)
    entry = ('import time\nsession_started=time.monotonic()\n'
        'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\n'
        'from blend_sparse_bootstrap_v22 import main\nmain(bundle["spec"],session_started)')
    folder = pack(name, spec['account'], files, entry, spec, timeout=1800,
        datasets=original_spec['datasets'], kernels=[])
    record = dict(utc=utc(), status='BOUND_SPARSE_METADATA_CERTIFICATION', folder=str(folder),
        original_owner=pin(original / 'submission.json'), private_original_inputs=pin(original / 'submission-result.json'),
        original_spec=pin(original / 'spec.json'), audit=audit_pin, preparation=prepared_pin,
        reused_datasets=original_spec['datasets'], new_jobs=0, gpu_hours=0, metric_calls=0,
        next='First-submit metadata-only sparse certification with the unchanged original private datasets; collect full train cache and start its CPU audit independently.')
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    progress('RESULT v22/sparse runtime certification bound; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 bind sparse blend seal runtime certification', record['next'], [dest, folder])
    print(json.dumps(dict(folder=str(folder), datasets=len(original_spec['datasets']), sealed_requests=audit['sealed_requests'])), flush=True)


if __name__ == '__main__':
    main()
