"""Source-balanced descriptions of existing diagnostics, without audio changes."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import time


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main(spec):
    assert (Path('/') / 'kaggle/input').is_dir(), 'Statistics execute on Kaggle only'
    import numpy as np
    started = time.monotonic()
    pin = spec['diagnostic_result']
    matches = [p for p in (Path('/') / 'kaggle/input').rglob(pin['path'])
               if p.is_file() and sha(p.read_bytes()) == pin['sha256']]
    assert len(matches) == 1
    result = json.loads(matches[0].read_text())
    assert result['status'] == 'COMPLETE' and not result['failures']
    for key in ['request_sha256', 'split_lock_sha256']:
        assert result[key] == spec[key]
    assert result['waveform_alignment_or_gain_applied'] is False
    assert result['model_calls'] == result['scorer_calls'] == 0
    assert result['controls']['status'] == 'PASS'
    items = {item['row_id']: item for item in spec['items']}
    indexed = {}
    for row in result['rows']:
        item = items[row['row_id']]
        key = row['row_id'], row['arm']; assert key not in indexed
        assert row['source_id'] == item['source_id']
        assert row['audio_pin'] == item['arms'][row['arm']]
        assert row['reference_record'] == item['reference_record']
        assert row['pcm_float32_sha256'] == row['audio_pin']['pcm_float32_sha256']
        assert row['support'] == [0, 1320960]
        assert not row['diagnostics']['gain_fit'] and not row['diagnostics']['alignment_applied']
        assert not row['diagnostics']['lag']['alignment_applied']
        indexed[key] = row
    assert indexed.keys() == {(item, arm) for item in items for arm in spec['arms']}
    definitions = dict(peak='absolute PCM amplitude', rms_ratio_to_C='linear RMS ratio; no gain fitted',
                       lag_samples='signed native samples; positive means candidate delay',
                       absolute_lag_samples='absolute native sample delay',
                       correlation_at_peak='signed normalized peak correlation',
                       full_scale_fraction='fraction of samples with absolute amplitude >=1',
                       out_of_range_fraction='fraction of samples with absolute amplitude >1')

    def value(row, metric):
        diagnostic = row['diagnostics']
        if metric in ['lag_samples', 'absolute_lag_samples', 'correlation_at_peak']:
            v = diagnostic['lag'].get('lag_samples' if metric == 'absolute_lag_samples' else metric)
        else:
            v = diagnostic.get(metric)
        if v is None or isinstance(v, bool) or not np.isfinite(v):
            return None
        return abs(float(v)) if metric == 'absolute_lag_samples' else float(v)

    strata = [('all', 'all')] + [('group', group) for group in spec['groups']]
    source_ids = sorted({item['source_id'] for item in items.values()})
    strata += [('source', source) for source in source_ids]
    tables, source_rows, cache = [], [], {}
    for kind, label in strata:
        selected = [item for item in items.values() if kind == 'all' or
                    (label in item['groups'] if kind == 'group' else item['source_id'] == label)]
        for arm in spec['arms']:
            for metric in definitions:
                grouped, missing = defaultdict(list), []
                for item in selected:
                    v = value(indexed[(item['row_id'], arm)], metric)
                    if v is None:
                        missing.append(item['row_id'])
                    else:
                        grouped[item['source_id']].append((item['row_id'], v))
                sources = tuple(sorted(grouped))
                vector = np.asarray([np.mean([v for _, v in grouped[source]]) for source in sources], dtype=np.float64)
                row = dict(arm=arm, metric=metric, stratum_kind=kind, stratum=label,
                           n_sources=len(sources), n_pairs=sum(map(len, grouped.values())),
                           eligible_pairs=len(selected), source_ids=list(sources), missing=missing,
                           mean=float(vector.mean()) if sources else None, ci95=None,
                           status='POINT_ONLY_ONE_SOURCE' if sources else 'NO_VALID_SOURCES',
                           undefined_bootstrap_draws=None)
                for source, mean in zip(sources, vector):
                    source_rows.append(dict(arm=arm, metric=metric, stratum_kind=kind, stratum=label,
                                            source_id=source, mean=float(mean),
                                            variant_ids=[variant for variant, _ in grouped[source]]))
                if len(sources) >= 2:
                    if sources not in cache:
                        cache[sources] = np.random.default_rng(spec['seed']).integers(
                            0, len(sources), size=(spec['bootstrap_draws'], len(sources)))
                    draws = vector[cache[sources]].mean(axis=1)
                    assert np.isfinite(draws).all()
                    row.update(status='EXPLORATORY_SOURCE_BOOTSTRAP', ci95=np.quantile(draws, [.025, .975]).tolist(),
                               undefined_bootstrap_draws=0)
                tables.append(row)
    flagged, extremes = [], []
    for row in result['rows']:
        diagnostic = row['diagnostics']; lag = diagnostic['lag']
        reasons = [flag for flag in ['weak_peak', 'peak_at_search_boundary', 'polarity_inverted_peak'] if lag.get(flag)]
        if diagnostic['out_of_range_fraction'] > 0:
            reasons.append('out_of_range_samples_present')
        if reasons:
            flagged.append(dict(row_id=row['row_id'], source_id=row['source_id'], arm=row['arm'], reasons=reasons,
                                diagnostics=diagnostic))
    for arm in spec['arms']:
        candidates = [row for row in result['rows'] if row['arm'] == arm]
        for metric in ['absolute_lag_samples', 'rms_ratio_to_C']:
            candidates_valid = [row for row in candidates if value(row, metric) is not None]
            rank = lambda row: value(row, metric) if metric == 'absolute_lag_samples' else abs(value(row, metric) - 1)
            for row in sorted(candidates_valid, key=lambda r: (-rank(r), r['row_id']))[:5]:
                extremes.append(dict(arm=arm, ranking=metric, row_id=row['row_id'], source_id=row['source_id'],
                                     value=value(row, metric), ranking_value=rank(row), diagnostics=row['diagnostics']))
    out = Path('c3-v33-wave-diagnostic-summary'); out.mkdir(exist_ok=False)
    summary = dict(status='COMPLETE', diagnostic_result=pin, request_sha256=spec['request_sha256'],
                   split_lock_sha256=spec['split_lock_sha256'], source_hashes=spec['source_hashes'],
                   tables=tables, source_rows=source_rows, original_rows=result['rows'],
                   flagged_rows=flagged, extremes=extremes, metric_definitions=definitions,
                   seed=spec['seed'], bootstrap_draws=spec['bootstrap_draws'], n_rows=len(indexed),
                   n_sources=len(source_ids), arms=spec['arms'],
                   estimator='Mean variants within source, then equal source mean; shared source draws',
                   outlier_policy='Retain all observations; existing diagnostic flags and five largest absolute lags/RMS deviations per arm are descriptive only',
                   gain_fit=False, alignment_applied=False, audio_reads=0, model_calls=0, scorer_calls=0,
                   gate_eligible=False, selection_performed=False,
                   warning='n4 exploratory; pointwise intervals; no waveform correction, exclusion, perceptual label or method selection',
                   wall_s=time.monotonic() - started)
    (out / 'result.json').write_text(json.dumps(summary, indent=2, allow_nan=False) + '\n')
