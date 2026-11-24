"""Terminal GPU accounting with retained conservative reservations, no relaunch."""
import fcntl
import json
import os
from pathlib import Path
import re
import sys
sys.path.insert(0,'scripts/v16')
from common import now, artifact, put


def main(name):
    base=Path('outputs/v16_20261108T162135Z/v20b')
    folder=base/name
    terminal=json.loads((folder/'latest-status.json').read_text())
    assert terminal['status'] in ('COMPLETE','ERROR','CANCELLED')
    budget=json.loads((folder/'budget-gate.json').read_text())
    result_path=folder/'gpu-accounting.json'
    assert not result_path.exists()
    logfile=folder/'collected/kernel.redacted.log'
    stamps=[float(v) for v in re.findall(r'"time"\s*:\s*([0-9.]+)',logfile.read_text())]
    assert stamps
    seconds=max(stamps)
    conservative=2*(seconds+budget['finalization_margin_s'])/3600
    bound=budget['reservation_t4_hours']
    assert conservative<=bound, 'Reservation exceeded; stop further GPU work'
    result=dict(utc=now(),status='TERMINAL_WITHIN_RESERVED_BOUND',kernel=terminal['ref'],
        terminal_status=terminal['status'],logged_seconds=seconds,
        allocated_t4_count=2,logged_t4_hours=2*seconds/3600,
        conservative_t4_hours=conservative,charged_t4_hours=bound,
        startup_finalization_margin_s=budget['finalization_margin_s'],
        exact_bill_available=False,pending_reservation=False,
        accounting='Full reservation remains charged; no unused-credit assumption',
        log=artifact(logfile),budget=artifact(folder/'budget-gate.json'))
    ledger=Path('registry/v20-gpu-ledger.jsonl')
    with ledger.open('a+') as f:
        fcntl.flock(f,fcntl.LOCK_EX);f.seek(0)
        rows=[json.loads(l) for l in f if l.strip()]
        ident=name+'-terminal'
        assert ident not in {r['entry_id'] for r in rows}
        assert name+'-reservation' in {r['entry_id'] for r in rows}
        put(result_path,result)
        f.write(json.dumps(dict(entry_id=ident,utc=now(),kind='completed_reservation_retained',
            account=terminal['ref'].split('/')[0],kernel=terminal['ref'],t4_hours=0,
            charged_total_t4_hours=bound,evidence=artifact(result_path)))+'\n')
        f.flush();os.fsync(f.fileno())
    print(json.dumps(result))


if __name__=='__main__':main(sys.argv[1])
