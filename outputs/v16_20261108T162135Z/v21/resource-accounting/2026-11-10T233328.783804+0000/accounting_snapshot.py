"""Summarize original terminal GPU receipts without claiming exact billing."""
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
sys.path.insert(0, 'scripts/v21')
from phase_r_step import reenter, progress, checkpoint, read, sha, utc

reenter()
accounts = ('aajayagh','lquangnhtt','sirvesta128','mnhcutephoomaique','vientaifjs','tietietie')
base = Path('outputs/v16_20261108T162135Z/v20b')
ledger_path = Path('registry/v20-gpu-ledger.jsonl')
ledger = [json.loads(line) for line in ledger_path.read_text().splitlines() if line.strip()]
assert len({row['entry_id'] for row in ledger}) == len(ledger)
totals = {account:dict(sessions=0,logged_t4_hours=0.,conservative_t4_hours=0.,
                       retained_reservation_t4_hours=0.) for account in accounts}
evidence = []
for pin in (row['evidence'] for row in ledger):
    assert sha(pin['path']) == pin['sha256']
terminal = {row['evidence']['path']:row for row in ledger if row['kind']=='completed_reservation_retained'}
paths = sorted(base.glob('*/gpu-accounting.json'))
assert set(terminal) == {str(path) for path in paths}
for path in paths:
    assert subprocess.check_output(['git','show','HEAD:'+str(path)]) == path.read_bytes()
    receipt = read(path)
    entry = terminal[str(path)]
    account = entry['account']
    assert account in accounts and receipt['kernel'].split('/')[0] == account
    assert receipt['status'] == 'TERMINAL_WITHIN_RESERVED_BOUND' and not receipt['pending_reservation']
    assert receipt['terminal_status'] in ('COMPLETE','ERROR','CANCELLED')
    for key in ('log','budget'):
        assert sha(receipt[key]['path']) == receipt[key]['sha256']
    expected = receipt['allocated_t4_count']*receipt['logged_seconds']/3600
    assert math.isclose(receipt['logged_t4_hours'], expected, rel_tol=1e-12)
    assert receipt['logged_t4_hours'] <= receipt['conservative_t4_hours'] <= receipt['charged_t4_hours']
    assert receipt['exact_bill_available'] is False
    reservation = [row for row in ledger if row['entry_id']==path.parent.name+'-reservation']
    assert len(reservation)==1 and reservation[0]['account']==account
    assert reservation[0]['evidence']==receipt['budget']
    assert math.isclose(reservation[0]['t4_hours'],receipt['charged_t4_hours'],rel_tol=1e-12)
    totals[account]['sessions'] += 1
    for name in ('logged_t4_hours','conservative_t4_hours'):
        totals[account][name] += receipt[name]
    totals[account]['retained_reservation_t4_hours'] += receipt['charged_t4_hours']
    evidence.append(dict(path=str(path),sha256=sha(path),account=account,
        terminal_status=receipt['terminal_status'],logged_t4_hours=receipt['logged_t4_hours'],
        conservative_t4_hours=receipt['conservative_t4_hours'],retained_reservation_t4_hours=receipt['charged_t4_hours']))
unresolved = [row['entry_id'] for row in ledger if row['kind']=='reservation'
              and str(base/row['entry_id'].removesuffix('-reservation')/'gpu-accounting.json') not in terminal]
assert not unresolved
dest = base.parent/'v21/resource-accounting'/utc().replace(':','')
dest.mkdir(parents=True,exist_ok=False)
record = dict(utc=utc(),status='VERIFIED_ORIGINAL_TERMINAL_ACCOUNTING',totals=totals,
    terminal_receipts=len(evidence),evidence=evidence,unresolved_reservations=unresolved,
    ledger=dict(path=str(ledger_path),sha256=sha(ledger_path)),
    exact_billing=False,current_quota_claimed=False,metric_calls=0,new_gpu_sessions=0,
    interpretation='Log-timestamp estimates count allocated T4 devices. Conservative values add original setup/finalization margins. Retained reservations are not billed usage or available quota.')
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
lines = ['\n## '+record['utc']+' — verified terminal GPU accounting\n',
    'All '+str(len(evidence))+' original v20/v21 GPU sessions have terminal receipts; no unresolved reservation is inferred from this ledger. Receipt, log and budget hashes and per-device arithmetic pass. This is a timestamped estimate, not Kaggle billing or current quota. CPU jobs are excluded.\n',
    '| Account | Terminal sessions | Logged T4-h | With original margins | Retained reservation T4-h |',
    '|---|---:|---:|---:|---:|']
for account,row in totals.items():
    lines.append('| '+account+' | '+str(row['sessions'])+' | '+format(row['logged_t4_hours'],'.9f')+
        ' | '+format(row['conservative_t4_hours'],'.9f')+' | '+format(row['retained_reservation_t4_hours'],'.9f')+' |')
lines += ['', 'Evidence: `'+str(dest/'receipt.json')+'`. Failed GPU sessions remain included. No historical reservation credit is released and no new GPU launch is authorized by this snapshot.\n']
with Path('docs/v21/REPORT_v21.md').open('a') as stream: stream.write('\n'.join(lines))
progress('RESULT 5e/resource accounting: '+str(len(evidence))+' original terminal receipts and ledger/log/budget hashes PASS; separate logged estimates and retained reservations; evidence='+str(dest/'receipt.json'))
checkpoint('v21 reconcile per-account terminal GPU accounting',
    'Monitor original Phase R/baseline owners and collect the metadata inventory diagnosis; resume only verified original transport work.',
    [dest,'docs/v21/REPORT_v21.md'])
print(json.dumps(dict(evidence=str(dest/'receipt.json'),totals=totals)),flush=True)
