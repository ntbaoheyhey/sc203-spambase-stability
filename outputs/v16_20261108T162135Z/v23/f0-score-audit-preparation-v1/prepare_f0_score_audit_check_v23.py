"""Prepare a unique Kaggle-only JSON seal-audit certification; no local tests."""
import json
from pathlib import Path
import shutil
import sys
sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import reenter, checkpoint, progress, sha, utc
from pack_job import BASE, pack

docs = reenter()
dest = BASE.parent / 'v23/f0-score-audit-preparation-v1'
dest.mkdir(parents=True, exist_ok=False)
files = {}
for filename in ('f0_score_receipt_audit_v23.py', 'test_f0_score_receipt_audit_v23.py'):
    target = dest / filename
    shutil.copyfile(Path('.qa/v21/scripts') / filename, target)
    files[filename] = str(target)
files['audit_metric_cache.py'] = 'scripts/v20/audit_metric_cache.py'
entry = '''import hashlib,io,json,sys,unittest
from pathlib import Path
assert not Path('STOP').exists()
for name,digest in bundle['spec']['source_hashes'].items():
 assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest
out=Path('f0-score-audit-contracts');out.mkdir(exist_ok=False)
with (out/'tests.log').open('x') as log:
 result=unittest.TextTestRunner(stream=log,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('test_f0_score_receipt_audit_v23'))
report=dict(status='PASS_F0_SCORE_RECEIPT_AUDIT_CONTRACTS' if result.wasSuccessful() else 'FAIL',tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),source_hashes=bundle['spec']['source_hashes'],python=sys.version,metric_calls=0,model_calls=0,training_steps=0,gpu_hours=0)
(out/'result.json').write_text(json.dumps(report,indent=2)+'\\n')
print(json.dumps(report),flush=True)
assert result.wasSuccessful()
'''
spec = dict(source_hashes={name: sha(path) for name, path in files.items()},
            purpose='Audit-only contracts, no real data/model/statistics; all execution on Kaggle')
folder = pack('f0-score-audit-check-v23', 'sirvesta128', files, entry, spec, timeout=1800)
record = dict(utc=utc(), status='PREPARED_KAGGLE_ONLY_SCORE_AUDIT_CONTRACTS', documents=docs,
              folder=str(folder), source_hashes=spec['source_hashes'], local_tests_run=False,
              metric_calls=0, model_calls=0, training_steps=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/F0 seal-audit preparation: seven corruption/read-only tests prepared for Kaggle, no local execution; evidence='+str(dest/'receipt.json'))
checkpoint('v23 prepare Kaggle F0 seal audit contracts',
           'Submit the unique audit-only CPU certificate, then verify original score receipts on Kaggle. Keep original running owners and sealed metrics; F1/F2 remain gated.', [dest, folder])
print(json.dumps(record), flush=True)
