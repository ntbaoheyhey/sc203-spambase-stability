"""Prepare the sole pinned-runtime CPU check for the new DFT implementation."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc
from pack_job import pack, BASE

reenter()
name, account = 'bootstrap-dft-v22', 'mnhcutephoomaique'
dest = BASE.parent/'v22/dft-bootstrap-preparation-v1'
assert not dest.exists() and not (BASE/name).exists()
original = BASE/'bootstrap-cache-v2-mnh'
proof = read(BASE.parent/'v21/combined-cache-lq-v1/runtime-ready-v1.json')['accounts'][account]
assert sha(proof['path']) == proof['sha256']
assert read(proof['path'])['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP'
for pin in read(original/'metadata-collection.json')['files']:
    assert sha(pin['path']) == pin['sha256']
progress('PRE-STEP v22/DFT pinned synthetic CPU preparation: authority=v22 mandatory DFT and section 5e; duplicate check=DFT local-only receipt and unique absent bootstrap identity; account='+account+', CPU/GPU=0. Reuse passing owner-local offline wheel cache; no audio, scientific metric, pretrained model or training.')
dest.mkdir(parents=True)
files = {
    'kaggle_runtime.py': 'scripts/v20/kaggle_runtime.py',
    'offline_bootstrap_worker.py': '.qa/v21/scripts/offline_bootstrap_worker.py',
    'dft_bootstrap_v22.py': '.qa/v21/scripts/dft_bootstrap_v22.py',
    'wheels-expected.json': str(BASE.parent/'v21/offline-wheels-v1/expected.json'),
    'sonic_panel/__init__.py': 'src/sonic_panel/__init__.py',
    'sonic_panel/fgd.py': 'src/sonic_panel/fgd.py',
    'sonic_panel/dft.py': 'src/sonic_panel/dft.py',
    'tests/v22/test_dft.py': 'tests/v22/test_dft.py',
}
subprocess.run(['python3', '-m', 'py_compile', *[p for p in files.values() if p.endswith('.py')]], check=True)
spec = dict(account=account, source_hashes={n:sha(p) for n,p in files.items()}, expected_tests=6,
    offline_bootstrap=read(original/'inputs.json')['offline_bootstrap'], required_bootstrap=proof,
    training=False, metric_calls=0, model_downloads_allowed=False,
    purpose='New DFT synthetic information-boundary, capacity, off-path and gradient contracts only')
folder = pack(name, account, files,
    'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\nfrom dft_bootstrap_v22 import main\nmain(bundle["spec"])',
    spec, timeout=1800, datasets=read(original/'spec.json')['datasets'])
record = dict(utc=utc(), status='PREPARED_SYNTHETIC_DFT_CPU', folder=str(folder),
    expected_tests=6, source_hashes=spec['source_hashes'], prior_runtime=proof,
    new_jobs=0, scientific_metric_calls=0, gpu_hours=0)
with (dest/'receipt.json').open('x') as stream:
    json.dump(record, stream, indent=2)
for path in (Path(__file__), Path('.qa/v21/scripts/dft_bootstrap_v22.py')):
    shutil.copyfile(path, dest/path.name)
progress('RESULT v22/DFT runtime bundle prepared; pinned offline CPU only, training gate remains closed; evidence='+str(dest/'receipt.json'))
checkpoint('v22 prepare pinned DFT runtime contracts',
    'Submit the unique CPU DFT bootstrap once; preserve original extension jobs and prepare matched F0 integration while training remains gated.', [dest, folder])
print(json.dumps(dict(status=record['status'], folder=str(folder))), flush=True)
