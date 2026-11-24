"""Paired source bootstrap with original per-arm score provenance retained."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import time


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def compare_common_pin(observed, canonical):
    # Latent exports and staged waveforms use different locators for identical
    # C/X bytes. Preserve both original pins; compare content and geometry.
    for field in ['sha256', 'pcm_float32_sha256']:
        assert observed[field] == canonical[field], 'Canonical C/X content mismatch: ' + field
    geometry = dict(frames=1323000, channels=2, sample_rate=44100,
                    scoring_support=[0, 1320960], subtype='PCM_16')
    for field, expected in geometry.items():
        for pin in [observed, canonical]:
            if field in pin:
                assert pin[field] == expected, 'Canonical C/X geometry mismatch: ' + field
    differences = {field: dict(observed=observed.get(field), canonical=canonical.get(field))
                   for field in observed.keys() | canonical.keys() if observed.get(field) != canonical.get(field)}
    assert set(differences) <= {'path'} | set(geometry), 'Unexpected C/X pin difference'
    return differences


def load_bound(pin, spec, canonical, inputs=None):
    inputs = Path('/') / 'kaggle/input' if inputs is None else Path(inputs)
    paths = [p for p in inputs.rglob(pin['path']) if p.is_file() and sha(p.read_bytes()) == pin['sha256']]
    assert len(paths) == 1
    result = json.loads(paths[0].read_text())
    assert result['status'] == 'COMPLETE' and not result['failures']
    assert result['profile'] == 'fast' and result['gate_eligible'] is False
    assert result['split_lock_sha256'] == spec['split_lock_sha256']
    serial = ''.join(json.dumps(row, allow_nan=False) + '\n' for row in result['rows']).encode()
    assert sha(serial) == result['rows_sha256'] == pin['rows_sha256']
    assert result['request_sha256'] == pin['request_sha256']
    assert result['candidate_arms'] == pin['candidate_arms']
    row_ids = set(pin['audio_pins_by_row'])
    assert row_ids and row_ids <= canonical.keys(), 'Shard outside canonical cohort'
    expected = {(row_id, arm) for row_id in row_ids for arm in pin['candidate_arms']}
    actual = {(row['row_id'], row['arm']) for row in result['rows']}
    assert len(actual) == len(result['rows']) and actual == expected
    assert result['n_score_rows'] == result['n_score_rows_requested'] == len(expected)
    for row in result['rows']:
        item = canonical[row['row_id']]
        for field in ['source_id', 'row_id', 'split', 'types', 'groups', 'vocal_label', 'reference_record']:
            assert row[field] == item[field], field
        assert row['api_version'] == 'c3-v33-devfit-v1.1' and row['profile'] == 'fast'
        assert row['alignment'] == 'raw' and row['gain_fit'] is False and row['gate_eligible'] is False
        assert row['score_support'] == [0, 1320960] and row['sample_rate'] == 44100
        assert row['request_sha256'] == pin['request_sha256']
        assert row['split_lock_sha256'] == spec['split_lock_sha256']
        assert row['source_hashes'] == spec['numerical_source_hashes']
        assert row['scorer_binding'] in pin['scorer_bindings']
        assert row['audio_pins'] == pin['audio_pins_by_row'][row['row_id']]
        for arm in ['C', 'X']:
            compare_common_pin(row['audio_pins'][arm], item['arms'][arm])
        if row['arm'] in spec['arms']:
            assert row['audio_pins'][row['arm']] == item['arms'][row['arm']]
    return result


def main(spec):
    assert (Path('/') / 'kaggle/input').is_dir(), 'Statistics execute on Kaggle only'
    import numpy as np
    started = time.monotonic()
    for path, digest in spec['source_hashes'].items():
        assert sha(Path(path).read_bytes()) == digest
    canonical = {item['row_id']: item for item in spec['canonical_items']}
    assert len(canonical) == len(spec['canonical_items'])
    indexed, provenance, bindings = {}, [], {}
    for pin in spec['score_results']:
        result = load_bound(pin, spec, canonical)
        for row in result['rows']:
            key = (row['row_id'], row['arm'])
            assert key not in indexed
            indexed[key] = row
            binding_sha = sha(json.dumps(row['scorer_binding'], sort_keys=True).encode())
            bindings[binding_sha] = row['scorer_binding']
            provenance.append(dict(row_id=row['row_id'], source_id=row['source_id'], arm=row['arm'],
                                   input_job=pin['job'], input_result_sha256=pin['sha256'],
                                   original_request_sha256=row['request_sha256'], scorer_binding_sha256=binding_sha,
                                   original_scorer_binding=row['scorer_binding'],
                                   original_source_hashes=row['source_hashes'],
                                   candidate_audio_pin=row['audio_pins'][row['arm']]))
    expected = {(row_id, arm) for row_id in canonical for arm in spec['arms']}
    assert indexed.keys() == expected
    baseline = load_bound(spec['cohort_baseline'], spec, canonical)
    assert len(baseline['rows']) == spec['cohort_baseline']['expected_rows'] == 336
    assert {row['scorer_binding'] for row in baseline['rows']} == {
        row['scorer_binding'] for row in indexed.values()}
    for row in baseline['rows']:
        assert row['audio_pins']['S']['frames'] == 1323000
        assert row['audio_pins']['S']['scoring_support'] == [0, 1320960]
    cohort_pin_differences = []
    for row in baseline['rows']:
        if row['arm'] != 'S':
            continue
        for arm in ['C', 'X']:
            observed, expected_pin = row['audio_pins'][arm], canonical[row['row_id']]['arms'][arm]
            cohort_pin_differences.append(dict(row_id=row['row_id'], arm=arm,
                observed_pin=observed, canonical_pin=expected_pin,
                differences=compare_common_pin(observed, expected_pin),
                file_sha256_and_pcm_identical=True, provenance_rewritten=False))
    # This only proves the same cohort/support/C-X pins, not baseline efficacy.
    metrics = ['mel_ssim', 'mmsnr', 'lsd', 'kl', 'kl_x1000']
    definitions = dict(mel_ssim=dict(unit='unitless', direction='higher'),
                       mmsnr=dict(unit='dB MSR multi-mel SNR', direction='higher'),
                       lsd=dict(unit='dB C3 LSD', direction='lower'), kl=dict(unit='raw KL', direction='lower'),
                       kl_x1000=dict(unit='KL times1000 diagnostic', direction='lower'))
    type_fields = {}
    for kind in spec['strata']['type']:
        fields = (['cosine_abs_error_after', 'euclidean_abs_error_after'] if kind in {'xband', 'mic'}
                  else ['rt60_abs_error_after', 'msd_abs_error_after'] if kind in {'small', 'big', 'mix', 'real'}
                  else ['abs_error_after'])
        type_fields[kind] = fields
        for field in fields:
            definitions['attribute:' + kind + ':' + field] = dict(unit='Original SonicMaster field', direction='lower')

    def value(row, metric):
        if metric in {'mel_ssim', 'kl', 'kl_x1000'}:
            v = row.get(metric)
        elif metric in {'mmsnr', 'lsd'}:
            entry = row.get(metric) or {}
            v = entry.get('value') if entry.get('status', 'VALID') == 'VALID' else None
        else:
            _, kind, field = metric.split(':')
            entry = ((row.get('attributes') or {}).get('metrics') or {}).get(kind) or {}
            v = (entry.get('values') or {}).get(field)
        return float(v) if v is not None and not isinstance(v, bool) and np.isfinite(v) else None

    def average(pairs):
        sources = sorted(pairs)
        vectors = np.array([[np.mean([row[col] for row in pairs[source]]) for col in range(3)]
                            for source in sources], dtype=np.float64).reshape(len(sources), 3)
        return sources, vectors

    _, control = average({'one': [(1., 0., 1.)] * 7, 'two': [(3., 2., 1.)]})
    assert np.array_equal(control.mean(axis=0), [2., 1., 1.])
    summaries, source_rows, draw_cache = [], [], {}
    strata = [('all', 'all')] + [(kind, label) for kind, labels in spec['strata'].items() for label in labels]
    for kind, label in strata:
        eligible = [item for item in canonical.values() if kind == 'all' or
                    (label in item['groups'] if kind == 'group' else label in item['types'] if kind == 'type'
                     else item['vocal_label'] == label)]
        endpoints = metrics + (['attribute:' + label + ':' + field for field in type_fields[label]] if kind == 'type' else [])
        for contrast in spec['contrasts']:
            for metric in endpoints:
                pairs, variants, missing = defaultdict(list), defaultdict(list), []
                for item in eligible:
                    candidate = indexed[(item['row_id'], contrast['candidate'])]
                    reference = indexed[(item['row_id'], contrast['reference'])]
                    a, b = value(candidate, metric), value(reference, metric)
                    if a is None or b is None:
                        missing.append(dict(row_id=item['row_id'], candidate_defined=a is not None,
                                            reference_defined=b is not None))
                        continue
                    pairs[item['source_id']].append((a, b, a - b)); variants[item['source_id']].append(item['row_id'])
                sources, matrix = average(pairs)
                row = dict(**contrast, metric=metric, stratum_kind=kind, stratum=label,
                           eligible_sources=len({item['source_id'] for item in eligible}), eligible_variants=len(eligible),
                           n_sources=len(sources), n_variants=sum(map(len, variants.values())),
                           n_pairs=sum(map(len, variants.values())), source_ids=sources,
                           missing=missing, mean=None, reference_mean=None, paired_delta=None,
                           mean_ci95=None, reference_mean_ci95=None, paired_delta_ci95=None,
                           undefined_bootstrap_draws=None)
                for source, vector in zip(sources, matrix):
                    source_rows.append(dict(**contrast, metric=metric, stratum_kind=kind, stratum=label,
                                            source_id=source, variant_ids=variants[source], mean=float(vector[0]),
                                            reference_mean=float(vector[1]), paired_delta=float(vector[2])))
                if sources:
                    row.update(zip(['mean', 'reference_mean', 'paired_delta'], map(float, matrix.mean(axis=0))))
                if len(sources) >= 2:
                    key = tuple(sources)
                    if key not in draw_cache:
                        draw_cache[key] = np.random.default_rng(spec['seed']).integers(
                            0, len(sources), size=(spec['bootstrap_draws'], len(sources)))
                    draws = matrix[draw_cache[key]].mean(axis=1)
                    assert np.isfinite(draws).all()
                    ci = np.quantile(draws, [0.025, 0.975], axis=0)
                    row.update(status='EXPLORATORY_SOURCE_BOOTSTRAP', mean_ci95=ci[:, 0].tolist(),
                               reference_mean_ci95=ci[:, 1].tolist(), paired_delta_ci95=ci[:, 2].tolist(),
                               undefined_bootstrap_draws=0)
                else:
                    row['status'] = 'POINT_ONLY_ONE_SOURCE' if sources else 'NO_VALID_SOURCE_PAIRS'
                if contrast['candidate'] == contrast['reference'] and sources:
                    assert row['paired_delta'] == 0 and row['paired_delta_ci95'] in (None, [0., 0.])
                summaries.append(row)
    out = Path('c3-v33-paired-summary'); out.mkdir(exist_ok=False)
    result = dict(status='COMPLETE', campaign='v33', task='D.7', profile='fast', tables=summaries,
                  source_rows=source_rows, original_row_provenance=provenance, scorer_bindings=bindings,
                  score_results=spec['score_results'], cohort_baseline=spec['cohort_baseline'],
                  cohort_pin_comparison=cohort_pin_differences,
                  numerical_source_hashes=spec['numerical_source_hashes'], source_hashes=spec['source_hashes'],
                  canonical_request_sha256=spec['canonical_request_sha256'], split_lock_sha256=spec['split_lock_sha256'],
                  arms=spec['arms'], contrasts=spec['contrasts'], metric_definitions=definitions,
                  seed=spec['seed'], bootstrap_draws=spec['bootstrap_draws'],
                  estimator='Equal paired variant mean within source; equal source mean; candidate minus named reference',
                  resampling='Shared source draws for identical source membership across contrasts and endpoints',
                  missingness='Pairwise finite on identical variants; full missing lists; no imputation',
                  controls=dict(source_balance=True, oracle_self_difference=True, same_baseline_cohort=True,
                                raw_provenance_retained=True, undefined_draws_not_discarded=True),
                  missing_full_endpoints=['PQ', 'CE', 'CU', 'PC', 'ViSQOL', 'vocal supplement', 'whole-functional FAD'],
                  warning='n4 source bootstrap exploratory; pointwise intervals, not simultaneous Pareto bands',
                  gate_eligible=False, selection_performed=False, pareto_claim=False, protected_data_used=False,
                  wall_s=time.monotonic() - started)
    if spec.get('summary_kind'):
        result['summary_kind'] = spec['summary_kind']
        result['cohort_manifest'] = spec['cohort_manifest']
    (out / 'result.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
    print(json.dumps(dict(status=result['status'], tables=len(summaries), source_rows=len(source_rows))), flush=True)
