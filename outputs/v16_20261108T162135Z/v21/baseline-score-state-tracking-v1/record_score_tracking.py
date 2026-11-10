"""Include uniquely prepared baseline scoring identities in compact live state."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import reenter, progress, checkpoint, read, sha, utc

reenter()
progress('PRE-STEP 5e/baseline status tracking preparation: authority=AUTHORIZATION.md fix-1/section-5b and fix-3; duplicate check=state writer tracks inference but not new baseline-score prefix; account=none/GPU=0. Extend operational inventory only; no scientific source or receipt changes.')
target = Path('scripts/v21/state_checkpoint.py')
original = target.read_text()
old = "'baseline-gen-')):"
new = "'baseline-gen-', 'baseline-score-')):"
assert original.count(old) == 1 and new not in original
scratch = Path('.qa/v21/scripts/state_checkpoint_score_tracking.py')
scratch.write_text(original.replace(old, new))
subprocess.run(['python3', '-m', 'py_compile', str(scratch), '.qa/v21/scripts/poll_overnight_once.py'], check=True)
before = sha(target)
shutil.copyfile(scratch, target)
dest = Path('outputs/v16_20261108T162135Z/v21/baseline-score-state-tracking-v1')
dest.mkdir(exist_ok=False)
for name in ['record_score_tracking.py', 'poll_overnight_once.py', 'state_checkpoint_score_tracking.py']:
    shutil.copyfile(Path('.qa/v21/scripts')/name, dest/name)
(dest/'result.json').write_text(json.dumps(dict(utc=utc(), status='PREPARED_BASELINE_SCORE_STATE_TRACKING',
    before_sha256=before, after_sha256=sha(target), inventory_only=True, new_jobs=0, metric_calls=0), indent=2)+'\n')
progress('RESULT 5e/baseline status tracking: prepared score identities included in compact state; one-pass polls retain existing source owners. Evidence='+str(dest/'result.json'))
checkpoint('v21 include baseline score owners in live state',
    'Finish private input verification and submit the original CPU baseline score pilot; monitor all Phase R and baseline owners within nine minutes.',
    [dest, target])
