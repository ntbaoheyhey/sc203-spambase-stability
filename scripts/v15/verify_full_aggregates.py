"""Independent scalar aggregation checks; no inference, fitting or selection.

Read completed baseline/P1 receipts only. Recompute means with math.fsum and
cross-check the reported full gate without importing its implementation.
The pre-existing 1e-10 scalar tolerance is unchanged.
"""
from common import *
import argparse
import csv
import math
import numpy as np
from r2_roster import load_roster

METRICS = ['mel_ssim', 'mr_stft', 'lsd', 'si_sdr', 'pq']
NAMES = ['alpha_0', 'alpha_0.25', 'alpha_0.5', 'alpha_0.75',
         'alpha_1', 'alpha_1.25', 'K4', 'K8', 'K16']
DIRECTION = dict(zip(METRICS, [1, -1, -1, 1, 1]))
THRESHOLD = dict(zip(METRICS, [.02, .05, .5, 1., .10]))
TOLERANCE = 1e-10


def percentile(values, percent):
    ordered = sorted(values)
    at = (len(ordered) - 1) * percent / 100
    left = math.floor(at)
    right = math.ceil(at)
    return ordered[left] + (at - left) * (ordered[right] - ordered[left])


def independent_bootstrap(values, seed, repetitions=10000):
    """Same locked source draws, different summation and percentile route."""
    values = list(values)
    indices = np.random.default_rng(seed).integers(len(values), size=(repetitions, len(values)))
    samples = [math.fsum(values[int(i)] for i in draw) / len(values) for draw in indices]
    return [percentile(samples, p) for p in [2.5, 97.5]]


def bootstrap_subset(keys):
    """Prospective deterministic >=5% of scalar series, independent of values."""
    return set(sorted(keys, key=lambda k: hashlib.sha256(
        (k + 'v15-independent-aggregate').encode()).hexdigest())[:math.ceil(.05 * len(keys))])


def headroom_value(candidate, copy, model, reference):
    if reference == 'best_system_mean':
        return mean(candidate) - max(mean(copy), mean(model))
    if reference == 'Copy':
        baseline = copy
    elif reference == 'SonicMaster':
        baseline = model
    else:
        assert reference == 'per_source_best'
        baseline = [max(a, b) for a, b in zip(copy, model)]
    return mean(v - b for v, b in zip(candidate, baseline))


def headroom_bootstrap(candidate, copy, model, reference, seed):
    draws = np.random.default_rng(seed).integers(len(candidate), size=(10000, len(candidate)))
    samples = [headroom_value([candidate[i] for i in draw], [copy[i] for i in draw],
                             [model[i] for i in draw], reference) for draw in draws]
    return [percentile(samples, p) for p in [2.5, 97.5]]


def mean(values):
    values = list(values)
    assert values and all(math.isfinite(v) for v in values)
    return math.fsum(values) / len(values)


def close(actual, expected, context, checks):
    if actual is None or expected is None:
        assert actual is expected, context
        error = 0.
    else:
        error = abs(float(actual) - float(expected))
        assert math.isfinite(error) and error <= TOLERANCE, (context, error)
    checks.append({'context': context, 'absolute_error': error})


def gate(means, candidate):
    pq_ok = all(means[candidate]['pq'] >= means[base]['pq'] - .10
                for base in ['alpha_0', 'SonicMaster'])
    wins = [metric for metric in METRICS[:4]
            if all(DIRECTION[metric] * (means[candidate][metric] - means[base][metric])
                   > THRESHOLD[metric] for base in ['alpha_0', 'SonicMaster'])]
    if all(means[base]['fad_clap_v2'] - means[candidate]['fad_clap_v2']
           > max(.01, .1 * means[base]['fad_clap_v2'])
           for base in ['alpha_0', 'SonicMaster']):
        wins.append('fad_clap_v2')
    return {'pq_constraint': pq_ok, 'reference_practical_wins_vs_both': wins,
            'pass': bool(pq_ok and wins)}


def baseline_checks():
    root = OUT / 'r2-alt-analysis-adapter/r2-analysis'
    summary = read(root / 'summary.json')
    assert summary['n_sources'] == 474
    completion = read(OUT / 'r2-alt-cpu-metrics/result.json')
    assert completion['status'] == 'complete' and completion['completed'] == 474
    pins = {p['path']: p['sha256'] for p in completion['receipts']}
    rows = load_roster('fixed_baseline474', True)
    scores = {}
    for row in rows:
        for role in ['input', 'baseline', 'target']:
            p = OUT / 'r2-alt-cpu-metrics/metrics' / role / (row['id'] + '.json')
            assert sha(p) == pins[str(p)]
            receipt = read(p)
            assert receipt['id'] == row['id']
            scores[row['id'], role] = receipt['metrics']
    checks, series = [], {}
    for name, pin in summary['summaries'].items():
        assert sha(pin['path']) == pin['sha256']
        cell = read(pin['path'])
        assert len(cell['ids']) == len(set(cell['ids'])) == cell['n_sources']
        if '-fad_' in name:
            continue  # Separate independent FAD arithmetic check already required.
        if name.startswith(('table1-', 'table2-')):
            key = name.split('-', 1)[1]
            get = lambda s: s['attributes'][key]
            expected_ids = {r['id'] for r in rows if key in r['specifics']}
        else:
            group, key = name.split('-', 1)
            get = lambda s: s[key]
            assert group in ['all', 'single', 'multi']
            expected_ids = {r['id'] for r in rows if group == 'all'
                            or (len(r['specifics']) == 1 if group == 'single'
                                else len(r['specifics']) > 1)}
        assert set(cell['ids']) == expected_ids, name
        for role in ['input', 'baseline', 'target']:
            values = [get(scores[sid, role]) for sid in cell['ids']]
            expected = None if any(v is None for v in values) else mean(
                v * cell['scale'] for v in values)
            close(cell[role]['mean'], expected, name + '/' + role, checks)
            if expected is not None:
                series[name + '/' + role] = (
                    [v * cell['scale'] for v in values], cell[role]['ci95'])
    for key in sorted(bootstrap_subset(series)):
        stop()
        values, ci = series[key]
        expected = independent_bootstrap(values, 9203)
        for tail in range(2):
            close(ci[tail], expected[tail], 'bootstrap/' + key + '/' + str(tail), checks)
    return checks, [OUT / 'r2-alt-cpu-metrics/result.json', root / 'summary.json']


def p1_checks():
    root = OUT / 'p1-full-statistics'
    completion_path = OUT / 'p1-full-cpu-metrics/result.json'
    completion = read(completion_path)
    result = read(root / 'result.json')
    assert completion['status'] == result['status'] == 'complete'
    assert completion['completed'] == result['sources'] == 329
    assert completion['test_scored'] is False and completion['consumed_scored'] is False
    pins = {p['path']: p['sha256'] for p in completion['receipts']}
    baseline_completion = read(OUT / 'r2-alt-cpu-metrics/result.json')
    assert baseline_completion['status'] == 'complete'
    baseline_pins = {p['path']: p['sha256'] for p in baseline_completion['receipts']}
    rows = load_roster('p1_trainval329')
    values = {}
    for row in rows:
        for name in NAMES:
            p = OUT / 'p1-full-cpu-metrics' / name / (row['id'] + '.json')
            assert sha(p) == pins[str(p)]
            receipt = read(p)
            assert receipt['v11_split'] == row['v11_split']
            values[row['id'], name] = receipt['metrics']
        p = OUT / 'r2-alt-cpu-metrics/metrics/baseline' / (row['id'] + '.json')
        assert sha(p) == baseline_pins[str(p)]
        receipt = read(p)
        assert receipt['v11_split'] == row['v11_split']
        values[row['id'], 'SonicMaster'] = receipt['metrics']
        for metric in METRICS:
            # Independent explicit tie break, all metrics attached to one waveform.
            chosen = min(range(6), key=lambda j: (
                -DIRECTION[metric] * values[row['id'], NAMES[j]][metric], j))
            values[row['id'], 'scalar_oracle_' + metric] = values[row['id'], NAMES[chosen]]
    summary = list(csv.DictReader((root / 'summary.csv').open()))
    checks, by_group, series, headroom_series = [], {}, {}, {}
    methods = NAMES + ['SonicMaster'] + ['scalar_oracle_' + m for m in METRICS]
    headrooms = list(csv.DictReader((root / 'headroom.csv').open()))
    assert len(headrooms) == 990
    keys = [(r['split'], r['method'], r['metric'], r['reference']) for r in headrooms]
    assert len(keys) == len(set(keys))
    assert len(summary) == 3 * len(methods) * 6
    keys = [(r['split'], r['method'], r['metric']) for r in summary]
    assert len(keys) == len(set(keys))
    for group in ['trainval', 'train', 'val']:
        selected = [r for r in rows if group == 'trainval' or r['v11_split'] == group]
        means = {name: {m: mean(values[r['id'], name][m] for r in selected)
                        for m in METRICS} for name in methods}
        for r in [r for r in summary if r['split'] == group]:
            assert int(r['sources']) == len(selected)
            name, metric = r['method'], r['metric']
            if metric == 'fad_clap_v2':
                fad = read(root / 'fad' / (group + '-' + name) / 'summary.json')
                assert fad['n'] == len(selected)
                close(float(r['mean']), fad['mean'], group + '/' + name + '/FAD', checks)
                means[name][metric] = fad['mean']
            else:
                close(float(r['mean']), means[name][metric], group + '/' + name + '/' + metric, checks)
                series[group + '/' + name + '/' + metric] = (
                    [values[row['id'], name][metric] for row in selected],
                    [float(r['ci_low']), float(r['ci_high'])])
        independent = {name: gate(means, name) for name in methods
                       if name not in ['alpha_0', 'SonicMaster']}
        assert set(independent) == set(result['gates'][group])
        for name, verdict in independent.items():
            for key, expected in verdict.items():
                assert result['gates'][group][name][key] == expected, (group, name, key)
        by_group[group] = independent
        for r in [r for r in headrooms if r['split'] == group]:
            assert int(r['sources']) == len(selected)
            name, metric, reference = r['method'], r['metric'], r['reference']
            key = '/'.join([group, name, metric, reference])
            if metric == 'fad_clap_v2':
                assert reference in ['Copy', 'SonicMaster']
                base_name = 'alpha_0' if reference == 'Copy' else 'SonicMaster'
                delta = means[base_name][metric] - means[name][metric]
                arrays = []
                for method in [base_name, name]:
                    fad = read(root / 'fad' / (group + '-' + method) / 'summary.json')
                    pin = fad['bootstrap']
                    assert sha(pin['path']) == pin['sha256']
                    array = np.load(pin['path'], allow_pickle=False)
                    assert array.shape == (10000,) and np.isfinite(array).all()
                    arrays.append(array)
                differences = [float(a) - float(b) for a, b in zip(*arrays)]
                for label, p in [('ci_low', 2.5), ('ci_high', 97.5)]:
                    close(float(r[label]), percentile(differences, p), 'headroom/' + key + '/' + label, checks)
            else:
                vectors = [[DIRECTION[metric] * values[row['id'], method][metric]
                            for row in selected] for method in [name, 'alpha_0', 'SonicMaster']]
                delta = headroom_value(*vectors, reference)
                headroom_series[key] = (*vectors, reference, [float(r['ci_low']), float(r['ci_high'])])
            close(float(r['favorable_delta']), delta, 'headroom/' + key, checks)
    passed = [name for name, g in by_group['trainval'].items() if g['pass']]
    assert set(passed) == set(result['passed_candidates'])
    assert result['gate_P1_full'] == ('PASS' if passed else 'FAIL')
    assert result['FROZEN_SELECTION_created'] is False and result['test_scored'] is False
    for key in sorted(bootstrap_subset(series)):
        stop()
        values_for_series, ci = series[key]
        expected = independent_bootstrap(values_for_series, 15007)
        for tail in range(2):
            close(ci[tail], expected[tail], 'bootstrap/' + key + '/' + str(tail), checks)
    for key in sorted(bootstrap_subset(headroom_series)):
        stop()
        candidate, copy, model, reference, ci = headroom_series[key]
        expected = headroom_bootstrap(candidate, copy, model, reference, 15007)
        for tail in range(2):
            close(ci[tail], expected[tail], 'headroom-bootstrap/' + key + '/' + str(tail), checks)
    return checks, [completion_path, root / 'result.json', root / 'summary.csv', root / 'headroom.csv']


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--stage', choices=['baseline', 'p1'], required=True)
    args = parser.parse_args()
    ctx = launch('verify-full-aggregates-' + args.stage, 'scripts/v15/verify_full_aggregates.py',
                 device='local-audit', parameters={'stage': args.stage, 'tolerance': TOLERANCE})
    locks = [mutex('verify-full-aggregates'), mutex('heavy-cpu-slot-1')]
    dest = OUT / ('verify-full-aggregates-' + args.stage + '.json')
    checks, evidence = (baseline_checks if args.stage == 'baseline' else p1_checks)()
    put(dest, {'utc': now(), 'status': 'PASS', 'stage': args.stage,
               'checks': checks, 'count': len(checks), 'tolerance': TOLERANCE,
               'max_absolute_error': max(c['absolute_error'] for c in checks),
               'evidence': [artifact(p) for p in evidence],
               'no_new_metrics_or_selection': True, 'new_method_test_scored': False,
               'bootstrap_check': '>=5% scalar series by prospective hash; same locked source draws, math.fsum and independent linear percentile',
               'gate_recomputed_independently': args.stage == 'p1'})
    record(ctx, 'v15_verify_full_aggregates_' + args.stage, [dest])
    print(json.dumps({'stage': args.stage, 'status': 'PASS', 'count': len(checks)}))


if __name__ == '__main__':
    main()
