"""Read the cancelled verifier's original log through the streaming endpoint."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v16']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc
from common import redact

reenter()
base = Path('outputs/v16_20261108T162135Z')
folder = base/'v20b/bootstrap-expanded-metadata-v22'
prior = base/'v22/expanded-metadata-collections/2026-11-11T092037.027358+0000/result.json'
assert read(folder/'latest-status.json')['status'] == 'CANCEL_ACKNOWLEDGED'
assert read(prior)['error_type'] == 'RemoteStop' and read(prior)['message'] == '400'
dest = base/'v22/metadata-verifier-cancel-diagnosis-v1'
dest.mkdir(parents=True, exist_ok=False)
shutil.copyfile(__file__, dest/Path(__file__).name)
progress('PRE-STEP v22/diagnose cancelled original metadata verifier: authority=v22 5c/5e; duplicate check=original submission and retained HTTP400 from output-list endpoint, no recovery or new collector; account=lquangnhtt/GPU=0. Read the original log once through the separate bounded streaming endpoint before deciding any remedy.')
before = set((folder/'polls').glob('stream-*/summary.json'))
env = dict(os.environ, KAGGLE_CONFIG_DIR=str(Path.home()/'.config/sc203'))
with (dest/'command.log').open('x') as stream:
    child = subprocess.run(['.qa/v15-remote/bin/python', 'scripts/v20/kaggle_progress.py', str(folder)], env=env, stdout=stream, stderr=subprocess.STDOUT)
(dest/'command.redacted.log').write_text(redact((dest/'command.log').read_text()).replace(str(Path.home()), '<HOME>'))
created = sorted(set((folder/'polls').glob('stream-*/summary.json'))-before)
record = dict(utc=utc(), status='ORIGINAL_CANCEL_LOGS_OBSERVED' if created else 'PARKED_LOG_OBSERVER', returncode=child.returncode,
    original_submission=dict(path=str(folder/'submission.json'), sha256=sha(folder/'submission.json')),
    prior_observer=dict(path=str(prior), sha256=sha(prior)), new_jobs=0, metric_calls=0, gpu_hours=0,
    diagnosis_pending=True, original_job_preserved=True)
paths = [dest/Path(__file__).name, dest/'command.redacted.log', dest/'receipt.json']
for summary in created:
    record['observation'] = read(summary)
    record['log'] = dict(path=str(summary.parent/'live.redacted.log'), sha256=sha(summary.parent/'live.redacted.log'))
    paths.append(summary.parent)
(dest/'receipt.json').write_text(json.dumps(record, indent=2)+'\n')
progress('RESULT v22/original cancelled verifier logs: '+record['status']+'; evidence='+str(dest/'receipt.json')+'; diagnosis remains pending log inspection, original preserved.')
checkpoint('v22 inspect cancelled metadata verifier log', 'Read retained original verifier log, record concrete diagnosis/remedy, then continue shared sigma and F0 train cache prerequisites.', paths)
print(json.dumps(record), flush=True)
