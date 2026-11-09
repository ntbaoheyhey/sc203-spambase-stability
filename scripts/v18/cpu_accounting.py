"""Report disjoint instrumented v18 stages; never claim complete process accounting."""
import argparse
from decimal import Decimal
import json
from pathlib import Path
import subprocess
from common import OUT, V8, artifact, now, read


def account(require_complete=False):
    stages = [
        ('validation continuation', 'validation-continuation/result.json',
         lambda d:d['cpu_usage']['total_cpu_hours']*3600),
        ('completion attestation', 'validation-completion-recovery/result.json',
         lambda d:d['cpu_seconds']),
        ('synthetic compression controls', 'comp-audit-v2/controls-execution.json',
         lambda d:d['cpu_seconds']),
        ('validation compression mechanism', 'comp-audit-v2/mechanism-execution.json',
         lambda d:d['cpu_seconds']),
        ('full validation receipt audit', 'comp-audit-v2/ledger-execution.json',
         lambda d:d['cpu_seconds']),
        ('first retention failure', 'retention-execution/result.json',
         lambda d:d['waited_children_cpu_seconds']),
        ('diagnosed retention recovery', 'retention-recovery-execution/result.json',
         lambda d:d['waited_children_cpu_seconds']),
        ('single fixed-B1 S2 rerun', 's2-execution/result.json',
         lambda d:d['waited_children_cpu_seconds']),
    ]
    rows, pending = [], []
    for label, relative, extract in stages:
        path = OUT/'v18'/relative
        if not path.exists():
            pending.append(label)
            continue
        value = float(extract(read(path)))
        assert value >= 0
        rows.append(dict(stage=label, cpu_seconds=value, evidence=artifact(path)))
    if require_complete:
        assert not pending, pending
    total = sum(row['cpu_seconds'] for row in rows)
    ledger_paths = [V8/'budget-ledger-accounts.jsonl', Path('registry/v15-gpu-ledger.jsonl'),
                    Path('registry/v16-gpu-ledger.jsonl')]
    assert not subprocess.check_output(['git','diff','7f354354','--',*[str(p) for p in ledger_paths]])
    ledger_rows = [json.loads(line, parse_float=Decimal) for p in ledger_paths
                   for line in p.read_text().splitlines() if line.strip()]
    gpu_total = sum((Decimal(row['t4_hours']) for row in ledger_rows), Decimal(0))
    return dict(utc=now(), scope='This v18 run only, not the historical full B1 campaign',
        rows=rows, pending_stages=pending, measured_cpu_seconds=total,
        measured_cpu_hours_lower_bound=total/3600,
        exact_total_cpu_hours_available=False,
        excluded_uninstrumented_work=[
            'Original failed descriptive mechanism before its accounting wrapper',
            'Imports outside measurement intervals, development tests and syntax checks',
            'Watcher, shell, Git, connector, report generation and orchestration overhead'],
        overlap_policy='One receipt per disjoint stage; nested original worker/attempt counters are not summed again',
        new_gpu_hours=0, gpu_ledger_t4_hours_unchanged=str(gpu_total),
        gpu_ledger_evidence=[artifact(p) for p in ledger_paths],
        gpu_ledger_includes_historical_provisional_reservations=True,
        gpu_gate_t4_hours=58)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--final', action='store_true')
    args = parser.parse_args()
    result = account(args.final)
    if args.final:
        with (OUT/'v18/cpu-accounting.json').open('x') as stream:
            json.dump(result, stream, indent=2)
            stream.write('\n')
    print(json.dumps(result, indent=2))
