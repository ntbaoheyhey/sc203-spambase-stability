"""Bind the diagnosed first CPU recovery for metadata transport only."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['.qa/v21/scripts', 'scripts/v21', 'scripts/v20']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc
from pack_job import pack, BASE

reenter()
root = BASE.parent/'v22/binary-evidence-transport-v1'
dest = BASE.parent/'v22/binary-evidence-verifier-preparation-v1'
name = 'bootstrap-binary-evidence-v22-r1'
assert not dest.exists() and not (BASE/name).exists()
manifest = read(root/'manifest.json')
verified = read(root/'verified.json')
assert verified['status'] == 'VERIFIED_PRIVATE_NONEXPANDING_EVIDENCE_INVENTORY'
assert verified['identity']['private'] and verified['identity']['version'] == 1
for p in (root/'manifest.json', root/'verified.json'):
    assert subprocess.check_output(['git', 'show', 'HEAD:'+str(p)]) == p.read_bytes()
progress('PRE-STEP v22/bind binary evidence CPU verifier: authority=v22 5c infrastructure recovery and 5e; duplicate check=cancelled original verifier and distinct absent recovery owner/intent; account=lquangnhtt/CPU only/GPU=0. Recovery 1 changes only transport: four non-expanding files and standard-library verification, eliminating tens of thousands of input mount files and dependency installation. Original cancellation root cause remains unknown; no scientific work is repeated.')
dest.mkdir(parents=True, exist_ok=False)
files = {n: '.qa/v21/scripts/'+n for n in ('stage_original_metadata_v22.py',
    'test_stage_original_metadata_v22.py', 'binary_evidence_worker_v22.py')}
for name_in_bundle, source in files.items():
    p = dest/'package'/name_in_bundle
    p.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, p)
tested = subprocess.run(['python3', 'test_stage_original_metadata_v22.py', '-v'], cwd=dest/'package',
    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
(dest/'tests.redacted.log').write_text(tested.stdout.replace(str(Path.home()), '<HOME>'))
assert tested.returncode == 0 and 'Ran 6 tests' in tested.stdout and tested.stdout.rstrip().endswith('OK')
pins = {p['name']:p for p in manifest['files']}
counts = {label:len(read(pins[filename]['source'])['files']) for label,filename in
    [('baseline','baseline-members.json'), ('f0','f0-members.json')]}
spec = dict(account=manifest['owner'], dataset=manifest['dataset'], files=manifest['files'],
    source_hashes={n:sha(p) for n,p in files.items()}, expected_files=counts,
    identity=dict(path=str(root/'verified.json'), sha256=sha(root/'verified.json')),
    recovery_of='bootstrap-expanded-metadata-v22', infrastructure_recovery=1,
    metric_calls=0, gpu=False)
folder = pack(name, manifest['owner'], files,
    'from binary_evidence_worker_v22 import main\nmain(bundle["spec"])', spec,
    timeout=1800, datasets=[manifest['dataset']])
record = dict(utc=utc(), status='PREPARED_BINARY_EVIDENCE_CPU_VERIFIER', folder=str(folder),
    tests=6, source_hashes=spec['source_hashes'], expected_files=counts,
    metric_calls=0, model_calls=0, gpu_hours=0, new_jobs=0)
(dest/'receipt.json').write_text(json.dumps(record, indent=2)+'\n')
shutil.copyfile(__file__, dest/Path(__file__).name)
progress('RESULT v22/binary evidence CPU recovery prepared; evidence='+str(dest/'receipt.json'))
checkpoint('v22 bind private binary evidence CPU verifier',
    'Submit the unique transport-only CPU verifier once; prepare the smallest complete F0 train-cache owner while it verifies exact bytes.', [dest, folder])
print(json.dumps(dict(status=record['status'], folder=str(folder), expected_files=counts)), flush=True)
