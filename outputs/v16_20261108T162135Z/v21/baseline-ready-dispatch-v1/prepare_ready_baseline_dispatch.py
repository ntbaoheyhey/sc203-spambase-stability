"""Verify ready accounts independently; keep the pending account gate closed."""
import json
from pathlib import Path
import py_compile
import shutil
import subprocess
import sys

sys.path.insert(0,'scripts/v21')
from phase_r_step import reenter, progress, checkpoint, read, sha, utc

docs=reenter()
base=Path('outputs/v16_20261108T162135Z/v20b')
root=base.parent/'v21'
cache=root/'combined-cache-lq-v1'
dest=root/'baseline-ready-dispatch-v1'
assert not dest.exists() and not (cache/'runtime-ready-v1.json').exists()
progress('PRE-STEP 5e/independent baseline runtime verification: authority=AUTHORIZATION.md fix-3; duplicate check=original four COMPLETE bootstrap receipts, immutable nine-part source ownership and original active collectors; account=none/GPU=0. Do not let one pending account block already-verified independent owners; no scientific pin, job identity or source assignment changes.')
def committed(path):
    assert subprocess.check_output(['git','show','HEAD:'+str(path)])==Path(path).read_bytes(),path
plan=root/'cache-lq-bootstrap-v1/distribution.json'
committed(plan)
accounts={}
mounts=[]
pending=[]
for job in read(plan)['jobs']:
    folder=Path(job['folder'])
    receipt=folder/'metadata-collection.json'
    if not receipt.exists():
        pending.append(job['account'])
        continue
    committed(receipt)
    assert read(receipt)['status']=='COMPLETE'
    for pin in read(receipt)['files']:
        assert sha(pin['path'])==pin['sha256']
    runtime=folder/'collected/offline-bootstrap/result.json'
    mount=folder/'collected/metric-cache-mount-verification.json'
    committed(runtime)
    committed(mount)
    assert read(runtime)['status']=='PASS_OFFLINE_PINNED_BOOTSTRAP'
    assert read(runtime)['target_account']==job['account']
    assert read(mount)['status']=='VERIFIED_PRIVATE_METRIC_CACHE'
    assert {row['sha256'] for row in read(mount)['files']}=={row['sha256'] for row in read(root/'metric-cache-v1/manifest.json')['files']}
    accounts[job['account']]=dict(path=str(runtime),sha256=sha(runtime))
    mounts.append(dict(path=str(mount),sha256=sha(mount)))
assert len(accounts)==4 and pending==['aajayagh']
record=dict(utc=utc(),status='READY_PRIVATE_CACHE_RUNTIMES_VERIFIED',accounts=accounts,
    pending_accounts=pending,mount_receipts=mounts,reentry_documents=docs,metric_calls=0,gpu_hours=0)
(cache/'runtime-ready-v1.json').write_text(json.dumps(record,indent=2)+'\n')
dest.mkdir()
scripts=Path('.qa/v21/scripts')
variants={
    'prepare_baseline_score_parts.py':'prepare_baseline_score_parts_ready.py',
    'submit_baseline_score_part.py':'submit_baseline_score_part_ready.py',
    'run_ready_baseline_parts.py':'run_ready_baseline_parts_v2.py'}
for original,new in variants.items():
    source=(scripts/original).read_text()
    if original!='run_ready_baseline_parts.py':
        assert source.count("cache/'runtime-verified.json'")==1
        source=source.replace("cache/'runtime-verified.json'","cache/'runtime-ready-v1.json'")
    else:
        assert source.count('.qa/v21/scripts/submit_baseline_score_part.py')==1
        source=source.replace('.qa/v21/scripts/submit_baseline_score_part.py','.qa/v21/scripts/submit_baseline_score_part_ready.py')
    assert not (scripts/new).exists()
    (scripts/new).write_text(source)
    py_compile.compile(str(scripts/new),doraise=True)
    shutil.copyfile(scripts/new,dest/new)
shutil.copyfile(__file__,dest/Path(__file__).name)
(dest/'receipt.json').write_text(json.dumps(dict(record,
    operational_variants={name:sha(dest/name) for name in variants.values()},
    original_ownership_sha256=sha(root/'baseline-score-parts-v1/ownership.json'),
    interpretation='Each ready account has the identical required mounted-byte and pinned runtime proof. Pending account is excluded; original scientific payloads, ownership and all launch guards remain intact.'),indent=2)+'\n')
progress('RESULT 5e/independent baseline runtimes: four account proofs PASS, pending aajayagh excluded. Evidence='+str(dest/'receipt.json'))
checkpoint('v21 verify independent ready baseline runtimes',
    'Bind the five unsubmitted baseline source owners on mnhcutephoomaique, tietietie, lquangnhtt and vientaifjs; verify private inputs and submit each once. Preserve active aajayagh collection.',
    [dest,cache/'runtime-ready-v1.json'])
print(json.dumps(dict(status=record['status'],accounts=list(accounts),pending=pending)))
