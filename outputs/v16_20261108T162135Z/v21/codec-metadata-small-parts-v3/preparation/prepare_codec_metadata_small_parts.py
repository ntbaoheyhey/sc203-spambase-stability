"""Prepare unmatched single-owner transfers after reconciling the cancelled batch."""
import json
from pathlib import Path
import py_compile
import shutil
import subprocess
import sys
sys.path[:0]=['scripts/v21','scripts/v20']
from phase_r_step import reenter,progress,checkpoint,read,sha,utc
from pack_job import BASE,pack

docs=reenter()
root=BASE.parent/'v21/codec-metadata-archive-v2'
closure=root/'completed-cancel-archive-import/receipt.json'
diagnosis=root/'cancel-diagnosis/receipt.json'
export=BASE/'codec-metadata-export-v2'
dest=BASE.parent/'v21/codec-metadata-small-parts-v3/preparation'
assert not dest.exists()
for path in [closure,diagnosis,export/'inputs.json',export/'spec.json']:
    assert subprocess.check_output(['git','show','HEAD:'+str(path)])==path.read_bytes()
assert read(closure)['status']=='COMPLETE_ORIGINAL_PART1_METADATA_IMPORTED'
assert read(diagnosis)['remote_status']==read(export/'latest-status.json')['status']=='CANCEL_ACKNOWLEDGED'
owner=read(closure)['owner_receipt'];assert sha(owner['path'])==owner['sha256']
assert not read(diagnosis)['log_sha256']==''
source_jobs=read(export/'inputs.json')['jobs']
jobs=[job for job in source_jobs if job['name'] in ['codec-score-run1400-4part-3','codec-score-run1400-4part-4']]
assert len(jobs)==2
commands=subprocess.check_output(['ps','-axo','command'],text=True).splitlines()
for job in jobs:
    folder=BASE/job['name']
    assert not (folder/'metadata-collection.json').exists()
    assert read(folder/'latest-status.json')['status']=='COMPLETE'
    assert not any('collect-json' in line and str(folder) in line and ' -lc ' not in line for line in commands)
    assert sha(job['source_receipt']['path'])==job['source_receipt']['sha256']
worker=Path('.qa/v21/scripts/codec_metadata_export_worker_v2.py')
assert sha(worker)==read(export/'inputs.json')['source_hashes'][worker.name]
progress('PRE-STEP R/prepare smaller original codec metadata transports: authority=AUTHORIZATION.md fix-3; duplicate check=cancelled original batch and recovered sole completed part-1 archive, no active collectors or original receipts for parts 3/4; account=aajayagh, CPU/GPU=0. Same audited byte-preserving worker, one original owner per job, 7200-second CPU bound. First owner completed within the prior 1800-second batch window; two-hour per-owner allowance is a conservative transport envelope, not a scientific runtime change.')
dest.mkdir(parents=True)
paths=[];prepared=[]
for job in jobs:
    part=job['name'].rsplit('-',1)[1]
    name='codec-metadata-part'+part+'-v3'
    payload=dict(purpose='EXACT_ORIGINAL_METADATA_EXPORT',gpu=False,jobs=[job],source_hashes={worker.name:sha(worker)},
        prior_diagnosis=dict(path=str(diagnosis),sha256=sha(diagnosis)),
        completed_archive_reconciliation=dict(path=str(closure),sha256=sha(closure)),
        metric_calls=0,inference_calls=0,audio_files_copied=0,selection=False)
    folder=pack(name,'aajayagh',{worker.name:str(worker)},
        'from codec_metadata_export_worker_v2 import main\nmain(bundle["spec"])',payload,timeout=7200,kernels=[job['ref']])
    local=Path('.qa/v21/scripts')/(name+'_bundle.py')
    shutil.copyfile(folder/'run.py',local);py_compile.compile(str(local),doraise=True)
    prepared.append(dict(name=name,folder=str(folder),account='aajayagh',source_owner=job['name'],
                         original_files=len(job['files']),timeout_seconds=7200,spec_sha256=sha(folder/'spec.json')))
    paths.append(folder)
for path in [worker,Path(__file__),Path('.qa/v21/scripts/collect_codec_metadata_partition.py')]:
    shutil.copyfile(path,dest/path.name)
record=dict(utc=utc(),documents=docs,status='PREPARED_UNMATCHED_ORIGINAL_METADATA_PARTITIONS',jobs=prepared,
    worker_sha256=sha(worker),prior_diagnosis=dict(path=str(diagnosis),sha256=sha(diagnosis)),
    first_archive_reused=True,source_jobs_unchanged=True,metric_calls=0,gpu_hours=0,audio_files=0)
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
progress('RESULT R/smaller metadata preparation: two original unmatched owners, unchanged export worker and preserved partial batch; evidence='+str(dest/'receipt.json'))
checkpoint('v21 prepare smaller bounded original codec metadata transfers',
    'Submit each unique prepared CPU transfer once; collect all terminal original ablation transfers and finish the complete-support audit before analysis.',[dest,*paths])
print(json.dumps(dict(status=record['status'],jobs=prepared)),flush=True)
