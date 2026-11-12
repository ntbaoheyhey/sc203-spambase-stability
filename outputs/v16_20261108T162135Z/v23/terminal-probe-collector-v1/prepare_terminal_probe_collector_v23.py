"""Retain the old collector; recognize Kaggle's acknowledged terminal cancel."""
from pathlib import Path
import sys
import shutil

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, reenter

reenter()
progress('PRE-STEP v23/terminal probe collector repair: authority=W.6/5e/fix-1; duplicate check=original mount probe identity and terminal CANCEL_ACKNOWLEDGED, no replacement submission; account=none/GPU=0. Preserve old collector; recognize the documented terminal status for small original JSON/log collection only.')
source = Path('.qa/v21/scripts/collect_pareto_results_v23.py')
target = Path('.qa/v21/scripts/collect_terminal_probe_v23.py')
old = "status not in ('COMPLETE', 'ERROR', 'CANCELLED')"
new = "status not in ('COMPLETE', 'ERROR', 'CANCELLED', 'CANCEL_ACKNOWLEDGED')"
text = source.read_text()
assert text.count(old) == 1 and not target.exists()
target.write_text(text.replace(old, new))
dest = Path('outputs/v16_20261108T162135Z/v23/terminal-probe-collector-v1')
dest.mkdir(exist_ok=False)
shutil.copyfile(target, dest / target.name)
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/terminal probe collector prepared; no remote request or local scientific execution; evidence=' + str(dest))
checkpoint('v23 recognize terminal mount-probe cancellation',
           'Collect original cancelled mount-probe logs, diagnose before a distinct bounded recovery; preserve running F0 gates.', [dest])
