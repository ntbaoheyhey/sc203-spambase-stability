"""One diagnosed restart after the namespace failure; never repeat results."""
import hashlib
import json
from pathlib import Path
from pack_job import BASE, pack
from prepare_phase_b_jobs import metric_bundle

old = BASE / 'calibration50'
assert json.loads((old/'collection.json').read_text())['status'] == 'ERROR'
assert "name 'structural_similarity' is not defined" in (old/'collected/kernel.redacted.log').read_text()
intents = list((old/'collected/metrics').glob('*/intent.json'))
results = list((old/'collected/metrics').glob('*/result.json'))
assert len(intents) == 1 and not results
files, _ = metric_bundle()
files['calibration_worker.py'] = 'scripts/v20/calibration_worker.py'
spec = json.loads((old/'inputs.json').read_text())
spec['operational_recovery'] = dict(
    prior_ref=json.loads((old/'submission.json').read_text())['ref'],
    prior_intent=json.loads(intents[0].read_text()),
    prior_intent_sha256=hashlib.sha256(intents[0].read_bytes()).hexdigest(),
    persisted_results=0, cause='missing structural_similarity AST alias',
    restart_number_for_failure=1, prior_evidence_preserved=True)
print(pack('calibration50-aliasfix', 'aajayagh', files,
    'from kaggle_runtime import configure\nconfigure()\nfrom calibration_worker import main\nmain(bundle["spec"])',
    spec, timeout=21600,
    kernels=['aajayagh/sonicmaster-1400-infer-'+str(i) for i in range(1,5)]))
