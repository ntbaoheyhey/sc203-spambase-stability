"""Repair metadata collector imports before any remote operation."""
import os
from pathlib import Path
import runpy
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import progress

# Both environments use Python 3.11. This supplies the installed Kaggle SDK
# to the metadata-only collector; no scoring runtime or scientific code changes.
assert sys.version_info[:2] == (3, 11)
sys.path.append(str(Path('.qa/v15-remote/lib/python3.11/site-packages').resolve()))
os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home() / '.config/sc203')
progress('PRE-STEP v23/Pareto local import repair: authority=fix-1/W.6; duplicate check=prior numpy import failed before transport creation and before any Kaggle request, original COMPLETE source 05 has no collection receipt; account=lquangnhtt/GPU=0. Use existing Python 3.11 metadata environment and installed SDK, no dependency installation, scientific call or remote retry.')
sys.argv = ['.qa/v21/scripts/collect_serial_blend_resume_v23.py', 'outputs/v16_20261108T162135Z/v20b/blend-dev-source-05-v22']
runpy.run_path(sys.argv[0], run_name='__main__')
