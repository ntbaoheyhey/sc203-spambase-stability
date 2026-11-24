"""Reconcile plotted observations and signed counts against source receipts."""
import csv

import common as c


def main():
    ctx = c.launch('baseline-figure-audit', 'scripts/v15/audit_baseline_figure.py',
                   device='local-audit')
    root = c.Path('paper/v15/figures-baseline474')
    evidence = c.read(root / 'evidence.json')
    for pin in [evidence['source'], evidence['figure'], evidence['plotted_values']]:
        assert c.sha(pin['path']) == pin['sha256']
    source = c.read(evidence['source']['path'])
    pins = {pin['path']: pin['sha256'] for pin in source['receipts']}
    rows = list(csv.DictReader(c.Path(evidence['plotted_values']['path']).open()))
    assert len(rows) == len({r['source_id'] for r in rows}) == 474
    comparisons = 0
    for row in rows:
        for role in ['input', 'baseline']:
            path = c.OUT / 'r2-alt-cpu-metrics/metrics' / role / (row['id'] + '.json')
            assert c.sha(path) == pins[str(path)]
            raw = c.read(path)
            assert str(raw['source_id']) == row['source_id']
            for panel in evidence['panels']:
                name = panel['metric']
                assert float(row[role + '_' + name]) == raw['metrics'][name]
                comparisons += 1
    counts = []
    for panel in evidence['panels']:
        metric = panel['metric']
        direction = -1 if metric in ['mr_stft', 'lsd'] else 1
        differences = [direction * (float(row['input_' + metric]) -
                                   float(row['baseline_' + metric])) for row in rows]
        observed = {'copy_wins': sum(d > 0 for d in differences),
                    'model_wins': sum(d < 0 for d in differences),
                    'ties': sum(d == 0 for d in differences)}
        assert all(panel[key] == value for key, value in observed.items())
        counts.append({'metric': metric, **observed})
    path = root / 'numeric-audit.json'
    c.put(path, {'utc': c.now(), 'status': 'PASS', 'evidence': c.artifact(root / 'evidence.json'),
                 'comparisons': comparisons, 'sources': 474, 'counts': counts,
                 'numeric_method': 'Python scalar comparisons and integer sums; no NumPy plotting path',
                 'new_metrics': False, 'selection_on_test': False})
    c.record(ctx, 'v15_baseline_figure_audit', [path])
    print({'status': 'PASS', 'comparisons': comparisons})


if __name__ == '__main__':
    main()
