"""Reconcile the completed extension in live state without replaying analysis."""
import json
from pathlib import Path
import py_compile
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc

reenter()
progress('PRE-STEP v22/combined state continuation: authority=v22 D-0, R.3 and fix-1; duplicate check=committed combined analysis/audit and absent report intent; account=none/GPU=0. Repair local reporting preparation binding (v2 receipt not yet created) and stale state selector; no statistical replay or metric.')
source = Path('scripts/v21/state_checkpoint.py')
old = "    audit_path = base.parent/'v21/phase-r-final-v1/audit.json'\n"
addition = old + "    combined_root = base.parent/'v22/phase-r-combined-v1'\n    if (combined_root/'analysis.json').exists():\n        analysis_path = combined_root/'analysis.json'\n        audit_path = combined_root/'audit.json'\n"
text = source.read_text()
assert text.count(old) == 1 and 'combined_root =' not in text
source.write_text(text.replace(old, addition))
py_compile.compile(str(source), doraise=True)
root = Path('outputs/v16_20261108T162135Z/v22/combined-state-continuation-v1')
root.mkdir(exist_ok=False)
shutil.copyfile(__file__, root/Path(__file__).name)
paths = [Path('outputs/v16_20261108T162135Z/v22/phase-r-combined-v1')/name for name in ('analysis.json', 'audit.json')]
for path in paths:
    assert subprocess.check_output(['git', 'show', 'HEAD:'+str(path)]) == path.read_bytes()
analysis, audit = map(read, paths)
assert analysis['decision_branch'] == 'CODEC_G2_ALLOWED' and audit['status'] == 'PASS'
assert len(analysis['sources']) == audit['sources'] == 100
(root/'receipt.json').write_text(json.dumps(dict(utc=utc(), status='COMBINED_STATE_SELECTOR_RECONCILED', inputs=[dict(path=str(p), sha256=sha(p)) for p in paths], implementation_sha256=sha(source), metric_calls=0, statistics_calls=0, local_tooling_diagnosis='Report v2 helper expected an absent preparation receipt; prepare v2 once before render. No report or analysis intent was repeated.'), indent=2)+'\n')
checkpoint('v22 reconcile completed extension in live state', 'Prepare missing report v2 receipt, render committed Phase R once, then bind F0 sigma/cache/profile prerequisites.', [source, root])
state = Path('docs/v21/STATE.md').read_text()
assert 'Phase R: CODEC_G2_ALLOWED; sources=100' in state and len(state.splitlines()) <= 60
print(json.dumps({'status':'COMBINED_STATE_VERIFIED', 'sources':100, 'branch':analysis['decision_branch']}))
