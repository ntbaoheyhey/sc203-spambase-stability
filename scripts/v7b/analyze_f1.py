"""Compare all 48 validation points to frozen baseline and copy-input."""

import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
from pathlib import Path

import numpy as np

from sonic_panel.analysis import METRICS
from sonic_panel.v7b_analysis import PAIRED, REFERENCE, bootstrap_fad, compare, correlations
from sonic_refine.common import digest, now, read_json, sha, write_json


ROOT = Path('outputs/v5_panel_20261106T025157Z')


def fad_job(job):
    name, embeddings, targets, out, input_hash = job
    folder = out / 'fad-bootstrap' / name
    folder.mkdir(parents=True, exist_ok=True)
    n = len(targets)
    indices = np.random.default_rng(9203).integers(n, size=(10000, n))
    identity = digest({'input': input_hash, 'name': name, 'n': n,
                       'values': digest(embeddings.tolist()), 'targets': digest(targets.tolist())})
    if (folder / 'receipt.json').exists():
        receipt = read_json(folder / 'receipt.json')
        assert receipt['identity'] == identity
        assert sha(folder / 'bootstrap.npy') == receipt['bootstrap_sha256']
        return name, receipt['fad'], np.load(folder / 'bootstrap.npy', allow_pickle=False)
    value, boot, error = bootstrap_fad(embeddings, targets, indices)
    np.save(folder / 'bootstrap.npy', boot, allow_pickle=False)
    write_json(folder / 'receipt.json', {'utc': now(), 'identity': identity, 'fad': value,
               'bootstrap_replicates': 10000, 'n_sources': n, 'seed': 9203,
               'maximum_equivalence_error': error, 'bootstrap_sha256': sha(folder / 'bootstrap.npy')})
    print(f'{name}: FAD + 10000 source bootstraps complete', flush=True)
    return name, value, boot


def main(out, workers):
    active = read_json(ROOT / 'b2/active-run.json')
    assert active['status'] == 'COMPLETE' and not active['pending_verification'] and active['budget_charged']
    carry_path = Path(active['evidence']) / 'b2-carry.json'
    carry = read_json(carry_path)
    verification = read_json(active['verification'])
    assert sha(active['verification']) == active['verification_sha256']
    assert carry['completed'] == verification['completed'] == 3264
    assert sha(carry_path) == verification['carry_sha256']
    spec = read_json(ROOT / 'b2/sweep-spec.json')
    assert carry['spec_sha256'] == sha(ROOT / 'b2/sweep-spec.json')
    b1 = ROOT / 'b1/download/outputs' / ROOT.name / 'b1/panel'
    b1_verification = read_json(ROOT / 'b1/verification.json')
    method = read_json(out / 'method-lock.json')
    assert sha(method['method']) == method['method_sha256']
    inputs = {'carry_sha256': sha(carry_path), 'b1_verification_sha256': sha(ROOT / 'b1/verification.json'),
              'method_sha256': method['method_sha256'], 'script_sha256': sha(Path(__file__)),
              'statistics_source_sha256': sha(Path('src/sonic_panel/v7b_analysis.py'))}
    input_hash = digest(inputs)
    write_json(out / 'comparison-inputs.json', inputs)
    for name, expected in b1_verification['files'].items():
        assert sha(b1 / name) == expected, name
    ids = [row['id'] for row in spec['rows']]
    targets = np.array([np.load(b1 / 'metrics/target' / (key + '.npy'), allow_pickle=False) for key in ids])
    data, embeddings = {}, {}
    for role, name in [('baseline', 'baseline'), ('input', 'copy_input')]:
        receipts = [read_json(b1 / 'metrics' / role / (key + '.json')) for key in ids]
        data[name] = {m: np.array([r['metrics'][m] for r in receipts]) for m in PAIRED}
        embeddings[name] = np.array([np.load(b1 / 'metrics' / role / (key + '.npy'), allow_pickle=False) for key in ids])
    records = {(r['run_id'], r['id']): r for r in carry['records']}
    unique = [r for r in spec['runs'] if not r['repeat']]
    for point in unique:
        name = point['run_id']
        ordered = [records[(name, key)] for key in ids]
        data[name] = {m: np.array([r['metrics'][m] for r in ordered]) for m in PAIRED}
        embeddings[name] = np.array([r['embedding'] for r in ordered])
    baseline_points = [r for r in spec['runs'] if r['config'] == spec['baseline_config']]
    for point in baseline_points:
        for key in ids:
            r = records[(point['run_id'], key)]
            receipt = read_json(b1 / 'baseline' / key / 'receipt.json')
            assert r['output_sha256'] == receipt['output_sha256'], (point['run_id'], key)
    jobs = [(name, values, targets, out, input_hash) for name, values in embeddings.items()]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for name, value, boot in pool.map(fad_job, jobs):
            data[name].update(fad_value=value, fad_boot=boot)
    thresholds = {'mel_ssim': 0.02, 'mr_stft': 0.05, 'lsd': 0.5, 'si_sdr': 1, 'pq': 0.10,
                  'fad_clap': max(0.01, 0.1 * data['baseline']['fad_value'])}
    indices = np.random.default_rng(9203).integers(64, size=(10000, 64))
    comparisons = []
    for point in unique:
        name = point['run_id']
        reference_results = {ref: compare(data[name], data[ref], thresholds, indices)
                             for ref in ['baseline', 'copy_input']}
        wins = [m for m in REFERENCE if reference_results['copy_input'][m]['practical_win']]
        sensitivity = reference_results['copy_input']['fad_clap']
        comparisons.append({**point, 'comparisons': reference_results, 'reference_wins_copy_input': wins,
                            'n_reference_wins_copy_input': len(wins),
                            'fad_copy_win_baseline_threshold': bool(sensitivity['directed_delta'] > thresholds['fad_clap']
                                                                    and sensitivity['ci95'][0] > 0)})
    summary = {'utc': now(), 'status': 'verified_validation_analysis', 'input_identity': inputs,
               'n_configurations': 48, 'n_sources': 64, 'baseline_hash_matches': len(baseline_points) * 64,
               'bootstrap': {'replicates': 10000, 'seed': 9203, 'type': 'paired_source_percentile',
                             'coverage': 'pointwise_exploratory_on_validation'},
               'thresholds_baseline': thresholds, 'comparisons': comparisons,
               'n_configurations_winning_at_least_two_reference_metrics': sum(len(r['reference_wins_copy_input']) >= 2 for r in comparisons),
               'baseline_vs_copy_input': compare(data['baseline'], data['copy_input'], thresholds, indices)}
    write_json(out / 'comparisons.json', summary)
    with (out / 'comparisons.csv').open('w') as stream:
        writer = csv.writer(stream)
        writer.writerow(['config', 'reference', 'metric', 'directed_delta', 'ci95_low', 'ci95_high', 'threshold', 'practical_win'])
        for row in comparisons:
            for reference, metrics in row['comparisons'].items():
                for metric, result in metrics.items():
                    writer.writerow([row['run_id'], reference, metric, result['directed_delta'],
                                     *result['ci95'], result['practical_threshold'], result['practical_win']])
    write_json(out / 'correlations.json', correlations(data['baseline'], data['copy_input']))
    groups = {}
    for group in ['EQ', 'Dynamics']:
        groups['group_' + group] = [i for i, row in enumerate(spec['rows']) if row['group'] == group]
    attributes = sorted({attribute for row in spec['rows'] for attribute in row['specifics']})
    for attribute in attributes:
        groups['attribute_' + attribute] = [i for i, row in enumerate(spec['rows']) if attribute in row['specifics']]
    severity = sorted(range(64), key=lambda i: (data['copy_input']['lsd'][i], spec['rows'][i]['source_id']))
    for label, subset in zip(['low', 'middle', 'high'], np.array_split(severity, 3)):
        groups['severity_' + label] = subset.tolist()
    group_jobs, group_data = [], {}
    for group, members in groups.items():
        if len(members) < 2:
            group_data[group] = {'status': 'insufficient_sources_for_FAD', 'n_sources': len(members)}
            continue
        for method_name in ['baseline', 'copy_input']:
            key = group + '__' + method_name
            group_data[key] = {m: data[method_name][m][members] for m in PAIRED}
            group_jobs.append((key, embeddings[method_name][members], targets[members], out, input_hash))
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for name, value, boot in pool.map(fad_job, group_jobs):
            group_data[name].update(fad_value=value, fad_boot=boot)
    group_results = []
    for group, members in groups.items():
        if len(members) < 2:
            group_results.append({'group': group, 'n_sources': len(members), 'status': 'insufficient_sources'})
            continue
        sampled = np.random.default_rng(9203).integers(len(members), size=(10000, len(members)))
        result = compare(group_data[group + '__baseline'], group_data[group + '__copy_input'], thresholds, sampled)
        group_results.append({'group': group, 'n_sources': len(members), 'ids': [ids[i] for i in members],
                              'input_target_lsd_min': float(data['copy_input']['lsd'][members].min()),
                              'input_target_lsd_max': float(data['copy_input']['lsd'][members].max()),
                              'baseline_vs_copy_input': result,
                              'wins': [m for m in METRICS if result[m]['practical_win']],
                              'reference_wins': [m for m in REFERENCE if result[m]['practical_win']]})
    write_json(out / 'subgroups.json', {'utc': now(), 'groups': group_results,
               'severity_rule': 'validation input-target LSD ascending, source_id tie break, numpy array_split into thirds',
               'inference_scope': 'Exploratory pointwise intervals; small attribute groups and correlated metrics limit inference.'})
    print({'status': 'comparisons_and_validity_complete', 'no_op_two_metric_winners': summary['n_configurations_winning_at_least_two_reference_metrics']}, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=3)
    args = parser.parse_args()
    main(args.out, args.workers)
