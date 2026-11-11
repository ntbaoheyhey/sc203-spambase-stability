"""Save guarded full-cache assembly and include the original I/O owner in state."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
sys.path.insert(0,'scripts/v21')
from phase_r_step import checkpoint, progress, reenter, sha, utc

reenter()
progress('PRE-STEP v22/full train-cache assembly checkpoint: authority=v22 F0 and section 5e; duplicate check=all original remote owners preserved, this is a new local all-partition guard only; account=none/GPU=0. Save tested preparation and include f0-cache I/O in live state. Local code/test drafting preceded this checkpoint line; no remote, model or scientific metric call occurred during that drafting.')
root=Path('outputs/v16_20261108T162135Z')
dest=root/'v22/full-train-cache-preparation-v1'
dest.mkdir(parents=True,exist_ok=False)
package=dest/'package'
package.mkdir()
for name in ('fgd_train_cache_v22.py','test_fgd_train_cache_v22.py'):
    shutil.copyfile(Path('.qa/v21/scripts')/name,package/name)
    subprocess.run(['python3','-m','py_compile',str(package/name)],check=True)
env=dict(os.environ,PYTHONPATH=os.pathsep.join([str(Path('src').absolute()),str(package.absolute())]))
tested=subprocess.run([str(Path('.qa/v14-device/bin/python').absolute()),'-m','unittest','test_fgd_train_cache_v22'],cwd=package,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
(dest/'tests.log').write_text(tested.stdout.replace(str(Path.home()),'<HOME>'))
assert tested.returncode==0 and 'Ran 8 tests' in tested.stdout
tracker=Path('scripts/v21/state_checkpoint.py')
old=tracker.read_text()
assert "'f0-profile-')):" in old
new=old.replace("'f0-profile-')):","'f0-profile-', 'f0-cache-')):")
draft=Path('.qa/v21/scripts/state_checkpoint_cache_io_v22.py')
draft.write_text(new)
subprocess.run(['python3','-m','py_compile',str(draft)],check=True)
tracker.write_text(new)
shutil.copyfile(__file__,dest/Path(__file__).name)
record=dict(utc=utc(),status='PREPARED_FULL_TRAIN_CACHE_ASSEMBLY',tests=8,
    files={name:sha(package/name) for name in ('fgd_train_cache_v22.py','test_fgd_train_cache_v22.py')},
    full_support=dict(sources=570,samples=3990,partitions=21),
    invariant='Every original partition and source remains uniquely owned; frozen train metadata, causal gate and model pins must match before mounted reads. The certified original resolver retains all byte checks.',
    real_cache_verified=False,real_data_read=False,remote_runtime_certified=False,
    new_jobs=0,model_calls=0,metric_calls=0,gpu_hours=0,
    tracker_change='Include f0-cache owners in the existing live-state inventory; no new watcher or process.')
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
with Path('docs/v22/DFT_DESIGN.md').open('a') as stream:
    stream.write('\n## '+utc()+' — complete train-cache assembly prepared\n\nThe assembly guard requires all 21 original partitions, 570 train sources and 3,990 variants, with unique source/latent ownership and unchanged manifest/model/causal pins. It calls the already-tested mounted-byte resolver without encoding or scoring again. Eight synthetic integrity tests passed. Evidence: `'+str(dest/'receipt.json')+'`. Full real-cache audit and pinned remote certification remain required; no F0 quality result is implied.\n')
progress('RESULT v22/full train-cache assembly prepared: 8 tests PASS; original cache I/O owner added to state tracking; evidence='+str(dest/'receipt.json'))
checkpoint('v22 prepare guarded full train cache assembly',
    'Preserve original blend collector; finish unique EC owners, collect native audio and cache-I/O originals when their account lock is free, then audit full support and bind matched F0.',
    [dest,tracker,'docs/v22/DFT_DESIGN.md'])
print(json.dumps(record),flush=True)
