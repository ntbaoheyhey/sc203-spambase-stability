"""Track the private transfer without changing original metric ownership."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
sys.path.insert(0, 'scripts/v21')
from phase_r_step import reenter, progress, checkpoint, sha, utc

reenter()
progress('PRE-STEP R/metadata transfer status tracking: authority=AUTHORIZATION.md fix-1/5b/fix-3; duplicate check=unique transfer submission and existing state writer; account=none/GPU=0. Inventory-only change, no original job mutation.')
target=Path('scripts/v21/state_checkpoint.py')
before=sha(target)
source=target.read_text()
old="'metric-cache-export')):"
new="'metric-cache-export', 'codec-metadata-export')):"
assert source.count(old)==1 and new not in source
scratch=Path('.qa/v21/scripts/state_checkpoint_transfer_tracking.py')
scratch.write_text(source.replace(old,new))
subprocess.run(['python3','-m','py_compile',str(scratch)],check=True)
shutil.copyfile(scratch,target)
dest=Path('outputs/v16_20261108T162135Z/v21/metadata-transfer-tracking-v1')
dest.mkdir(exist_ok=False)
shutil.copyfile(__file__,dest/Path(__file__).name)
shutil.copyfile(scratch,dest/scratch.name)
(dest/'receipt.json').write_text(json.dumps(dict(utc=utc(),status='METADATA_TRANSFER_INCLUDED_IN_STATE',before_sha256=before,after_sha256=sha(target),metric_calls=0,gpu_hours=0),indent=2)+'\n')
progress('RESULT R/transfer tracking: unique transfer included in live STATE; source owners and all seals unchanged. Evidence='+str(dest/'receipt.json'))
checkpoint('v21 track original metadata transfer job','Collect the unique transfer after terminal success; verify archive and member hashes before importing original receipts.',[target,dest])
