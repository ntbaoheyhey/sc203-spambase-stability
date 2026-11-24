"""Bind a unique CPU verification of the existing W.2 dataset; code only on Mac."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import BASE, pack


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
    return dict(path=str(path), sha256=sha(path))


docs = reenter()
base = BASE.parent
readback_path = sorted((base / 'v23/dataset-created-reconciliation').glob('*/receipt.json'))[-1]
readback = read(pin(readback_path)['path'])
assert readback['status'] == 'PASS_EXISTING_PRIVATE_W2_DATASET_IDENTITY_AND_INVENTORY'
identity, = readback['matches']
assert identity['private'] and identity['version'] == 1
source = BASE / 'f0-dataset-r1-v23/collected-summary/prepared-dataset-v23'
package_meta = read(pin(source / 'package-manifest.json')['path'])
certificate = BASE / 'f0-cache-check-v23/collected/cache-consumer-bootstrap/result.json'
cert = read(pin(certificate)['path'])
assert cert['status'] == 'PASS_PREPARED_CACHE_CONTRACTS' and cert['tests'] == 10
prior = read(pin(BASE / 'f0-cache-check-v23/inputs.json')['path'])
assert cert['source_hashes'] == prior['source_hashes']
replay = pin(BASE / 'f0-sampler-v23/collected-summary/f0-sampler-replay/result.json')
manifest_path = BASE / 'f0-sampler-v23/collected-summary/prepared-f0-v23/manifest.json'
manifest = read(pin(manifest_path)['path'])
train_manifest = pin(manifest['original_manifest']['path'])
assert train_manifest == manifest['original_manifest']
sampler = read(pin(BASE / 'f0-sampler-v23/inputs.json')['path'])
name = 'f0-real-mount-v23'
dest = base / 'v23/real-mount-preparation-v1'
assert not dest.exists() and not (BASE / name).exists()
assert not any(name in row['ref'] for row in read(BASE / 'kaggle-runs.json')['runs'])
progress('PRE-STEP v23/W.2 actual mount preparation: authority=W.2/W.6 and 5b; duplicate check=existing private dataset version 1, original ten-test certificate and original W1 PASS; unique mount verifier has no job identity; account=lquangnhtt CPU/quota=0 GPU. Serialize code and small manifests on Mac only. Kaggle verifies archive plus every member hash and first/last consumer windows; no repeat sampler, encoding, training or metric.')
package = dest / 'package'
package.mkdir(parents=True, exist_ok=False)
files = {}
old = base / 'v23/cache-consumer-preparation-v1/package'
for key in ('offline_bootstrap_worker.py', 'kaggle_runtime.py', 'wheels-expected.json',
            'sonic_panel/__init__.py', 'sonic_panel/f0_prepared_cache.py',
            'sonic_panel/paired_decoder_training.py', 'sonic_panel/fgd_training.py', 'sonic_panel/fgd_budget.py'):
    source_path = old / key
    assert pin(source_path)['sha256'] == cert['source_hashes'][key]
    target = package / key
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source_path, target)
    files[key] = str(target)
worker = Path('.qa/v21/scripts/verify_prepared_mount_worker_v23.py')
target = package / worker.name
shutil.copyfile(worker, target)
files[worker.name] = str(target)
for item in (replay, train_manifest):
    files[item['path']] = item['path']
spec = dict(account=readback['account'], dataset=identity['ref'], dataset_id=identity['id'],
    dataset_version=identity['version'], readback=pin(readback_path),
    original_kernel=package_meta['original_kernel'], original_contract_certificate=pin(certificate),
    package_sha256=readback['package_manifest_sha256'], package_bytes=(source / 'package-manifest.json').stat().st_size,
    archive=package_meta['archive'], member_count=len(package_meta['files']),
    prepared_manifest_sha256=sha(manifest_path), replay=replay, train_manifest=train_manifest,
    bindings={key: manifest[key] for key in ('original_manifest', 'original_cache', 'sigma', 'training')},
    offline_bootstrap=sampler['offline_bootstrap'], source_hashes={key:sha(path) for key,path in files.items()})
datasets = read(pin(BASE / 'f0-cache-check-v23/spec.json')['path'])['datasets'] + [identity['ref']]
folder = pack(name, spec['account'], files,
    'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\nfrom verify_prepared_mount_worker_v23 import main\nmain(bundle["spec"])',
    spec, timeout=1800, datasets=datasets)
assert Path(read(folder / 'spec.json')['script']).stat().st_size < 1_000_000
record = dict(utc=utc(), status='PREPARED_EXISTING_W2_MOUNT_VERIFIER', documents=docs,
    folder=str(folder), dataset=identity, readback=pin(readback_path),
    package_manifest_sha256=spec['package_sha256'], source_hashes=spec['source_hashes'],
    original_certificate=pin(certificate), new_jobs=0, local_tests=False,
    model_calls=0, metric_calls=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/W.2 actual mount verifier prepared; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 prepare existing W2 mounted-byte verifier',
    'First-submit f0-real-mount-v23 once on the verified owner; preserve CPU pilots. Continue missing original Pareto collection. F1/F2 remain gated.', [dest, folder])
print(json.dumps(dict(folder=str(folder), dataset=identity, code_bytes=Path(read(folder / 'spec.json')['script']).stat().st_size)), flush=True)
