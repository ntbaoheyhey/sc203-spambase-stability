"""Report the committed partial-EQ oracle without rendering or rescoring audio."""
from common import *
import math
import numpy as np

METRICS = ('ssim', 'pq', 'kl', 'mr_stft', 'lsd')


def paired_summary(values, source_ids, *, seed, replicates):
    values = np.asarray(values, dtype=np.float64)
    if values.ndim != 1 or len(values) != len(source_ids) or not np.isfinite(values).all():
        raise ValueError('One finite paired difference per observation is required')
    sources = sorted(set(source_ids))
    if not sources:
        raise ValueError('Empty group')
    result = dict(mean=float(values.mean()), samples=len(values), sources=len(sources), ci95=None)
    if len(sources) == 1:
        return dict(result, ci_status='NOT_ESTIMATED_SINGLE_SOURCE')
    sums = np.asarray([values[np.asarray(source_ids) == s].sum() for s in sources])
    counts = np.asarray([source_ids.count(s) for s in sources])
    draws = np.random.default_rng(seed).integers(0, len(sources), (replicates, len(sources)))
    estimates = sums[draws].sum(axis=1) / counts[draws].sum(axis=1)
    result.update(ci95=np.quantile(estimates, [.025, .975]).tolist(),
                  ci_status='POINTWISE_EXPLORATORY_SOURCE_BOOTSTRAP')
    return result


def validate_and_read(plan, execution):
    if execution['status'] != 'COMPLETE_PARTIAL_ORACLE' or execution['samples'] != 21:
        raise RuntimeError('All 21 committed oracle samples must complete before analysis')
    if (execution['source_count'] != 21 or execution['test_audio_read'] or
            execution['new_gpu_hours'] or execution['selection_trials_started'] or
            execution['fitted_parameters']):
        raise RuntimeError('Partial-oracle scope differs')
    expected = {e['row']['sample_id']: e for e in plan['rows']}
    rows = []
    for receipt in execution['records']:
        sid = receipt['sample_id']
        entry = expected.pop(sid)
        if receipt['source_id'] != entry['row']['source_id'] or set(receipt['scores']) != {'X', 'S', 'O'}:
            raise RuntimeError('Exact cohort and branch coverage required')
        row = dict(sample_id=sid, source_id=receipt['source_id'],
                   attributes=entry['row']['attributes'],
                   missing_normalization_branch=entry['missing_normalization_branch'], scores={}, renders={})
        for branch, pin in receipt['scores'].items():
            if artifact(pin['path']) != pin:
                raise RuntimeError('Changed oracle score receipt')
            saved = read(pin['path'])
            if (saved['sample_id'] != sid or saved['source_id'] != row['source_id'] or
                    saved['branch'] != branch or saved['attributes'] != row['attributes'] or
                    saved['missing_normalization_branch'] != row['missing_normalization_branch'] or
                    artifact(saved['render']['path']) != saved['render']):
                raise RuntimeError('Score or render identity changed')
            scores = saved['scores']
            if set(scores) != set(METRICS) | {'errors'} or set(scores['errors']) != set(row['attributes']):
                raise RuntimeError('Metric coverage differs')
            if not all(math.isfinite(v) for v in [*(scores[m] for m in METRICS), *scores['errors'].values()]):
                raise RuntimeError('Nonfinite collected score')
            rendered = read(saved['render']['path'])
            if rendered['shape'] != [plan['support_frames'], 2] or rendered['target_parameters_fitted']:
                raise RuntimeError('Transform support or target use differs')
            row['scores'][branch], row['renders'][branch] = scores, rendered
        rows.append(row)
    if expected or len({r['source_id'] for r in rows}) != 21:
        raise RuntimeError('Incomplete or duplicated oracle cohort')
    return rows


def summarize_group(name, rows, plan):
    ids = [r['source_id'] for r in rows]
    means = {b: {m: float(np.mean([r['scores'][b][m] for r in rows])) for m in METRICS}
             for b in ('X', 'S', 'O')}
    contrasts = {m: paired_summary([r['scores']['O'][m] - r['scores']['S'][m] for r in rows], ids,
        seed=plan['bootstrap_seed'], replicates=plan['bootstrap_replicates']) for m in METRICS}
    attrs = {}
    for attr in sorted({a for r in rows for a in r['attributes']}):
        selected = [r for r in rows if attr in r['attributes']]
        attrs[attr] = dict(means={b: float(np.mean([r['scores'][b]['errors'][attr] for r in selected]))
                                  for b in ('X', 'S', 'O')},
            oracle_minus_s=paired_summary([r['scores']['O']['errors'][attr]-r['scores']['S']['errors'][attr]
                for r in selected], [r['source_id'] for r in selected], seed=plan['bootstrap_seed'],
                replicates=plan['bootstrap_replicates']))
    clipping = {b: dict(maximum_preclamp_peak=max(r['renders'][b]['preclamp_peak'] for r in rows),
        mean_out_of_range_fraction=float(np.mean([r['renders'][b]['out_of_range_fraction'] for r in rows])),
        samples_with_out_of_range=sum(r['renders'][b]['out_of_range_count'] > 0 for r in rows))
        for b in ('X', 'S', 'O')}
    return dict(name=name, samples=len(rows), sources=len(set(ids)), means=means,
                oracle_minus_s=contrasts, attribute_errors=attrs, clipping=clipping)


def interval(value):
    if value['ci95'] is None:
        return f"{value['mean']:+.5f}; CI not estimated (one source)"
    low, high = value['ci95']
    return f"{value['mean']:+.5f} [{low:+.5f}, {high:+.5f}]"


def report_text(summary, plan):
    groups = summary['groups']
    lines = [
        '# C-oracle: partial inversion of known EQ on official validation', '',
        'All 21 predeclared stable-EQ examples were scored. This is a diagnostic using true degradation '
        'parameters, not a deployable method, a selected B1 variant or an official-test result. '
        'The other 43 original validation examples remain excluded for the previously recorded operator/metadata limitations.', '',
        'The inverse uses the unchanged upstream SOS coefficients in reverse order, zero initial state, '
        'and the observed input only. No gain, lag, DC or coefficient is fitted to clean audio. '
        'Audio is evaluated on the fixed 1,320,960-frame prefix at 44.1 kHz; the exact float oracle '
        'and its clamped PCM16 export are retained. X is copy-input, S is SonicMaster, O is the partial oracle.', '',
        'The generator can remove DC and apply an unrecorded random peak-normalization factor. '
        'That normalization branch was triggered for 12 of these 21 examples; its scale is not inverted. '
        'Quantization and possible clipping remain. The earlier 42/42 synthetic inverse-identity controls '
        'test the operator implementation; the tables below are actual dataset measurements.', '',
        'Each group reports all eligible sources. Paired O−S intervals are 95% pointwise exploratory '
        'source-bootstrap intervals (10,000 resamples, seed 20261109), with no CI for singleton groups. '
        'They are not multiplicity-adjusted tests of the seven locked B1 criteria. '
        'Higher mel-SSIM/PQ and lower KL/MR-STFT/LSD are better.', '',
        '| Group | Sources | mel-SSIM X / S / O | O−S [95% CI] | PQ X / S / O | O−S [95% CI] |',
        '|---|---:|---|---|---|---|']
    for group in groups:
        triples = lambda m: ' / '.join(f"{group['means'][b][m]:.5f}" for b in ('X', 'S', 'O'))
        lines.append(f"| {group['name']} | {group['sources']} | {triples('ssim')} | {interval(group['oracle_minus_s']['ssim'])} | {triples('pq')} | {interval(group['oracle_minus_s']['pq'])} |")
    lines += ['', 'Level-sensitive and spectral error checks (KL is unscaled):', '',
        '| Group | Metric | X | S | O | O−S [95% CI] |', '|---|---|---:|---:|---:|---|']
    for group in groups:
        for metric in ('kl', 'mr_stft', 'lsd'):
            vals = ' | '.join(f"{group['means'][b][metric]:.5f}" for b in ('X', 'S', 'O'))
            lines.append(f"| {group['name']} | {metric} | {vals} | {interval(group['oracle_minus_s'][metric])} |")
    lines += ['', 'Target-attribute errors retain the canonical evaluator units. Different attribute units '
        'are not pooled. Smaller is better; these are raw errors, not the normalized B1 target guard.', '',
        '| Attribute | Sources | X | S | O | O−S [95% CI] |', '|---|---:|---:|---:|---:|---|']
    for attr, values in groups[0]['attribute_errors'].items():
        means = ' | '.join(f"{values['means'][b]:.6g}" for b in ('X', 'S', 'O'))
        lines.append(f"| {attr} | {values['oracle_minus_s']['sources']} | {means} | {interval(values['oracle_minus_s'])} |")
    lines += ['', 'Pre-clamp oracle diagnostics (the scored export is always clamped PCM16):', '',
        '| Group | Maximum peak | Mean out-of-range fraction | Sources with out-of-range samples |', '|---|---:|---:|---:|']
    for group in groups:
        c = group['clipping']['O']
        lines.append(f"| {group['name']} | {c['maximum_preclamp_peak']:.6f} | {c['mean_out_of_range_fraction']:.8f} | {c['samples_with_out_of_range']} |")
    lines += ['', 'Interpretation must remain restricted to known reversible EQ on these 21 validation sources. '
        'A positive result establishes headroom when the true filter is supplied; it does not demonstrate '
        'blind parameter estimation or recovery of volume, compression, stereo collapse, reverb, clipping, '
        'or multi-effect chains. Per-label groups are small. The missing-normalization flags describe '
        'the forward generator and never select parameters or omit a score.', '',
        'The same canonical CPU scalar/PQ runtime is used for X, S and O. Exact cached X/S scalar/PQ '
        'receipts are reused after identity checks; MR-STFT/LSD are measured on the same PCM support. '
        'The independent baseline entry-point repeat passed. The original external audit discrepancies '
        '(139 KL and 4 PQ mismatches) and 387 test lag flags remain disclosed under the approved '
        'protocol amendment; the audio timing and success criteria are unchanged.', '',
        f"Execution calls: {json.dumps(summary['calls'], sort_keys=True)}. No CLAP/FAD, training, new GPU hours, "
        'B1 trial or official-test score was introduced. The first dispatch failed before any metric '
        'because it used the controller environment without PyTorch; that failure is preserved. '
        'The separate diagnosed repair uses the existing pinned model environment.', '',
        'Evidence: `docs/v16/C_PARTIAL_ORACLE_PROTOCOL.md`; '
        '`outputs/v16_20261108T162135Z/c-partial-oracle-plan/`; '
        '`outputs/v16_20261108T162135Z/c-partial-oracle-runtime-repair/`; '
        '`outputs/v16_20261108T162135Z/c-partial-oracle-analysis/summary.json`. '
        'The earlier operator-only report is preserved in the analysis directory.', '']
    return '\n'.join(lines)


def main():
    root = OUT / 'c-partial-oracle-runtime-repair'
    plan = read(OUT / 'c-partial-oracle-plan/plan.json')
    execution = read(root / 'result.json')
    rows = validate_and_read(plan, execution)
    control = read(root / 'baseline-control-result.json')
    if control['status'] != 'PASS' or control['maximum_absolute_error'] > 1e-12:
        raise RuntimeError('Baseline entry-point control did not pass')
    ctx = launch('c-partial-oracle-analysis', __file__, parameters=dict(
        source_count=21, bootstrap_replicates=plan['bootstrap_replicates'],
        bootstrap_seed=plan['bootstrap_seed'], new_metrics=0, new_gpu_hours=0))
    dest = OUT / 'c-partial-oracle-analysis'; dest.mkdir()
    inputs = [artifact(OUT / 'c-partial-oracle-plan/plan.json'), artifact(root / 'result.json'),
              artifact(root / 'baseline-control-result.json'), artifact(root / 'runtime.json')]
    put(dest / 'intent.json', dict(utc=now(), parameters=ctx['parameters'], inputs=inputs))
    specifications = [('All eligible EQ', rows)]
    for attr in sorted({a for r in rows for a in r['attributes']}):
        specifications.append((attr, [r for r in rows if attr in r['attributes']]))
    for flag in (False, True):
        specifications.append(('Missing normalization: ' + ('yes' if flag else 'no'),
                               [r for r in rows if r['missing_normalization_branch'] == flag]))
    groups = [summarize_group(name, selected, plan) for name, selected in specifications]
    summary = dict(utc=now(), status='ANALYSIS_COMPLETE', groups=groups, exclusions=plan['exclusions'],
        calls=execution['calls'], inputs=inputs, control=control, samples=21, sources=21,
        claim='validation-only true-parameter partial EQ diagnostic', new_metrics=0,
        bootstrap_replicates=plan['bootstrap_replicates'], bootstrap_seed=plan['bootstrap_seed'])
    put(dest / 'summary.json', summary)
    old = DOCS / 'C_ORACLE_PILOT.md'
    with (dest / 'previous-C_ORACLE_PILOT.md').open('xb') as stream:
        stream.write(old.read_bytes())
    report = report_text(summary, plan)
    (dest / 'C_ORACLE_PILOT.md').write_text(report)
    old.write_text(report)
    put(dest / 'result.json', dict(utc=now(), status='COMPLETE', samples=21, sources=21,
        groups=len(groups), report=artifact(old), summary=artifact(dest / 'summary.json'), new_metrics=0))
    record(ctx, 'v16_c_partial_oracle_analysis', [dest / 'intent.json', dest / 'result.json',
        dest / 'summary.json', old], status='COMPLETE', split='official_val', seed=plan['bootstrap_seed'])
    print(json.dumps(dict(status='COMPLETE', all=groups[0], groups=len(groups)), allow_nan=False))


if __name__ == '__main__':
    main()
