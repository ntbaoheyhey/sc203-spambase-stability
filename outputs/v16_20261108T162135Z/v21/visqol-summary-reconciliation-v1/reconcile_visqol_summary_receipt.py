"""Checkpoint an original summary receipt already hash-bound by prior verification."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
sys.path.insert(0,'scripts/v21')
from phase_r_step import reenter, progress, checkpoint, read, sha, utc

reenter()
root=Path('outputs/v16_20261108T162135Z')
proof=root/'v21/recipient-verification/2026-11-10T213148.168008+0000/visqol-setup-2-localefix.json'
assert subprocess.check_output(['git','show','HEAD:'+str(proof)]) == proof.read_bytes()
pin=read(proof)['collection']
receipt=Path(pin['path'])
assert receipt.name == 'summary-collection.json' and sha(receipt) == pin['sha256']
files=read(receipt)['files']
assert all(sha(row['path']) == row['sha256'] for row in files)
assert read(receipt)['status'] == 'COMPLETE'
progress('PRE-STEP 5e/local receipt-path repair: authority=AUTHORIZATION.md fix-1; duplicate check=original ViSQOL summary collection digest already bound by committed recipient proof, no new collector; account=none/GPU=0. The new helper incorrectly required metadata-collection.json; retain the original summary receipt and exact file hashes.')
dest=root/'v21/visqol-summary-reconciliation-v1'
dest.mkdir(exist_ok=False)
record=dict(utc=utc(),status='ORIGINAL_SUMMARY_RECEIPT_RECONCILED',
    prior_proof=dict(path=str(proof),sha256=sha(proof)),receipt=pin,files=files,
    local_failure='New baseline preparation assumed metadata-collection.json; original build has summary-collection.json. No bundle/remote/scientific action occurred before the failure.',
    recovery='Select an existing original receipt and commit its already-bound unchanged bytes; preserve previous script version.',
    new_downloads=0,new_jobs=0,metric_calls=0)
(dest/'result.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile('.qa/v21/scripts/prepare_baseline_score_parts.py',dest/'prepare_baseline_score_parts_receipt_fix.py')
shutil.copyfile(__file__,dest/'reconcile_visqol_summary_receipt.py')
progress('RESULT 5e/local receipt-path repair: original hashes PASS, no recollection or metric call; evidence='+str(dest/'result.json'))
checkpoint('v21 reconcile original ViSQOL summary receipt',
    'Bind ready disjoint baseline parts using the original summary receipt; continue Phase R monitoring and alternate cache upload.',
    [dest,receipt,*[row['path'] for row in files]])
print(json.dumps(dict(status=record['status'],files=len(files))),flush=True)
