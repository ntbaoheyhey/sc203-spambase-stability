"""Save completed operations whose Git checkpoint met an occupied task index."""
import json
from pathlib import Path
import shutil
import sys
sys.path[:0] = ['scripts/v21']
from phase_r_step import checkpoint, progress, reenter, utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
paths = [base/'v23/f0-continuation-observations/2026-11-11T215412.076099+0000',
         base/'v23/local-dispatch-recovery/2026-11-11T215414.490796+0000',
         base/'v20b/fgd-f0-render-04-dist-v23', base/'v20b/dft-f0-render-08-dist-v23',
         base/'v21/operations/2026-11-11T215413.247393+0000',
         base/'v20b/dft-f0-score-01-v23/polls/2026-11-11T215412.341505+0000',
         base/'v20b/dft-f0-score-01-v23/polls/stream-2026-11-11T215413.955190+0000',
         base/'v20b/dft-f0-score-01-v23/latest-status.json',
         base/'v20b/fgd-f0-render-01-v23/polls/2026-11-11T215430.050807+0000',
         base/'v20b/fgd-f0-render-01-v23/polls/stream-2026-11-11T215432.818653+0000',
         base/'v20b/fgd-f0-render-01-v23/latest-status.json',
         base/'v20b/kaggle-runs.json', Path('registry/v20-runs.jsonl')]
for path in paths:
    assert path.exists(), path
dest = base/'v23/local-checkpoint-closeout'/utc().replace(':','')
dest.mkdir(parents=True, exist_ok=False)
record = dict(utc=utc(), documents=docs, completed_operation_paths=list(map(str,paths)),
              remedy='Commit completed receipts after own local whitespace/index repair; no remote step replay',
              remote_calls=0, metric_calls=0, new_jobs=0)
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
for name in ('finish_current_f0_checkpoints_v23.py','repair_audit_preparation_checkpoint_v23.py',
             'collect_f0_reports_v23.py','prepare_score_collector_v23.py'):
    shutil.copyfile(Path('.qa/v21/scripts')/name, dest/name)
progress('RESULT v23/completed-operation checkpoint reconciliation: '+str(dest/'receipt.json')+'; no resubmit, poll or metric repeated.')
checkpoint('v23 preserve completed F0 operations after local index repair',
           'Collect and audit original F0 scores on Kaggle; repair only unsubmitted local dispatches, preserving every remote identity.', [dest,*paths])
print(str(dest/'receipt.json'), flush=True)
