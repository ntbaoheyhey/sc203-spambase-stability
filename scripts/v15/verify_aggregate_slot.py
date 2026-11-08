"""Run the unchanged independent audit in an explicitly available CPU slot.

Only resource scheduling differs from verify_full_aggregates.py. The source
selection, arithmetic, bootstrap draws, tolerances and report schema are reused
verbatim. Existing audit receipts are never overwritten or retried.
"""
import argparse
import json

import common as c
import verify_full_aggregates as audit


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--stage', choices=['baseline', 'p1'], required=True)
    parser.add_argument('--slot', type=int, choices=[1, 2], required=True)
    args = parser.parse_args()
    c.stop()
    dest = c.OUT / ('verify-full-aggregates-' + args.stage + '.json')
    assert not dest.exists(), 'Audit receipt already exists; reconcile, never overwrite'
    guards = [c.mutex('verify-full-aggregates'),
              c.mutex('heavy-cpu-slot-' + str(args.slot))]
    ctx = c.launch('verify-aggregate-slot-' + args.stage,
                   'scripts/v15/verify_aggregate_slot.py', device='local-audit',
                   parameters={'stage': args.stage, 'cpu_slot': args.slot,
                               'implementation': c.artifact('scripts/v15/verify_full_aggregates.py'),
                               'tolerance': audit.TOLERANCE})
    checks, evidence = (audit.baseline_checks if args.stage == 'baseline'
                        else audit.p1_checks)()
    c.put(dest, {'utc': c.now(), 'status': 'PASS', 'stage': args.stage,
                 'checks': checks, 'count': len(checks), 'tolerance': audit.TOLERANCE,
                 'max_absolute_error': max(row['absolute_error'] for row in checks),
                 'evidence': [c.artifact(path) for path in evidence],
                 'no_new_metrics_or_selection': True, 'new_method_test_scored': False,
                 'bootstrap_check': '>=5% scalar series by prospective hash; same locked source draws, math.fsum and independent linear percentile',
                 'gate_recomputed_independently': args.stage == 'p1',
                 'cpu_slot': args.slot,
                 'implementation': c.artifact('scripts/v15/verify_full_aggregates.py')})
    c.record(ctx, 'v15_verify_aggregate_slot_' + args.stage, [dest])
    print(json.dumps({'stage': args.stage, 'status': 'PASS', 'count': len(checks)}))
    for guard in guards:
        guard.close()


if __name__ == '__main__':
    main()
