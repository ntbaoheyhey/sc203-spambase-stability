"""Seal expanded-mount contracts and prepare a single private CPU verifier."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

sys.path[:0] = ['.qa/v21/scripts', 'scripts/v21', 'scripts/v20']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc
from stage_expanded_metadata_v22 import restore_expanded
from pack_job import pack, BASE

reenter()
root = BASE.parent/'v22/blend-metadata-transport-v1'
dest = BASE.parent/'v22/expanded-metadata-preparation-v1'
name, account = 'bootstrap-expanded-metadata-v22', 'lquangnhtt'
assert not dest.exists() and not (BASE/name).exists()
identity_receipt = root/'operations/diagnose-listing-2026-11-11T081957.053138+0000/result.json'
proof = read(identity_receipt)
assert len(proof['matches']) == 1 and proof['matches'][0]['private'] and proof['matches'][0]['version'] == 1
manifest = read(root/'manifest.json')
pin = next(p for p in manifest['files'] if p['name'] == 'members.json')
assert sha(pin['source']) == pin['sha256']
progress('PRE-STEP v22/prepare expanded-mount certification: authority=v22 private asset transport and section 5e; duplicate check=original created dataset version 1 and private owner listing, new CPU owner absent, no scientific blend owner; account='+account+', CPU only/GPU=0. API pagination hit 429 and is parked, with no retry. Prepare owner-local mounted-byte verification after cooldown; preserve archive and all failed readbacks.')
dest.mkdir(parents=True, exist_ok=False)
files = {name: '.qa/v21/scripts/'+name for name in ('stage_original_metadata_v22.py',
    'stage_expanded_metadata_v22.py', 'test_stage_expanded_metadata_v22.py', 'expanded_metadata_worker_v22.py',
    'offline_bootstrap_worker.py')}
files['kaggle_runtime.py'] = 'scripts/v20/kaggle_runtime.py'
files['wheels-expected.json'] = str(BASE.parent/'v21/offline-wheels-v1/expected.json')
for target, source in files.items():
    path = dest/'package'/target; path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, path)
checked = subprocess.run(['python3', 'test_stage_expanded_metadata_v22.py', '-v'], cwd=dest/'package',
    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
(dest/'tests.redacted.log').write_text(checked.stdout.replace(str(Path.home()), '<HOME>'))
assert checked.returncode == 0 and 'Ran 6 tests' in checked.stdout and checked.stdout.rstrip().endswith('OK')
local = Path('.qa/v21/blend-metadata-stage-verification-v22')
started = time.monotonic()
verified = restore_expanded(local, pin['source'], pin, local)
verified['wall_seconds'] = time.monotonic()-started
assert verified['files'] == verified['reused'] == len(read(pin['source'])['files']) and verified['created'] == 0
previous = BASE/'bootstrap-cache-v2-lq'
runtime = read(BASE.parent/'v21/combined-cache-lq-v1/runtime-ready-v1.json')['accounts'][account]
assert sha(runtime['path']) == runtime['sha256'] and read(runtime['path'])['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP'
spec = dict(account=account, dataset=manifest['dataset'], members_pin=dict(sha256=pin['sha256']),
    expected_files=verified['files'], source_hashes={n: sha(p) for n,p in files.items()},
    offline_bootstrap=read(previous/'inputs.json')['offline_bootstrap'], metric_calls=0, gpu=False,
    required_bootstrap=runtime, private_identity=dict(path=str(identity_receipt), sha256=sha(identity_receipt)))
entry = 'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\nfrom expanded_metadata_worker_v22 import main\nmain(bundle["spec"])'
folder = pack(name, account, files, entry, spec, timeout=1800,
    datasets=read(previous/'spec.json')['datasets']+[manifest['dataset']])
record = dict(utc=utc(), status='PREPARED_EXPANDED_METADATA_CPU_VERIFIER', folder=str(folder), tests=6,
    local_original_metadata=verified, source_hashes=spec['source_hashes'], metric_calls=0, new_jobs=0, gpu_hours=0)
(dest/'receipt.json').write_text(json.dumps(record, indent=2)+'\n')
shutil.copyfile(__file__, dest/Path(__file__).name)
with Path('docs/v22/PARETO_PROTOCOL.md').open('a') as stream:
    stream.write('\n## '+record['utc']+' — expanded private metadata transport\n\nKaggle expanded the original tar archive into its dataset directory. Private owner/version identity is verified; the full API listing remains incomplete after HTTP 429 and is parked without retry. A new directory adapter requires every original file hash, rejects missing/extra files and symlinks, and preserves unchanged destination bytes and modification times. Six packaged synthetic tests and reuse of all 33,096 local original metadata files pass. The owner-local CPU verifier is prepared; remote byte verification remains pending. Evidence: `'+str(dest/'receipt.json')+'`. The original upload, two-file expectation and failed readbacks are retained; no archive is uploaded again and no scientific metric is repeated.\n')
progress('RESULT v22/expanded staging prepared: six tests and complete local hash reuse PASS; evidence='+str(dest/'receipt.json'))
checkpoint('v22 prepare expanded original metadata verification',
    'Submit the unique owner-local metadata CPU verifier; collect exact byte verification, then bind private blend scoring. Monitor original extension scorers; FGD/DFT remain gated.',
    [dest, folder, 'docs/v22/PARETO_PROTOCOL.md'])
print(json.dumps(dict(status=record['status'], folder=str(folder), files=verified['files'])), flush=True)
