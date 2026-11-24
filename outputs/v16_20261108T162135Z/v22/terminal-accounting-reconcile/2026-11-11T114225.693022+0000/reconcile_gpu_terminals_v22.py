"""Append missing terminal accounting from original logs, without remote calls."""
import contextlib
import io
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
import reconcile_gpu

reenter()
base = Path('outputs/v16_20261108T162135Z/v20b')
ledger = Path('registry/v20-gpu-ledger.jsonl')
entries = [json.loads(line) for line in ledger.read_text().splitlines() if line.strip()]
pending = [row for row in entries if row['kind'] == 'reservation'
    and not (base/row['entry_id'].removesuffix('-reservation')/'gpu-accounting.json').exists()]
progress('PRE-STEP v22/reconcile original terminal GPU sessions: authority=v22 V.4 and section 5b; duplicate check=existing reservation IDs and absence of terminal receipts, all original jobs retained; account=original ledger owners, new GPU=0. Diagnose prior local snapshot failure: rejected reservation and terminal sessions not yet accounted are distinct. Read original logs only; append each missing terminal once through the existing accounting helper.')
dest = base.parent/'v22/terminal-accounting-reconcile'/utc().replace(':','')
dest.mkdir(parents=True, exist_ok=False)
before = sha(ledger)
records, rejected, issues, paths = [], [], [], []
for entry in pending:
    folder = base/entry['entry_id'].removesuffix('-reservation')
    status = read(folder/'latest-status.json')
    if status['status'] == 'REJECTED_NO_JOB':
        pin = folder/'rejected-no-job.json'
        assert read(pin)['new_jobs'] == 0
        assert subprocess.check_output(['git','show','HEAD:'+str(pin)]) == pin.read_bytes()
        rejected.append(dict(entry_id=entry['entry_id'],evidence=dict(path=str(pin),sha256=sha(pin)),
            retained_t4_hours=entry['t4_hours'],reservation_released=False))
        continue
    try:
        assert status['status'] in ('COMPLETE','ERROR','CANCELLED')
        budget = folder/'budget-gate.json'
        log = folder/'collected/kernel.redacted.log'
        for path in (budget,log,folder/'spec.json',folder/'submission.json'):
            assert subprocess.check_output(['git','show','HEAD:'+str(path)]) == path.read_bytes()
        spec, submission = read(folder/'spec.json'), read(folder/'submission.json')
        assert spec['gpu'] and spec['account'] == entry['account']
        assert status['ref'] == spec['ref'] == submission['ref'].removeprefix('/code/')
        assert submission['kernel_id'] and submission['version']
        assert sha(budget) == entry['evidence']['sha256']
        stamps = [float(value) for value in re.findall(r'"time"\s*:\s*([0-9.]+)',log.read_text())]
        assert stamps
        bound = read(budget)
        assert 2*(max(stamps)+bound['finalization_margin_s'])/3600 <= bound['reservation_t4_hours']
        with contextlib.redirect_stdout(io.StringIO()):
            reconcile_gpu.main(folder.name)
        result = folder/'gpu-accounting.json'
        records.append(dict(owner=folder.name,account=spec['account'],result=dict(path=str(result),sha256=sha(result))))
        paths.append(result)
    except Exception as exc:
        issues.append(dict(owner=folder.name,error_type=type(exc).__name__,message=str(exc).replace(str(Path.home()),'<HOME>')))
record = dict(utc=utc(),status='ORIGINAL_TERMINALS_RECONCILED' if not issues else 'PARTIAL_ACCOUNTING_DIAGNOSE',
    ledger_before_sha256=before,ledger_after_sha256=sha(ledger),completed=records,
    rejected_no_session=rejected,issues=issues,remote_calls=0,new_gpu_sessions=0,metric_calls=0)
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
if issues:
    with Path('docs/v21/BLOCKED.md').open('a') as stream:
        stream.write('\n## '+utc()+' — terminal accounting pending diagnosis\n\n- Item: '+', '.join(row['owner'] for row in issues)+'.\n- Evidence: `'+str(dest/'receipt.json')+'`.\n- Attempts: original stored-log reconciliation; no job or remote retry.\n- Next alternative: diagnose missing log/identity or bound, retain every reservation; continue Phase R reporting.\n- User decision: none for read-only diagnosis; no quota credit or integrity waiver.\n')
    paths.append(Path('docs/v21/BLOCKED.md'))
progress('RESULT v22/terminal accounting: '+str(len(records))+' original sessions appended once; '+str(len(rejected))+' rejected no-session reservation preserved; issues='+str(len(issues))+'; evidence='+str(dest/'receipt.json'))
checkpoint('v22 reconcile missing original GPU terminal receipts',
    'Complete Phase R report, apply its audited branch and bind only permitted F0 prerequisites; finish the per-account resource summary.',
    [dest,ledger,*paths])
print(json.dumps(record),flush=True)
