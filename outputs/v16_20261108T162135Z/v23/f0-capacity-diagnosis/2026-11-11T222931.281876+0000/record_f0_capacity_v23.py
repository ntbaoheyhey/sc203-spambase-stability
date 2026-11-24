"""Classify an original Kaggle capacity rejection without retry or overwrite."""
import json
from pathlib import Path
import shutil
import sys
sys.path[:0] = ['scripts/v21']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
folder = base/'v20b/dft-f0-render-17-v23'
saved = read(folder/'submission.json')
assert saved['ref']=='' and saved['kernel_id']==saved['version']==0
assert saved['error']=='Maximum batch CPU session count of 5 reached.'
assert not (folder/'rejected-no-job.json').exists()
progress('PRE-STEP v23/F0 capacity diagnosis: authority=W.6/5b/5e; duplicate check=original SaveKernel rejection with empty ref and zero kernel/version; account=lquangnhtt/GPU=0. This is a pre-metric capacity rejection, not a running job. Preserve original dispatch and defer any recovery until an available slot or verified alternative account.')
dest=base/'v23/f0-capacity-diagnosis'/utc().replace(':','')
dest.mkdir(parents=True,exist_ok=False)
pin=dict(path=str(folder/'submission.json'),sha256=sha(folder/'submission.json'))
record=dict(utc=utc(),status='REJECTED_NO_JOB',ref=read(folder/'spec.json')['ref'],
            original_submission=pin,reason=saved['error'],attempts=1,remedy='Wait for a verified free CPU slot or a private-input-verified allowed account; prepare a distinct recovery only.',
            original_evidence_preserved=True,scientific_calls=0,remote_calls=0,gpu_hours=0)
(folder/'rejected-no-job.json').write_text(json.dumps(record,indent=2)+'\n')
assert not (folder/'latest-status.json').exists()
(folder/'latest-status.json').write_text(json.dumps(dict(utc=utc(),ref=record['ref'],status='REJECTED_NO_JOB',evidence=str(folder/'rejected-no-job.json')))+'\n')
(dest/'receipt.json').write_text(json.dumps(dict(documents=docs,**record),indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
blocked=Path('docs/v21/BLOCKED.md')
with blocked.open('a') as stream:
    stream.write('\n## '+utc()+' — DFT render partition 17 CPU capacity\n\n- Item: Kaggle rejected the original request at the five-session CPU limit; empty ref and zero kernel/version prove no job was created.\n- Evidence: `'+str(folder/'rejected-no-job.json')+'`.\n- Attempts: one original request; no recovery.\n- Next: wait for a verified free slot or use an already-authorized account after private-input verification; preserve original evidence and use a distinct recovery owner.\n- User decision: none; existing jobs are uninterrupted.\n')
progress('CORRECTION to local-observer-repair: the scorer input probe separately hit BlockingIOError, but the final poll failed because the original DFT partition 17 submission had an empty ref after a real capacity rejection. The absent-polls guard repair remains valid. No scientific result was lost. Evidence='+str(dest/'receipt.json'))
checkpoint('v23 classify original DFT capacity rejection',
           'Use at most five active CPU jobs per account across all owners. Finish unique render dispatches on free accounts and prepare FGD scoring on a verified account; F1/F2 remain gated.',[dest,folder/'rejected-no-job.json',folder/'latest-status.json',blocked])
print(json.dumps(dict(status=record['status'],receipt=str(dest/'receipt.json'))),flush=True)
