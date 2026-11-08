"""Read-only verification of the reminder's budget display against three ledgers."""
from common import *
from decimal import Decimal


def main():
    ctx=launch('snapshot-ledger-display-verification',__file__,device='local-audit',
        parameters=dict(display_only=True,new_gpu_hours=0,controller_restart=False))
    dest=OUT/'snapshot-ledger-display-verification';dest.mkdir()
    paths=[V8/'budget-ledger-accounts.jsonl',Path('registry/v15-gpu-ledger.jsonl'),Path('registry/v16-gpu-ledger.jsonl')]
    snapshot=DOCS/'handoff/AUTO_SNAPSHOT_latest.md'
    put(dest/'intent.json',dict(utc=now(),inputs=[artifact(p) for p in [*paths,snapshot]],parameters=ctx['parameters']))
    expected=sum(Decimal(str(row['t4_hours'])) for p in paths
                 for row in (json.loads(s) for s in p.read_text().splitlines() if s))
    raw=snapshot.read_text()
    displayed=Decimal(re.search(r'Ledger encumbered T4-hours \(actual \+ provisional/reserved\): ([0-9.]+)',raw).group(1))
    assert abs(displayed-expected)<Decimal('0.000000000001')
    assert all(str(p) in raw for p in paths)
    assert 'overnight_reminder_v16.sh' in raw
    assert 'Ledger T4-hours: 23.' not in raw
    copy=dest/'verified-snapshot.md';copy.write_text(raw)
    result=dict(utc=now(),status='PASS',encumbered_t4_hours=str(expected),displayed=str(displayed),
                ledger_modified=False,controller_restarted=False,old_snapshots_retained=True)
    put(dest/'result.json',result)
    record(ctx,'v16_snapshot_ledger_display_verification',[dest/'intent.json',dest/'result.json',copy],status='PASS')
    print(json.dumps(result))


if __name__=='__main__':main()
