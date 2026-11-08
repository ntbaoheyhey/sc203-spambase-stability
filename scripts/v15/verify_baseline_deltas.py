"""Audit all paired baseline intervals and table verdicts without new metrics.

Use the sealed source draws with scalar fsum and linear order statistics.
Do not import the production aggregation, decision, or bootstrap functions.
"""
import math

import numpy as np

import common as c


def percentile(values, percent):
    ordered = sorted(values)
    position = (len(ordered) - 1) * percent / 100
    lo, hi = math.floor(position), math.ceil(position)
    return ordered[lo] + (position - lo) * (ordered[hi] - ordered[lo])


def paired_interval(left, right, seed=9203, repetitions=10000):
    assert len(left) == len(right) and len(left) > 0
    delta = [float(a) - float(b) for a, b in zip(left, right)]
    assert all(math.isfinite(v) for v in delta)
    draws = np.random.default_rng(seed).integers(len(delta), size=(repetitions, len(delta)))
    samples = [math.fsum(delta[int(i)] for i in draw) / len(delta) for draw in draws]
    return [percentile(samples, p) for p in (2.5, 97.5)]


def sign(value):
    return 0 if abs(value) <= 1e-12 else 1 if value > 0 else -1


def independent_verdict(cells):
    if not cells or any(row['missing'] for row in cells):
        return {'raw_level': 'chưa đủ dữ liệu để phán bảng',
                'level': 'chưa đủ dữ liệu để phán bảng', 'recognized': False}
    matched = sum(abs(row[role] - row['paper_' + role]) <=
                  .2 * abs(row['paper_' + role]) + .5 * row['last_digit']
                  for row in cells for role in ('input', 'baseline'))
    directions = sum(sign(row['baseline'] - row['input']) ==
                     sign(row['paper_baseline'] - row['paper_input']) for row in cells)
    raw = ('khớp' if matched == 2 * len(cells) else
           'khớp định tính' if directions == len(cells) else 'không khớp')
    return {'raw_level': raw, 'level': 'khớp định tính' if raw == 'khớp' else raw,
            'recognized': True, 'cells_within_tolerance': matched,
            'cells_total': 2 * len(cells), 'directions_match': directions,
            'directions_total': len(cells), 'protocol_deviation': True}


def main():
    ctx = c.launch('verify-baseline-deltas', 'scripts/v15/verify_baseline_deltas.py',
                   device='local-audit', parameters={'seed': 9203, 'resamples': 10000,
                                                     'tolerance': 1e-10})
    guards = [c.mutex('verify-baseline-deltas'), c.mutex('heavy-cpu-slot-2')]
    root = c.OUT / 'r2-alt-analysis-adapter/r2-analysis'
    summary = c.read(root / 'summary.json')
    assert summary['n_sources'] == 474
    completion_path = c.OUT / 'r2-alt-cpu-metrics/result.json'
    completion = c.read(completion_path)
    assert completion['status'] == 'complete' and completion['completed'] == 474
    assert completion['selection_on_test'] is False
    pins = {pin['path']: pin['sha256'] for pin in completion['receipts']}
    observations, checks, evidence = {}, [], [root / 'summary.json', completion_path]

    def score(source, role):
        key = (source, role)
        if key not in observations:
            path = c.OUT / 'r2-alt-cpu-metrics/metrics' / role / (source + '.json')
            assert c.sha(path) == pins[str(path)]
            observations[key] = c.read(path)['metrics']
        return observations[key]

    def close(actual, expected, context):
        error = abs(float(actual) - float(expected))
        assert math.isfinite(error) and error <= 1e-10, (context, error)
        checks.append({'context': context, 'absolute_error': error})

    unavailable, scalar_count, fad_count = [], 0, 0
    for name, pin in summary['summaries'].items():
        c.stop()
        assert c.sha(pin['path']) == pin['sha256']
        cell = c.read(pin['path'])
        evidence.append(c.Path(pin['path']))
        if cell['input']['mean'] is None or cell['baseline']['mean'] is None:
            assert 'delta_baseline_minus_input_ci95' not in cell
            unavailable.append(name)
            continue
        arrays = {}
        for role in ('baseline', 'input'):
            if '-fad_' in name:
                path = c.Path(pin['path']).parent / (role + '-bootstrap.npy')
                assert c.sha(path) == cell[role]['bootstrap_sha256']
                arrays[role] = np.load(path, allow_pickle=False).tolist()
                assert len(arrays[role]) == 10000
            else:
                key = name.split('-', 1)[1]
                values = [score(source, role) for source in cell['ids']]
                arrays[role] = [(v['attributes'][key] if name.startswith(('table1-', 'table2-'))
                                 else v[key]) * cell['scale'] for v in values]
                assert len(arrays[role]) == cell['n_sources']
        if '-fad_' in name:
            differences = [a - b for a, b in zip(arrays['baseline'], arrays['input'])]
            expected = [percentile(differences, p) for p in (2.5, 97.5)]
            fad_count += 1
        else:
            expected = paired_interval(arrays['baseline'], arrays['input'])
            scalar_count += 1
        for tail in (0, 1):
            close(cell['delta_baseline_minus_input_ci95'][tail], expected[tail],
                  name + '/paired-delta-tail-' + str(tail))

    paper_path = root.parent / 'paper-numbers.json'
    assert c.sha(paper_path) == summary['paper_sha256'] == c.sha(c.V8 / 'paper-numbers.json')
    paper = c.read(paper_path)
    evidence.append(paper_path)
    verdicts = {}
    for table in ('table1', 'table2', 'table3'):
        rows = []
        expected_names = ({table + '-' + key for key in paper[table]} if table != 'table3' else
                          {group + '-' + key for group, metrics in paper[table].items() for key in metrics})
        assert {row['name'] for row in summary['cells'][table]} == expected_names
        for row in summary['cells'][table]:
            name = row['name']
            prefix, metric = name.split('-', 1)
            reference = paper[table][metric] if table != 'table3' else paper[table][prefix][metric]
            cell = c.read(summary['summaries'][name]['path'])
            for role in ('baseline', 'input'):
                assert row['paper_' + role] == reference[role]
                assert row[role] == cell[role]['mean']
            assert row['missing'] == (row['input'] is None or row['baseline'] is None)
            rows.append({**row, 'last_digit': reference['last_digit']})
        verdicts[table] = independent_verdict(rows)
        assert verdicts[table] == summary['decisions'][table], table
    unmatched = [table for table, result in verdicts.items() if result['level'] == 'không khớp']
    assert unmatched == summary['unmatched_tables']
    assert summary['gate_F_requires_cause_review'] == (len(unmatched) >= 2)
    receipt = c.OUT / 'verify-baseline-deltas.json'
    c.put(receipt, {'utc': c.now(), 'status': 'PASS', 'checks': checks,
                    'count': len(checks), 'max_absolute_error': max(r['absolute_error'] for r in checks),
                    'tolerance': 1e-10, 'scalar_intervals_checked': scalar_count,
                    'fad_intervals_checked': fad_count, 'unavailable_intervals': unavailable,
                    'verdicts': verdicts, 'evidence': [c.artifact(p) for p in evidence],
                    'new_metric_computation': False, 'selection_on_test': False,
                    'method': 'All scalar paired deltas: same locked source draws, fsum and scalar linear percentile; '
                              'FAD paired deltas from hash-verified bootstrap arrays; table decisions from published last digits.'})
    c.record(ctx, 'v15_verify_baseline_deltas', [receipt])
    print({'status': 'PASS', 'intervals': scalar_count + fad_count, 'tables': len(verdicts)})
    for guard in guards:
        guard.close()


if __name__ == '__main__':
    main()
