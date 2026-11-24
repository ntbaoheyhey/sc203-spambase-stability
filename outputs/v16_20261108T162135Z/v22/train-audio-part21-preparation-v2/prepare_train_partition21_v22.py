"""Bind the existing smallest whole train partition to one CPU audio owner."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0]=['scripts/v21','scripts/v20','src']
from phase_r_step import reenter,progress,checkpoint,read,sha,utc
from pack_job import pack,BASE
from sonic_panel.fgd_contracts import require_codec_branch
from sonic_panel.fgd_train_shards import gated_partition

reenter()
base=BASE.parent
dest=base/'v22/train-audio-part21-preparation-v2'
name='train-audio-p21-v22'
assert not dest.exists() and not (BASE/name).exists()
account='lquangnhtt'
def pin(path):
    path=Path(path)
    assert subprocess.check_output(['git','show','HEAD:'+str(path)])==path.read_bytes()
    return dict(path=str(path),sha256=sha(path))
cache=dict(partition=21,
    phase_r_audit=pin(base/'v22/phase-r-combined-v1/audit.json'),
    phase_r_analysis=pin(base/'v22/phase-r-combined-v1/analysis.json'),
    layout=pin(base/'v21/fgd-train-cache-layout-v1/plan.json'),
    manifest=pin(base/'v21/fgd-data-v2/fgd-train.json'),
    metadata_audit=pin(base/'v21/fgd-data-v2/audit.json'),
    expected_lfs=pin(base/'v21/fgd-lfs-v2/expected.json'))
cache['dataset_revision']=read(cache['manifest']['path'])['dataset_revision']
part=gated_partition(cache,{})['partition']
assert part==min(read(cache['layout']['path'])['partitions'],key=lambda p:p['total_stored_bytes'])
assert not part['reuse_shards'] and len(part['source_ids'])==8 and len(part['sample_ids'])==56
assert part['total_stored_bytes']==1426794989
runtime=BASE/'bootstrap-cache-v2-lq/collected/offline-bootstrap/result.json'
assert read(runtime)['status']=='PASS_OFFLINE_PINNED_BOOTSTRAP'
original_contract=BASE/'bootstrap-fgd-train-cache/collected/fgd-train-cache-bootstrap/result.json'
assert read(original_contract)['status']=='PASS_SYNTHETIC_TRAIN_CACHE_CONTRACTS'
for module in ('fgd_contracts','fgd_train_shards','fgd_train_audio'):
    assert sha('src/sonic_panel/'+module+'.py')==read(original_contract)['source_hashes']['sonic_panel/'+module+'.py']
gate=read(base/'v22/binary-evidence-transport-v1/manifest.json')
files={
    'kaggle_runtime.py':'scripts/v20/kaggle_runtime.py',
    'offline_bootstrap_worker.py':'.qa/v21/scripts/offline_bootstrap_worker.py',
    'wheels-expected.json':str(base/'v21/offline-wheels-v1/expected.json'),
    'stage_original_metadata_v22.py':'.qa/v21/scripts/stage_original_metadata_v22.py',
    'train_partition_audio_v22.py':'.qa/v21/scripts/train_partition_audio_v22.py',
    'test_train_partition_audio_v22.py':'.qa/v21/scripts/test_train_partition_audio_v22.py',
    'sonic_panel/__init__.py':'src/sonic_panel/__init__.py'}
files.update({'sonic_panel/'+m+'.py':'src/sonic_panel/'+m+'.py' for m in ('fgd_contracts','fgd_train_shards','fgd_train_audio')})
files.update({'tests/v21/'+m+'.py':'tests/v21/'+m+'.py' for m in ('test_fgd_train_shards','test_fgd_train_audio')})
progress('PRE-STEP v22/F0 train partition 21 binding: authority=v22 sections 0/1/2, amendment-2; duplicate check=frozen 21-part layout, smallest complete partition, no original reuse shards and absent unique owner/intent; account=lquangnhtt CPU/GPU=0. Codec branch verified against original seals, original pinned account bootstrap PASS. Expected transfer 1426794989 bytes inside Kaggle only, eight sources/all 56 variants; no Mac audio/model/metric/training. Preserve full 570-source training support; this pilot is only data/runtime preparation.')
dest.mkdir(parents=True)
prior=base/'v22/train-audio-part21-preparation-v1'
(dest/'previous-local-failure.redacted.log').write_text((prior/'tests.log').read_text().replace(str(Path.home()),'<HOME>'))
progress('LOCAL TOOLING REPAIR v22/train cache packaging: resolving the venv Python symlink selected its base interpreter without numpy. Use the absolute venv entry without dereferencing it. Preserve the original failed test log and package; scientific code/data unchanged and no job was submitted.')
package=dest/'package'
for logical,source in files.items():
    target=package/logical
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(source,target)
subprocess.run(['python3','-m','py_compile',*[str(package/p) for p in files if p.endswith('.py')]],check=True)
with (dest/'tests.log').open('x') as stream:
    tested=subprocess.run([str(Path('.qa/v14-device/bin/python').absolute()),'-m','unittest',
        'test_fgd_train_shards','test_fgd_train_audio','test_train_partition_audio_v22','-v'],
        cwd=package,env=dict(os.environ,PYTHONPATH='.:tests/v21'),stdout=stream,stderr=subprocess.STDOUT)
assert tested.returncode==0
log=(dest/'tests.log').read_text()
assert 'Ran 24 tests' in log and log.rstrip().endswith('OK')
(dest/'tests.redacted.log').write_text(log.replace(str(Path.home()),'<HOME>'))
archive={p['name']:p for p in gate['files']}
spec=dict(account=account,cache=cache,gate_archive=archive['f0-gate-evidence.bin'],gate_members=archive['f0-members.json'],
    source_hashes={n:sha(p) for n,p in files.items()},
    test_modules=['test_fgd_train_shards','test_fgd_train_audio','test_train_partition_audio_v22'],expected_tests=24,
    expected_download_bytes=part['total_stored_bytes'],max_download_bytes=2_000_000_000,max_worker_seconds=5400,
    offline_bootstrap=read(BASE/'bootstrap-cache-v2-lq/inputs.json')['offline_bootstrap'],
    training=False,metric_calls=0,model_calls=0,gpu_hours=0)
datasets=[gate['dataset'],*read(BASE/'bootstrap-cache-v2-lq/spec.json')['datasets']]
entry='from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\nsys.path.insert(0,"tests/v21")\nfrom train_partition_audio_v22 import main\nmain(bundle["spec"])'
folder=pack(name,account,files,entry,spec,timeout=7200,datasets=datasets)
assert len(read(folder/'spec.json')['title'])<=50
record=dict(utc=utc(),status='PREPARED_FIRST_TRAIN_AUDIO_OWNER_NOT_SUBMITTED',folder=str(folder),account=account,
    partition=part,cache=cache,tests=24,source_hashes=spec['source_hashes'],
    original_runtime=pin(runtime),original_contract=pin(original_contract),
    launch_prerequisite='Original binary verifier PASS and verified private inventory; exact mounted archive/wheel bytes checked before transfer',
    feasibility_evidence=pin(BASE/'fgd-audio-dev-part-1/collected/fgd-audio/result.json'),
    session_seconds=7200,worker_seconds=5400,metric_calls=0,model_calls=0,new_jobs=0,gpu_hours=0)
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
with Path('docs/v22/RECONCILE_v22.md').open('a') as stream:
    stream.write('\n## '+utc()+' — current F0 continuation\n\n| Item | State | Evidence / next |\n|---|---|---|\n'
        '| Phase R final / baseline / research / validity | DONE | Existing committed sealed reports retained |\n'
        '| Shared F0 sigma | DONE | `outputs/v16_20261108T162135Z/v22/f0-sigma-original40-v1/sigma.json` |\n'
        '| Binary evidence verification | IN PROGRESS | Unique short-name verifier submitted after complete owner absence audit |\n'
        '| First fixed train cache partition | IN PROGRESS | `'+str(dest/'receipt.json')+'`; 24 tests PASS; CPU audio owner prepared |\n'
        '| Real F0 training, F0/F1 gates and F2 freeze | NOT STARTED | Full cache, measured GPU feasibility and immutable paired training plan still required |\n')
progress('RESULT v22/F0 first audio owner prepared: 24 synthetic tests PASS, committed pure-train provenance and existing shard ownership preserved; no transfer/model/metric/GPU. Evidence='+str(dest/'receipt.json'))
checkpoint('v22 prepare first complete F0 train audio owner',
    'Collect binary verifier summaries; after PASS submit the unique partition-21 CPU audio owner, then prepare clean-EC and matched GPU profiling.',
    [dest/'package',dest/'receipt.json',dest/'tests.redacted.log',dest/'previous-local-failure.redacted.log',dest/Path(__file__).name,folder,'docs/v22/RECONCILE_v22.md'])
print(json.dumps(dict(status=record['status'],folder=str(folder),tests=24,sources=8,bytes=part['total_stored_bytes'])),flush=True)
