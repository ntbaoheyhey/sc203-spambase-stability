"""Finish an interrupted local access checkpoint; never replay remote reads/writes."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, sha, utc

assert not Path('STOP').exists() and shutil.disk_usage('.').free >= 50_000_000_000
assert not subprocess.check_output(['git', 'diff', '--cached', '--name-only']).strip()
root = Path('outputs/v16_20261108T162135Z')
op = root / 'v21/operations/plan-access-verify-2026-11-11T120938.374374+0000'
result = read(op / 'result.json')
assert result['passed'] and result['account'] == 'vientaifjs'
for key in ('receipt', 'plan'):
    assert sha(result[key]['path']) == result[key]['sha256']
state = Path('docs/v21/STATE.md').read_text()
assert 'v21 private plan input verify vientaifjs' in state
saved = root / 'v21/state-checkpoints/2026-11-11T121115.742234+0000/evidence.json'
assert saved.exists() and str(saved) in state
dest = root / 'v22/pending-access-checkpoint-recovery' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
for name in ('STATE.md', 'HANDOFF_v21.md'):
    shutil.copyfile(Path('docs/v21') / name, dest / ('inherited-' + name))
progress('PRE-STEP v22/finish inherited local checkpoint: authority=fix-1 and v22 D-0; duplicate check=successful original vientaifjs verification receipt, empty index and exact pending STATE; account=none/GPU=0. Re-entry refused uncommitted STATE before remote work. Preserve original snapshot and finish its interrupted checkpoint; never repeat verification or collectors.')
record = dict(utc=utc(), status='ORIGINAL_ACCESS_RECEIPT_RECONCILED',
    operation=dict(path=str(op / 'result.json'), sha256=sha(op / 'result.json')),
    original_state=dict(path=str(dest / 'inherited-STATE.md'), sha256=sha(dest / 'inherited-STATE.md')),
    diagnosis='Previous session stopped after STATE generation and before exact-path commit; original verification had already passed. Current re-entry and two poll helpers refused before network operations.',
    metric_calls=0, remote_replays=0, original_collectors_preserved=True)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v22/local checkpoint reconciled: evidence=' + str(dest / 'receipt.json') + '; no remote operation repeated.')
checkpoint('v22 finish interrupted private-input checkpoint',
    'Reconcile original F0 cache/profile receipts, then continue unique EC and native-mono owners; preserve the active original blend collector.',
    [dest, saved, op / 'result.json', op / 'command.redacted.log', op / 'plan_input_access.py', Path(result['receipt']['path']).parent])
print(json.dumps(record), flush=True)
