"""Record local-only observer lock repair; no scientific calls or tests."""
import json
from pathlib import Path
import shutil
import sys
sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

documents = reenter()
original = Path('outputs/v16_20261108T162135Z/v23/selected-collections/2026-11-12T000113.551629+0000/receipt.json')
failure = read(original)
assert failure['error_type'] == 'BlockingIOError' and failure['http_status'] is None
assert failure['files'] == [] and not (original.parent / 'transport/identity.json').exists()
dest = Path('outputs/v16_20261108T162135Z/v23/local-observer-lock-remedy-v1')
dest.mkdir(exist_ok=False)
progress('PRE-STEP v23/local collection lock remedy: authority=5c fix-1/W.6; duplicate check=original failed before remote identity and no collected files; account=none/GPU=0. Add bounded waiting on existing local mutexes only, preserve original collectors and transport. No scientific or remote retry.')
source = Path('.qa/v21/scripts/run_sc203_locked_v23.py')
shutil.copyfile(source, dest/source.name)
shutil.copyfile(__file__, dest/Path(__file__).name)
receipt = dict(utc=utc(), status='LOCAL_LOCK_WAIT_REMEDY_PREPARED', documents=documents,
               original=dict(path=str(original), sha256=sha(original)),
               remedy=dict(path=str(dest/source.name), sha256=sha(source)),
               local_wait_seconds=45, remote_retries=0, scientific_changes=0,
               metric_calls=0, gpu_hours=0, tests_run=0)
(dest/'receipt.json').write_text(json.dumps(receipt, indent=2)+'\n')
progress('RESULT v23/local collection mutex repair: evidence='+str(dest/'receipt.json')+'; existing owners and all sealed results retained.')
checkpoint('v23 preserve local observer failure and bound mutex waiting',
           'Resume only missing original F0 metadata through the bounded local-lock wrapper; collect and bind remaining unique scorers. No gate verdict before full support.', [dest])
