"""Preserve the unfinished Kaggle gate transport without executing statistics."""
import json
from pathlib import Path
import shutil
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, reenter, sha, utc

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/f0-full-gate-transport-v1'
assert not dest.exists()
progress('PRE-STEP v23/full F0 gate transport closeout: authority=section 2/W.6/5b; duplicate check=original unfinished 22:05 preparation, no gate submission or result; account=none/GPU=0. Preserve existing orchestration and unchanged gate modules. No Mac statistics, tests, model or audio work.')
dest.mkdir(parents=True)
files = {}
for name in ('f0_final_gate_worker_v23.py', 'prepare_final_gate_v23.py'):
    target = dest / name
    shutil.copyfile(Path('.qa/v21/scripts') / name, target)
    files[str(target)] = sha(target)
certificate = base / 'v20b/f0-score-audit-check-v23/collected-summary/f0-score-audit-contracts/result.json'
record = dict(utc=utc(), status='PREPARED_KAGGLE_ONLY_FULL_SUPPORT_GATE_TRANSPORT',
              documents=documents, sources=files,
              audit_certificate=dict(path=str(certificate), sha256=sha(certificate)),
              prerequisite='All 19 original score partitions, 64 complete sources and 448 variants per arm',
              gate_code_changes=0, thresholds_changed=False, local_tests_run=False,
              local_statistical_calls=0, remote_gate_submitted=False,
              metric_calls=0, training_steps=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/full F0 gate transport preserved: original 7/7 audit certificate and unchanged numerical gates; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 preserve full-support F0 gate transport',
           'Continue unique rendered/scored partitions; collect original terminal reports. Bind each arm gate only after all 19 score collections, then audit original seals and run unchanged bootstrap on Kaggle. No partial-support verdict.',
           [dest])
print(json.dumps(dict(status=record['status'], receipt=str(dest / 'receipt.json'))), flush=True)
