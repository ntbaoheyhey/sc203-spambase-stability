"""Prepare collectors/binders for the distinct direct probe; never launch."""
from pathlib import Path
import shutil
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, reenter

reenter()
progress('PRE-STEP v23/direct probe continuation tools: authority=W.6/5b/fix-1; duplicate check=distinct direct probe identity, no scorer recovery submitted; account=none/GPU=0. Preserve original tools and change only the pinned diagnostic job identity; recovery still requires its COMPLETE passing certificate and original ERROR before metric entry.')
dest = Path('outputs/v16_20261108T162135Z/v23/direct-probe-tools-v1')
dest.mkdir(exist_ok=False)
for old_name, new_name, before, after in [
    ('collect_terminal_probe_v23.py', 'collect_direct_probe_v23.py',
     "assert folder.name == 'blend-plan-mount-check-v23'", "assert folder.name == 'blend-plan-mount-direct-r1-v23'"),
    ('prepare_scoped_pareto_recovery_v23.py', 'prepare_scoped_pareto_direct_v23.py',
     "probe = BASE / 'blend-plan-mount-check-v23'", "probe = BASE / 'blend-plan-mount-direct-r1-v23'")]:
    old = Path('.qa/v21/scripts') / old_name
    new = old.with_name(new_name)
    source = old.read_text()
    assert not new.exists() and source.count(before) == 1
    new.write_text(source.replace(before, after))
    shutil.copyfile(new, dest/new.name)
shutil.copyfile(__file__, dest/Path(__file__).name)
progress('RESULT v23/direct probe continuation tools prepared; no remote call or scientific execution; evidence='+str(dest))
checkpoint('v23 prepare direct probe continuation tools',
    'Collect the original direct probe once terminal; only its passing certificate can unlock a distinct owner-scoped scoring recovery. Preserve original gates.', [dest])
