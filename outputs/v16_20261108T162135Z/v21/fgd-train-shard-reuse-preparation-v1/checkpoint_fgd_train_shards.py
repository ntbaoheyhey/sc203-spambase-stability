"""Record synthetic reuse guards and validate the existing metadata-only layout."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
sys.path.insert(0,'scripts/v21')
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

docs=reenter()
base=Path('outputs/v16_20261108T162135Z/v21')
dest=base/'fgd-train-shard-reuse-preparation-v1'
source=Path('src/sonic_panel/fgd_train_shards.py')
tests=Path('tests/v21/test_fgd_train_shards.py')
assert not dest.exists() and not source.exists() and not tests.exists()
dest.mkdir()
shutil.copyfile('.qa/v21/scripts/fgd_train_shards.py',source)
tests.write_text(Path('.qa/v21/scripts/test_fgd_train_shards.py').read_text().replace(
    'from fgd_train_shards import','from sonic_panel.fgd_train_shards import').replace(
    "patch('fgd_train_shards.","patch('sonic_panel.fgd_train_shards."))
subprocess.run(['python3','-m','py_compile',str(source),str(tests)],check=True)
with (dest/'tests.log').open('x') as stream:
    run=subprocess.run(['.qa/v14-device/bin/python','-m','unittest','discover','-s','tests/v21',
        '-p','test_fgd_train_shards.py','-v'],env=dict(os.environ,PYTHONPATH='src'),
        stdout=stream,stderr=subprocess.STDOUT)
assert run.returncode==0,'Inspect retained synthetic test log; no scientific call was made'
sys.path.insert(0,'src')
from sonic_panel.fgd_train_shards import validate_partition
layout=base/'fgd-train-cache-layout-v1/plan.json'
assert subprocess.check_output(['git','show','HEAD:'+str(layout)])==layout.read_bytes()
plan=read(layout)
for item in plan['inputs'].values():
    assert sha(item['path'])==item['sha256']
manifest=read(plan['inputs']['manifest']['path'])
lfs=read(plan['inputs']['lfs']['path'])
validated=[]
for partition in plan['partitions']:
    part,rows=validate_partition(plan,manifest,lfs,partition['index'])
    validated.append(dict(partition=part['index'],sources=len(part['source_ids']),
        samples=len(rows),reuse_shards=len(part['reuse_shards']),new_bytes=part['expected_new_download_bytes']))
for path in [source,tests,Path(__file__)]: shutil.copyfile(path,dest/path.name)
receipt=dict(utc=utc(),documents=docs,status='PREPARED_ORIGINAL_TRAIN_SHARD_REUSE_GUARDS',
    tests=11,source_sha256=sha(source),tests_sha256=sha(tests),test_log_sha256=sha(dest/'tests.log'),
    layout=dict(path=str(layout),sha256=sha(layout)),validated_partitions=validated,
    audio_downloads=0,model_calls=0,metric_calls=0,gpu_hours=0,scientific_gate_opened=False,
    remaining='Actual gate and private mount bindings; full extraction/clean-latent cache worker; measured CPU/device/session feasibility; pinned runtime reuse test')
(dest/'receipt.json').write_text(json.dumps(receipt,indent=2,allow_nan=False)+'\n')
with Path('docs/v21/FGD_DESIGN.md').open('a') as stream:
    stream.write('\n## '+receipt['utc']+' — prospective original train-shard reuse guards\n\n'
        'The new resolver validates all '+str(len(validated))+' partitions of the existing frozen train-cache layout '
        'without reading real audio. It requires complete seven-variant sources, distinct source/shard owners and '
        'the committed split/size/hash bindings. For reuse, original result identity and mounted shard SHA256/size '
        'must both match; a missing or changed original can never silently become a new download. '
        'Eleven synthetic tests pass, covering source loss, ownership reassignment, mixed splits, absent mounts, '
        'changed bytes/results, wrong owners, traversal/symlinks and refusal before mount access when Phase R is closed. '
        'Successful synthetic reuse changes neither file bytes nor modification times. No real audio/model/metric/GPU '
        'was used. This is a resolver only; extraction, clean-latent generation, actual mount binding and runtime/session '
        'validation remain required before launch. Evidence: `'+str(dest/'receipt.json')+'`.\n')
progress('RESULT 5e/F0 original train-shard reuse: 11 synthetic integrity tests PASS; all '+str(len(validated))+
    ' frozen layout partitions validated using metadata only. No real audio/model/metric/GPU. Evidence='+str(dest/'receipt.json'))
checkpoint('v21 prepare original train-shard reuse guards',
    'Collect terminal original Phase R metadata transfers and finish all-eight-owner audit; keep FGD gated while preparing the remaining cache executor.',
    [dest,source,tests,'docs/v21/FGD_DESIGN.md'])
print(json.dumps(dict(status=receipt['status'],tests=11,partitions=len(validated))))
