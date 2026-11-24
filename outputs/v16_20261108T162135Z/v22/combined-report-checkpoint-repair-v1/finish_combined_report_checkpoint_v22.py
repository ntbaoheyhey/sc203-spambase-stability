"""Finish the original report checkpoint while preserving its hashed SVG bytes."""
import fcntl
import json
from pathlib import Path
import shutil
import subprocess
import sys
sys.path[:0]=['scripts/v21','scripts/v20']
from phase_r_step import checkpoint,progress,read,sha,utc

base=Path('outputs/v16_20261108T162135Z')
root=base/'v22/phase-r-combined-v1/report'
receipt=read(root/'receipt.json')
for item in [receipt['report'],receipt['figure'],*receipt['inputs']]:
    assert sha(item['path'])==item['sha256']
assert not Path('STOP').exists() and shutil.disk_usage('.').free>=50_000_000_000
allowed=['docs/v20/PROGRESS.md','docs/v21/HANDOFF_v21.md','docs/v21/REPORT_v21.md','docs/v21/STATE.md',
    'docs/v22/PHASE_R_FINAL.md','docs/v22/RECONCILE_v22.md',str(base/'v21/state-checkpoints/2026-11-11T092214.645126+0000/evidence.json'),
    str(root/'chain.svg'),str(root/'receipt.json')]
with (base/'local-only/watch/git-publication.lock').open('a') as guard:
    fcntl.flock(guard,fcntl.LOCK_EX)
    staged=subprocess.check_output(['git','diff','--cached','--name-only'],text=True).splitlines()
    assert set(staged)==set(allowed), 'Preserve unrelated index entries'
    subprocess.run(['git','restore','--staged','--',*allowed],check=True)
dest=base/'v22/combined-report-checkpoint-repair-v1'; dest.mkdir()
shutil.copyfile(__file__,dest/Path(__file__).name)
(dest/'receipt.json').write_text(json.dumps(dict(utc=utc(),status='LOCAL_CHECKPOINT_WHITESPACE_REPAIR',
    original_report_receipt=dict(path=str(root/'receipt.json'),sha256=sha(root/'receipt.json')),
    diagnosis='git diff --check rejected valid Matplotlib SVG trailing path spaces. Add one exact generated-file whitespace attribute, preserving original report/figure and all hashes. No metric/statistical replay.',
    recovered_index_paths=allowed,scientific_calls=0),indent=2)+'\n')
progress('LOCAL TOOLING REPAIR v22/final report checkpoint: valid generated SVG path spacing failed Git whitespace check. Preserve every report/figure byte and original receipt hash; exact-file .gitattributes convention matches prior Phase R figures. Restore only this failed checkpoint index, then commit/push exact paths; no analysis or metric rerun.')
checkpoint('v22 finish registered Phase R report checkpoint','Retrieve original forty-source EC/R7 arrays for shared F0 sigma, diagnose cancelled metadata verifier, and bind train cache/profile prerequisites.',[*allowed,'.gitattributes',dest])
print(json.dumps(dict(status='REPORT_COMMITTED',branch=receipt['decision_branch'])))
