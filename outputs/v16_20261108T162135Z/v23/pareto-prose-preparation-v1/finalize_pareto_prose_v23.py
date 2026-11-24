"""Format the original sealed Kaggle Pareto JSON; never calculate statistics."""
import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

BASE = Path('outputs/v16_20261108T162135Z')
ARMS = ('FGD', 'DFT', 'M1', 'B1-0')
METRICS = ('ssim', 'pq', 'kl_x1000', 'visqol')


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
    return dict(path=str(path), sha256=sha(path))


def number(value):
    if value is None:
        return 'Unavailable'
    assert type(value) in (int, float) and math.isfinite(value)
    return format(value, '.6f')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepare', action='store_true')
    args = parser.parse_args()
    documents = reenter()
    preparation = BASE / 'v23/pareto-prose-preparation-v1'
    if args.prepare:
        assert not preparation.exists(), 'Preserve the original preparation'
        progress('PRE-STEP v23/Pareto prose preparation: authority=V change2/5b/W.6; '
                 'duplicate check=absent formatter preparation, no report/statistical call; '
                 'account=none/GPU=0. Prepare formatting only; no test, audio or science on Mac.')
        preparation.mkdir(parents=True)
        shutil.copyfile(__file__, preparation / Path(__file__).name)
        receipt = dict(utc=utc(), status='PREPARED_SEALED_PARETO_PROSE_FORMATTER',
                       documents=documents, source_sha256=sha(__file__), metric_calls=0,
                       statistical_calls=0, gate_calls=0, tests_run=0, new_jobs=0, gpu_hours=0)
        (preparation / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
        checkpoint('v23 prepare prose from the original final Pareto report',
                   'Finish original Pareto owners and seal exports; run the final report once on Kaggle. '
                   'Collect the unchanged original F0 gates independently.', [preparation])
        print(json.dumps(dict(receipt=str(preparation / 'receipt.json'))), flush=True)
        return

    assert pin(preparation / Path(__file__).name)['sha256'] == sha(__file__)
    folder = BASE / 'v20b/blend-plan-final-report-v23'
    root = folder / 'collected-summary/final-pareto-report'
    collection_pin = pin(folder / 'summary-collection.json')
    collection = read(collection_pin['path'])
    assert collection['status'] == read(folder / 'latest-status.json')['status'] == 'COMPLETE'
    pins = {name: pin(root / name) for name in ('result.json', 'audit.json', 'report.json', 'intent.json')}
    for item in pins.values():
        assert any(row['path'] == item['path'] and row['sha256'] == item['sha256']
                   for row in collection['files'])
    result, audit, report = [read(pins[name]['path']) for name in ('result.json', 'audit.json', 'report.json')]
    assert result['status'] == 'COMPLETE_ORIGINAL_SEALED_PARETO_REPORT'
    assert result['contract'] == 'SC203_V23_FINAL_PARETO_ASSEMBLY_V1'
    assert (result['sources'], result['samples'], result['statistical_calls']) == (64, 448, 1)
    assert all(result[key] == 0 for key in ('metric_calls', 'f0_gate_calls', 'model_calls', 'audio_bytes', 'gpu_hours', 'scientific_gate_changes'))
    assert result['fresh_test_accessed'] is result['self_switch_allowed'] is False
    assert result['files'] == {name: pins[name]['sha256'] for name in ('intent.json', 'audit.json', 'report.json')}
    assert audit['status'] == 'PASS_COMPLETE_FINAL_PARETO_ASSEMBLY'
    assert (audit['sources'], audit['samples'], audit['cells'], audit['original_f0_partitions'], audit['new_owners']) == (64, 448, 6720, 38, 55)
    assert report['status'] == 'COMPLETE_SEALED_PARETO_REPORT'
    assert report['official_split'] == 'train' and report['role'] == 'fgd-dev'
    assert report['sources'] == 64 and report['resamples'] == 10000 and report['seed'] == 20261111
    assert report['new_gate'] is report['selection'] is report['fresh_test_accessed'] is report['self_switch_allowed'] is False
    assert set(report['arms']) == set(report['arm_means']) == set(ARMS)
    assert [row['alpha'] for row in report['grid_means']] == [i / 10 for i in range(11)]
    dest = BASE / 'v23/pareto-final-prose-v1'
    target = Path('docs/v23/PARETO_RESULTS.md')
    assert not dest.exists() and not target.exists(), 'Preserve existing report'
    progress('PRE-STEP v23/sealed Pareto prose: authority=V change2/5b/W.6; '
             'duplicate check=original COMPLETE report, committed collection and hash-bound raw-seal audit; '
             'account=none/GPU=0. Copy stored means, intervals, flags and counts only. No gate or statistics.')
    text = [
        '# Complete train-dev Pareto report', '',
        'Copied from the original complete Kaggle report. All 64 official-train fgd-dev sources and '
        '448 variants are present. The raw-seal audit covers 38 original F0 partitions and 55 unique '
        'Pareto owners. No metric, bootstrap or gate is repeated by this prose renderer.', '',
        'FGD and DFT here use the fixed F0 perturbed-clean-latent checkpoints. This is an oracle '
        'feasibility comparison, not G-F1 on real SonicMaster predictions. M1 and B1-0 are the original '
        'fixed train-dev baselines. Independent F0 verdicts remain in F0_RESULTS.md.', '',
        '## Stored mean scores', '',
        '| Arm | Mel-SSIM | PQ | KL x 1000 | ViSQOL |', '|---|---:|---:|---:|---:|',
    ]
    for arm in ARMS:
        text.append('| ' + arm + ' | ' + ' | '.join(number(report['arm_means'][arm][m]) for m in METRICS) + ' |')
    text += ['', '## Fixed X/S blend grid', '',
             'B(alpha) = alpha X + (1-alpha) S. Endpoints reuse the original sealed X/S requests; '
             'interior points use the preregistered PCM16 recipe. No alpha is selected on dev.', '',
             '| Alpha | Mel-SSIM | PQ | KL x 1000 | ViSQOL |', '|---:|---:|---:|---:|---:|']
    for row in report['grid_means']:
        text.append('| ' + str(row['alpha']) + ' | ' + ' | '.join(number(row[m]) for m in METRICS) + ' |')
    text += ['', '## Matched Mel-SSIM comparison', '',
             'Positive advantages mean better: arm minus envelope for PQ/ViSQOL, envelope minus arm '
             'for KL x 1000. Envelopes use adjacent alpha segments and may combine coordinate optima '
             'from different segments; they are not one attainable waveform. No extrapolation is used.', '',
             '| Arm | Match status | PQ advantage [95% CI] | KL x 1000 advantage [95% CI] | ViSQOL advantage [95% CI] | Strictly above sampled envelope (point) | Bracketed draws |',
             '|---|---|---|---|---|---|---|']
    for arm in ARMS:
        entry = report['arms'][arm]
        point = entry['point']
        values = []
        intervals = entry['advantage_intervals']
        assert len({v['valid_draws'] for v in intervals.values()}) == 1
        for metric in METRICS[1:]:
            interval = intervals[metric]
            mean = point['quality_advantage'][metric] if point['quality_advantage'] is not None else None
            values.append(number(mean) + ' [' + number(interval['ci_low']) + ', ' + number(interval['ci_high']) + ']')
        strict = point['strictly_above_sampled_interpolated_envelope']
        text.append('| ' + ' | '.join([arm, point['status'], *values,
            'Unresolved' if strict is None else str(strict), str(intervals['pq']['valid_draws']) + '/' + str(report['resamples'])]) + ' |')
    text += ['', 'Intervals with missing bracketing draws are conditional descriptive intervals. Missing '
             'draws are not imputed. A strict point flag is not a confidence-interval pass, continuous-frontier '
             'claim, scientific stage gate, or V.6 self-switch decision. Out-of-range arms have no matched-Mel '
             'conclusion. All adjacent segments and actual-grid dominance lists are retained in report.json.', '',
             '## Original evidence', '']
    for name, item in pins.items():
        text.append('- ' + name + ': `' + item['path'] + '`, SHA256 `' + item['sha256'] + '`.')
    dest.mkdir(parents=True)
    target.write_text('\n'.join(text) + '\n')
    receipt = dict(utc=utc(), status='REPORTED_ORIGINAL_COMPLETE_PARETO', documents=documents,
                   collection=collection_pin, original=pins, report=dict(path=str(target), sha256=sha(target)),
                   metric_calls=0, statistical_calls=0, gate_calls=0, new_jobs=0, gpu_hours=0)
    (dest / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    progress('RESULT v23/original Pareto report formatted; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v23 report the original full-support Pareto comparison',
               'Apply the independently sealed F0 verdicts; keep failed branches parked, complete reporting '
               'and preserve the no-fresh-test boundary.', [dest, target])
    print(json.dumps(dict(receipt=str(dest / 'receipt.json'), report=str(target))), flush=True)


if __name__ == '__main__':
    main()
