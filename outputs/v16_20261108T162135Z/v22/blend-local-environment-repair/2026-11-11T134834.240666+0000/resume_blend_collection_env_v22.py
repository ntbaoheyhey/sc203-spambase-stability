"""Repair the local SC203 config boundary before continuing original transport."""
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

reenter()
root = Path('outputs/v16_20261108T162135Z')
prior = root / 'v22/blend-owned-collection/2026-11-11T134146.278102+0000'
assert read(prior / 'receipt.json')['error_type'] == 'AssertionError'
assert not (prior / 'transport').exists()
boundary = Path('scripts/v16/remote.py').read_text()
assert boundary.index("assert os.environ.get('KAGGLE_CONFIG_DIR')") < boundary.index('self.dest=Path(dest)')
assert os.environ.get('KAGGLE_CONFIG_DIR') in (None, str(Path.home() / '.config/sc203'))
progress('PRE-STEP v22/blend local environment repair: authority=fix-1 and v22 V.2/5e; duplicate check=original COMPLETE owner, no collection receipt, failed helper has no transport directory or HTTP request; account=lquangnhtt/GPU=0. The remote boundary asserted before transport creation because KAGGLE_CONFIG_DIR was absent. Set only the authorized SC203 directory; resume missing original metadata without resubmission or scoring.')
dest = root / 'v22/blend-local-environment-repair' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
record = dict(utc=utc(), status='DIAGNOSED_LOCAL_CONFIG_BEFORE_REMOTE_CALL',
    original_receipt=dict(path=str(prior / 'receipt.json'), sha256=sha(prior / 'receipt.json')),
    transport_directory_absent=True, failed_guard='Explicit KAGGLE_CONFIG_DIR SC203 directory equality',
    remedy='Set KAGGLE_CONFIG_DIR to the authorized external SC203 profile directory only',
    remote_failures=0, scientific_failures=0, new_jobs=0, metric_calls=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
checkpoint('v22 diagnose local blend collector configuration',
    'Resume missing owned blend metadata with the explicit SC203 environment; retain all prior downloaded files and original seals.', [dest])
helper = Path('.qa/v21/scripts/collect_blend_owned_metadata_v22.py')
subprocess.run(['python3', '-m', 'py_compile', str(helper)], check=True)
os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home() / '.config/sc203')
runpy.run_path(str(helper), run_name='__main__')
