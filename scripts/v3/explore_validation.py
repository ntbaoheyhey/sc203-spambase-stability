"""Exploratory diagnostics of fixed, existing pilot validation outputs only."""
import argparse
import csv
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from msr_lab.provenance import run_directory, sha256, write_json

LABEL = 'exploratory_only_song_ids_unverified'
SCORES = Path('results/pilot_validation/scores.csv')
MANIFEST = Path('results/pilot_validation/manifest.jsonl')
DIAG = Path('results/v2/failure-diagnostics-20261102')
SPECTRA = Path('results/v2/failure-audit/spectra.csv')
METHODS = ('mixture', 'base', 'pre', 'post', 'full')
CONTRASTS = (('full', 'base'), ('pre', 'base'), ('post', 'base'),
             ('full', 'pre'), ('full', 'post'))
SEEDS = (203, 1203, 2203)
REPEATS = 10000


def read_csv(path):
    with Path(path).open() as stream:
        return list(csv.DictReader(stream))


def write_csv(path, rows):
    with Path(path).open('x', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def validate(rows, manifest):
    """Reject leakage, duplicate cells, missing methods, and nonfinite metrics."""
    if any(r['split'] != 'validation' for r in rows + manifest):
        raise ValueError('Only validation rows are permitted')
    clips = {r['clip_id'] for r in manifest}
    if len(clips) != 12 or len(manifest) != 12:
        raise ValueError('Expected the fixed twelve validation clips')
    lookup = {(r['clip_id'], r['method']): r for r in rows}
    expected = {(c, m) for c in clips for m in METHODS}
    if len(lookup) != len(rows) or set(lookup) != expected:
        raise ValueError('Incomplete or duplicate validation cells')
    for r in rows:
        if r['active'] != 'True' or not all(np.isfinite(float(r[k])) for k in
                ('si_sdr_db', 'snr_db', 'lsd_db', 'output_peak', 'target_rms')):
            raise ValueError('Inactive or nonfinite validation cell')
        source = next(m for m in manifest if m['clip_id'] == r['clip_id'])
        for key in ('condition', 'group_id', 'target_sha256', 'mixture_sha256'):
            if r[key] != source[key]:
                raise ValueError('Manifest mismatch: ' + key)
    return lookup


def resample(values, groups, seed):
    """Equal-unit means; source-clip groups are explicitly unverified proxies."""
    units = sorted(set(groups))
    means = np.array([np.mean([x for x, g in zip(values, groups) if g == u]) for u in units])
    rng = np.random.default_rng(seed)
    boot = means[rng.integers(len(means), size=(REPEATS, len(means)))].mean(axis=1)
    low, high = np.quantile(boot, [.025, .975])
    return dict(n_units=len(units), mean_delta_db=float(means.mean()),
                ci_low_db=float(low), ci_high_db=float(high),
                fraction_bootstrap_means_above_zero=float(np.mean(boot > 0)))


def leave_out(values, labels):
    values = np.asarray(values, dtype=float)
    overall = float(values.mean())
    return [dict(omitted_clip=label, n_remaining=len(values)-1,
                 mean_delta_db=float(np.delete(values, i).mean()),
                 shift_from_all_db=float(np.delete(values, i).mean()-overall))
            for i, label in enumerate(labels)]


def sensitivity(rows, out):
    summaries, loo, seeds, spreads = [], [], [], []
    for contrast in dict.fromkeys(r['contrast'] for r in rows):
        for condition in ('ALL', 'DT0', 'DT4', 'DT6'):
            selected = [r for r in rows if r['contrast'] == contrast and
                        (condition == 'ALL' or r['condition'] == condition)]
            values = [r['delta_si_sdr_db'] for r in selected]
            labels = [r['clip_id'] for r in selected]
            common = dict(analysis=LABEL, contrast=contrast, condition=condition)
            summaries.append(dict(**common, n_clips=len(values), mean_delta_db=float(np.mean(values)),
                                  median_delta_db=float(np.median(values)), negative_clips=sum(v < 0 for v in values),
                                  below_minus3_clips=sum(v < -3 for v in values)))
            loo.extend(dict(**common, **r) for r in leave_out(values, labels))
            for unit in ('clip_label', 'unverified_source_clip_proxy'):
                groups = labels if unit == 'clip_label' else [r['proxy_group'] for r in selected]
                local = [dict(**common, resampling_unit=unit, seed=seed, repeats=REPEATS,
                              interval='descriptive_percentile_95_not_confirmatory',
                              **resample(values, groups, seed)) for seed in SEEDS]
                seeds.extend(local)
                spreads.append(dict(**common, resampling_unit=unit,
                    ci_low_range_db=float(np.ptp([r['ci_low_db'] for r in local])),
                    ci_high_range_db=float(np.ptp([r['ci_high_db'] for r in local])),
                    seed_interpretation='Monte_Carlo_only_not_independent_inference'))
    for name, data in [('summary.csv', summaries), ('leave_one_clip_out.csv', loo),
                       ('seed_sensitivity.csv', seeds), ('seed_endpoint_spread.csv', spreads)]:
        write_csv(out/name, data)
    primary = [r for r in loo if r['contrast'] == 'full-base' and r['condition'] == 'ALL']
    fig, ax = plt.subplots(figsize=(9, 5), layout='constrained')
    ax.barh([r['omitted_clip'] for r in primary], [r['mean_delta_db'] for r in primary])
    ax.axvline(0, color='black', linewidth=.8)
    ax.set(title='Exploratory: full-base after leaving out one validation clip',
           xlabel='Mean paired SI-SDR change (dB); unverified clip identities', ylabel='Omitted clip label')
    fig.savefig(out/'leave_one_clip_out.png', dpi=140)
    plt.close(fig)
    return summaries, primary


def case_features(clip, rank, lookup, locations, out):
    features = []
    for method in METHODS:
        row = lookup[clip, method]
        features.append(dict(analysis=LABEL, clip_id=clip, method=method,
            **{key: float(row[key]) for key in ('si_sdr_db', 'snr_db', 'lsd_db', 'target_rms', 'output_peak')},
            guard_triggered=row['guard_triggered'], source_csv=str(SCORES), source_line=locations[clip, method]))
    rel = Path('cases')/clip
    write_csv(out/rel.with_suffix('.csv'), features)
    fig, axes = plt.subplots(2, 2, figsize=(9, 6), layout='constrained')
    for ax, key, title in zip(axes.flat, ('si_sdr_db', 'snr_db', 'lsd_db', 'output_peak'),
                             ('SI-SDR (dB)', 'SNR (dB)', 'Spectral distance LSD (dB)', 'Output peak amplitude')):
        ax.bar(METHODS, [r[key] for r in features], color=['#999999', '#28706a', '#53978e', '#cc9772', '#a34b37'])
        ax.set_title(title)
        ax.tick_params(axis='x', labelsize=8)
    fig.suptitle(f'Exploratory case {rank}: {clip} — recorded validation features')
    fig.savefig(out/rel.with_suffix('.png'), dpi=120)
    plt.close(fig)
    def delta(left, right, metric='si_sdr_db'):
        return float(lookup[clip, left][metric])-float(lookup[clip, right][metric])
    change = delta('full', 'base')
    classification = 'negative_delta' if change < 0 else 'nonnegative_comparison_case'
    stage = 'restoration_after_separation' if abs(delta('post', 'base')) > abs(delta('pre', 'base')) else 'restoration_before_separation'
    row = dict(analysis=LABEL, rank=rank, clip_id=clip, condition=lookup[clip, 'base']['condition'],
        classification=classification, full_minus_base_db=change, pre_minus_base_db=delta('pre', 'base'),
        post_minus_base_db=delta('post', 'base'), full_minus_pre_db=delta('full', 'pre'),
        full_minus_post_db=delta('full', 'post'), delta_snr_db=delta('full', 'base', 'snr_db'),
        delta_lsd_db=delta('full', 'base', 'lsd_db'), larger_absolute_stage_contrast=stage,
        feature_csv=rel.with_suffix('.csv').as_posix(), feature_plot=rel.with_suffix('.png').as_posix(),
        case_note=rel.with_suffix('.md').as_posix(), spectrogram_status='not_run_saved_WAVs_unavailable')
    note = (f'# Exploratory validation case: {clip}\n\n'
        f'Rank {rank} in ascending full-minus-base SI-SDR. Classification: {classification}. '
        'This is a clip label, not a verified song ID.\n\n'
        f'Full-minus-base: {change:.9f} dB. Pre-minus-base: {row["pre_minus_base_db"]:.9f} dB; '
        f'post-minus-base: {row["post_minus_base_db"]:.9f} dB; full-minus-pre: {row["full_minus_pre_db"]:.9f} dB; '
        f'full-minus-post: {row["full_minus_post_db"]:.9f} dB. The larger absolute stage contrast is {stage}; '
        'this localizes an observed difference, without establishing a causal mechanism.\n\n'
        f'SNR change: {row["delta_snr_db"]:.9f} dB; LSD change: {row["delta_lsd_db"]:.9f} dB '
        '(smaller LSD means smaller spectral distance, not demonstrated perceptual quality). '
        'SNR is relative to the vocals target, not an estimate of input noise SNR.\n\n'
        f'[Feature CSV with exact source lines]({clip}.csv); [feature plot]({clip}.png). '
        'All features reuse recorded outputs; no waveform, alignment, gain, threshold or metric was changed. '
        'New spectrograms and listening: not run; saved validation WAVs are unavailable. '
        'The target is active under the original metric. Small deltas are descriptive, not significant findings.\n')
    if clip == '215_DT0':
        note += '\nAdditional [archived spectral and projection evidence](../215_DT0_evidence.md).\n'
    (out/rel.with_suffix('.md')).write_text(note)
    return row


def spectral_evidence(out, lookup):
    spectra = read_csv(SPECTRA)
    if any(r['split'] != 'validation' or r['clip_id'] != '215_DT0' for r in spectra):
        raise ValueError('Spectral archive must contain validation 215_DT0 only')
    diagnostic, bands = read_csv(DIAG/'metrics.csv'), read_csv(DIAG/'bands.csv')
    for r in diagnostic:
        if abs(float(r['si_sdr_db'])-float(lookup['215_DT0', r['method']]['si_sdr_db'])) > 1e-6:
            raise ValueError('Archived waveform diagnostics disagree with pilot metric')
    for name, rows in [('215_DT0_spectra.csv', spectra), ('215_DT0_projection.csv', diagnostic),
                       ('215_DT0_bands.csv', bands)]:
        write_csv(out/name, [dict(analysis=LABEL, **r) for r in rows])
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), layout='constrained')
    for method in ('target', 'base', 'full'):
        rr = [r for r in spectra if r['method'] == method]
        axes[0].plot([float(r['frequency_hz']) for r in rr], [float(r['psd_dbfs_per_hz']) for r in rr], label=method)
    axes[0].set(xlabel='Frequency (Hz)', ylabel='PSD (dBFS/Hz)', title='Archived Welch spectra; common scale')
    axes[0].legend()
    for method in ('base', 'pre', 'post', 'full'):
        rr = [r for r in bands if r['method'] == method]
        axes[1].plot([f'{r["band_low_hz"]}–{r["band_high_hz"]}' for r in rr],
                     [float(r['estimate_vs_target_power_db']) for r in rr], marker='o', label=method)
    axes[1].set(xlabel='Fixed frequency band (Hz)', ylabel='Estimate/target power (dB)', title='Archived band power features')
    axes[1].tick_params(axis='x', labelsize=8)
    axes[1].legend()
    fig.suptitle('Exploratory 215_DT0: replot of existing validation spectral evidence')
    fig.savefig(out/'215_DT0_spectral_features.png', dpi=140)
    plt.close(fig)
    by_method = {r['method']: r for r in diagnostic}
    base, full = by_method['base'], by_method['full']
    changes = [dict(analysis=LABEL, feature=k, base=float(base[k]), full=float(full[k]),
                    full_minus_base=float(full[k])-float(base[k])) for k in
               ('rms_dbfs', 'projection_alpha', 'projection_energy', 'residual_energy',
                'zero_lag_correlation', 'max_abs_xcorr_lag_ms_diagnostic_only')]
    write_csv(out/'215_DT0_feature_changes.csv', changes)
    (out/'215_DT0_evidence.md').write_text(
        '# Exploratory 215_DT0 evidence\n\n'
        'Existing diagnostic CSVs are reused, not new audio measurements. Their SI-SDR values match '
        'the pilot CSV within 1e-6. Source hashes and original commands are in sources.json.\n\n'
        f'Projection energy falls from {float(base["projection_energy"]):.9f} to {float(full["projection_energy"]):.9f}; '
        f'residual energy falls from {float(base["residual_energy"]):.9f} to {float(full["residual_energy"]):.9f}. '
        f'Zero-lag correlation falls from {float(base["zero_lag_correlation"]):.9f} to {float(full["zero_lag_correlation"]):.9f}. '
        'The stronger proportional loss of target-projected energy is consistent with the SI-SDR decline '
        'despite a smaller absolute error (higher SNR). Destructive removal of target-aligned content is '
        'a hypothesis, not a demonstrated physical or perceptual mechanism.\n\n'
        '[Feature changes](215_DT0_feature_changes.csv), [projection features](215_DT0_projection.csv), '
        '[spectral features](215_DT0_spectral_features.png), [Welch bins](215_DT0_spectra.csv), '
        '[fixed bands](215_DT0_bands.csv). No lag/gain adjustment was applied. These frequency summaries '
        'are not time-frequency spectrograms. New spectrograms/listening: not run, WAVs unavailable.\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.out.parts[:2] != ('results', 'v3') or len(args.out.parts) != 3:
        parser.error('Use a fresh results/v3/<run_id> directory')
    sources = [SCORES, MANIFEST, DIAG/'metrics.csv', DIAG/'bands.csv', DIAG/'sources.csv',
               DIAG/'run.json', SPECTRA, SPECTRA.parent/'provenance.json']
    hashes = {str(p): sha256(p) for p in sources}
    command = 'PYTHONPATH=src python ' + ' '.join(sys.argv)
    with run_directory(args.out, command, seed=list(SEEDS), kind=LABEL,
                       packages=['numpy', 'scipy', 'matplotlib']) as record:
        record.update(device='cpu', new_inference=False, test_consumed=False, analysis=LABEL,
                      bootstrap_repeats=REPEATS, source_hashes=hashes,
                      script_sha256=sha256(__file__), spectrograms='not_run_saved_WAVs_unavailable')
        rows = read_csv(SCORES)
        manifest = [json.loads(line) for line in MANIFEST.read_text().splitlines()]
        lookup = validate(rows, manifest)
        locations = {(r['clip_id'], r['method']): n for n, r in enumerate(rows, 2)}
        clips = sorted(r['clip_id'] for r in manifest)
        deltas = []
        for left, right in CONTRASTS:
            for clip in clips:
                a, b = lookup[clip, left], lookup[clip, right]
                deltas.append(dict(analysis=LABEL, clip_id=clip, condition=a['condition'], proxy_group=a['group_id'],
                    contrast=left+'-'+right, delta_si_sdr_db=float(a['si_sdr_db'])-float(b['si_sdr_db']),
                    source_csv=str(SCORES), left_source_line=locations[clip, left], right_source_line=locations[clip, right]))
        write_csv(args.out/'paired_deltas.csv', deltas)
        summaries, primary_loo = sensitivity(deltas, args.out)
        primary = next(r for r in summaries if r['contrast'] == 'full-base' and r['condition'] == 'ALL')
        ranked = sorted(clips, key=lambda c: (float(lookup[c, 'full']['si_sdr_db'])-float(lookup[c, 'base']['si_sdr_db']), c))
        (args.out/'cases').mkdir()
        failures = [case_features(c, i, lookup, locations, args.out) for i, c in enumerate(ranked, 1)]
        write_csv(args.out/'failure_cases.csv', failures)
        spectral_evidence(args.out, lookup)
        write_json(args.out/'sources.json', dict(analysis=LABEL, source_sha256=hashes,
            spectrum_provenance=json.loads((SPECTRA.parent/'provenance.json').read_text()),
            diagnostic_run=json.loads((DIAG/'run.json').read_text()),
            audio_used=False, note='Legacy commands were not rerun; only their saved validation CSVs were read.'))
        absent = [str(Path('results/pilot_validation/audio')/c/(m+'.wav')) for c in clips for m in ('target', 'base', 'full')
                  if not (Path('results/pilot_validation/audio')/c/(m+'.wav')).exists()]
        write_json(args.out/'audio_availability.json', dict(analysis=LABEL, missing_expected_paths=absent,
            new_spectrograms='not run', feature_evidence='recorded scalar features for all clips; archived spectrum for 215_DT0'))
        lines = ['# Exploratory validation sensitivity and failure review', '',
            '**Exploratory only.** Existing fixed pilot validation outputs; clip labels and source-clip proxy groups '
            'are not verified songs. No confirmatory claim, tuning, gate selection, new inference or test audio.', '',
            'Five fixed standard-branch contrasts are reported for ALL, DT0, DT4 and DT6. '
            'Leave-one-clip-out recomputes the unweighted remaining-clip mean. The two bootstrap units are individual '
            'clip labels and existing unverified source-clip proxy groups, with equal weight per unit. '
            'Repeated conditions are dependent; neither bootstrap establishes independent-song uncertainty. '
            'Seeds 203/1203/2203 use 10,000 resamples each. Percentile intervals and bootstrap fractions '
            'are descriptive; no p-values or inference-seed replication is claimed.', '',
            f'Full-minus-base mean: {primary["mean_delta_db"]:.9f} dB. '
            f'Leave-one-clip-out mean range: {min(r["mean_delta_db"] for r in primary_loo):.9f} to '
            f'{max(r["mean_delta_db"] for r in primary_loo):.9f} dB. '
            f'Negative cases: {primary["negative_clips"]}/{len(clips)}; below -3 dB: {primary["below_minus3_clips"]}. '
            'There are fewer than ten negative full-minus-base cases. All twelve cases are included below in ascending '
            'delta order, with four nonnegative comparisons explicitly labelled; no extra failures were invented.', '',
            '[Summary CSV](summary.csv), [all paired deltas and source rows](paired_deltas.csv), '
            '[leave-one-clip-out CSV](leave_one_clip_out.csv), [seed sensitivity](seed_sensitivity.csv), '
            '[seed endpoint ranges](seed_endpoint_spread.csv), [failure table](failure_cases.csv).', '',
            '| Rank | Clip label | Full-base dB | Classification | Evidence |', '|---|---|---:|---|---|']
        lines += [f'| {r["rank"]} | {r["clip_id"]} | {r["full_minus_base_db"]:.9f} | {r["classification"]} | '
                  f'[case]({r["case_note"]}) / [CSV]({r["feature_csv"]}) / [plot]({r["feature_plot"]}) |' for r in failures]
        lines += ['', 'The plots show recorded features, not new spectrograms. Saved WAVs were unavailable in this checkout '
                  'and the checked local pilot locations. New audio feature extraction and listening were not run. '
                  '[215_DT0](215_DT0_evidence.md) also has existing Welch spectra and fixed-band/projection diagnostics. '
                  'These are descriptive evidence; causal and perceptual mechanisms remain untested.', '',
                  'Reproduce with the command in run.json and a fresh output directory. All source inputs are hashed. '
                  'Runtime is measured by a monotonic clock; the folder name is only an identifier.']
        (args.out/'REPORT.md').write_text('\n'.join(lines)+'\n')
        assert hashes == {str(p): sha256(p) for p in sources}, 'Source files changed'
        record.update(n_validation_clips=len(clips), negative_cases=primary['negative_clips'],
                      failure_review_cases=len(failures), n_verified_songs=None, input_hashes_unchanged=True,
                      paths=[str(args.out)] + [str(p) for p in sources])
        print(json.dumps(primary))
    print(args.out)


if __name__ == '__main__':
    main()
