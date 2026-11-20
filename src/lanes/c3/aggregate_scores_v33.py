"""Source-balanced exploratory curves from unchanged independent score rows."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import time


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main(spec):
    inputs = Path('/') / 'kaggle/input'
    assert inputs.is_dir(), 'Statistical calculations stay on Kaggle'
    import numpy as np
    started = time.monotonic()
    for path, digest in spec['source_hashes'].items():
        assert sha(path) == digest
    cohort = 'score_results' in spec
    origins = None
    if cohort:
        from src.lanes.c3.score_cohort_v33 import load_cohort
        scored, origins = load_cohort(spec, inputs)
    else:
        hits = [p for p in inputs.rglob(spec['score_result']['path']) if sha(p) == spec['score_result']['sha256']]
        assert len(hits) == 1
        scored = json.loads(hits[0].read_text())
    assert scored['status'] == 'COMPLETE' and not scored['failures'] and scored['gate_eligible'] is False
    assert scored['split_lock_sha256'] == spec['split_lock_sha256']
    rows = scored['rows']
    serialized = ''.join(json.dumps(row, allow_nan=False) + '\n' for row in rows).encode()
    assert hashlib.sha256(serialized).hexdigest() == scored['rows_sha256']
    indexed = {(row['row_id'], row['arm']): row for row in rows}
    assert len(indexed) == len(rows)
    assert set(scored['candidate_arms']) == set(spec['arms'])
    assert all(row['split'] == 'DEV_FIT' and row['api_version'] == 'c3-v33-devfit-v1.1' for row in rows)
    baseline = [row for row in rows if row['arm'] == 'S']
    assert baseline
    metric_defs = {
        'mel_ssim': dict(unit='raw unitless Mel-SSIM', direction='higher'),
        'mmsnr': dict(unit='dB official MSR multi-mel SNR', direction='higher'),
        'lsd': dict(unit='dB C3 LSD stereo 2048', direction='lower'),
        'kl': dict(unit='raw C1 KL', direction='lower'),
        'kl_x1000': dict(unit='C1 KL times 1000; diagnostic rescaling', direction='lower'),
    }
    type_fields = {}
    for name in spec['strata']['type']:
        if name in {'xband', 'mic'}:
            fields = ['cosine_abs_error_after', 'euclidean_abs_error_after']
        elif name in {'small', 'big', 'mix', 'real'}:
            fields = ['rt60_abs_error_after', 'msd_abs_error_after']
        else:
            fields = ['abs_error_after']
        type_fields[name] = fields
        for field in fields:
            metric_defs['attribute:' + name + ':' + field] = dict(
                unit='Original SonicMaster attribute field; no rescaling', direction='lower',
                type=name, field=field, role='Attribute endpoint/diagnostic; gate NI primacy not assigned here')

    def value(row, metric):
        if metric in {'mel_ssim', 'kl', 'kl_x1000'}:
            v = row.get(metric)
        elif metric in {'mmsnr', 'lsd'}:
            item = row.get(metric) or {}
            v = item.get('value') if item.get('status', 'VALID') == 'VALID' else None
        else:
            _, kind, field = metric.split(':')
            item = ((row.get('attributes') or {}).get('metrics') or {}).get(kind) or {}
            v = (item.get('values') or {}).get(field)
        return float(v) if v is not None and not isinstance(v, bool) and np.isfinite(v) else None

    def source_average(pairs):
        sources = sorted(pairs)
        matrix = np.array([[np.mean([pair[col] for pair in pairs[source]]) for col in range(3)]
                           for source in sources], dtype=np.float64).reshape(len(sources), 3)
        return sources, matrix

    # These controls protect source weighting and paired subtraction in the actual summaries.
    _, control = source_average({'one': [(1.0, 0.0, 1.0)] * 7, 'two': [(3.0, 2.0, 1.0)]})
    assert np.array_equal(control.mean(axis=0), [2.0, 1.0, 1.0])
    draw_cache, summaries, source_rows = {}, [], []
    strata = [('all', 'all')] + [(kind, name) for kind, names in spec['strata'].items() for name in names]
    for kind, label in strata:
        eligible = [row for row in baseline if kind == 'all' or
                    (label in row['groups'] if kind == 'group' else label in row['types'] if kind == 'type'
                     else row['vocal_label'] == label)]
        metrics = ['mel_ssim', 'mmsnr', 'lsd', 'kl', 'kl_x1000']
        if kind == 'type':
            metrics += ['attribute:' + label + ':' + field for field in type_fields[label]]
        for arm in spec['arms']:
            for metric in metrics:
                pairs, variants, missing = defaultdict(list), defaultdict(list), []
                for ref in eligible:
                    candidate = indexed[(ref['row_id'], arm)]
                    for field in ['source_id', 'types', 'groups', 'vocal_label', 'reference_record',
                                  'source_hashes', 'split_lock_sha256', 'request_sha256', 'scorer_binding']:
                        assert ref[field] == candidate[field], 'Unpaired metadata: ' + field
                    for role in ['C', 'X', 'S']:
                        assert ref['audio_pins'][role] == candidate['audio_pins'][role]
                    a, b = value(candidate, metric), value(ref, metric)
                    if a is None or b is None:
                        missing.append(dict(row_id=ref['row_id'], candidate_defined=a is not None,
                                            baseline_defined=b is not None))
                        continue
                    pairs[ref['source_id']].append((a, b, a - b))
                    variants[ref['source_id']].append(ref['row_id'])
                sources, matrix = source_average(pairs)
                entry = dict(arm=arm, alpha=spec['arms'][arm], metric=metric, stratum_kind=kind, stratum=label,
                             eligible_sources=len({r['source_id'] for r in eligible}), eligible_variants=len(eligible),
                             n_sources=len(sources), n_variants=sum(map(len, variants.values())),
                             source_ids=sources, missing=missing, mean=None, baseline_mean=None, paired_delta=None,
                             mean_ci95=None, baseline_mean_ci95=None, paired_delta_ci95=None,
                             undefined_bootstrap_draws=None)
                for source, vector in zip(sources, matrix):
                    source_rows.append(dict(arm=arm, metric=metric, stratum_kind=kind, stratum=label,
                                            source_id=source, variant_ids=variants[source],
                                            mean=float(vector[0]), baseline_mean=float(vector[1]),
                                            paired_delta=float(vector[2])))
                if sources:
                    entry.update(zip(['mean', 'baseline_mean', 'paired_delta'], map(float, matrix.mean(axis=0))))
                if len(sources) >= 2:
                    key = tuple(sources)
                    if key not in draw_cache:
                        draw_cache[key] = np.random.default_rng(spec['seed']).integers(
                            0, len(sources), size=(spec['bootstrap_draws'], len(sources)))
                    draws = matrix[draw_cache[key]].mean(axis=1)
                    assert np.isfinite(draws).all(), 'Do not discard undefined bootstrap draws'
                    cis = np.quantile(draws, [0.025, 0.975], axis=0)
                    entry.update(status='EXPLORATORY_SOURCE_BOOTSTRAP', mean_ci95=cis[:, 0].tolist(),
                                 baseline_mean_ci95=cis[:, 1].tolist(), paired_delta_ci95=cis[:, 2].tolist(),
                                 undefined_bootstrap_draws=0)
                else:
                    entry['status'] = 'POINT_ONLY_ONE_SOURCE' if sources else 'NO_VALID_SOURCE_PAIRS'
                if arm == 'S' and sources:
                    assert entry['paired_delta'] == 0
                    assert entry['paired_delta_ci95'] in (None, [0.0, 0.0])
                summaries.append(entry)
    output = Path('c3-v33-score-summary'); output.mkdir(exist_ok=False)
    result = dict(status='COMPLETE', campaign='v33', task='D.7', profile=scored['profile'],
                  score_result=spec.get('score_result'), input_rows_sha256=scored['rows_sha256'],
                  split_lock_sha256=spec['split_lock_sha256'], source_hashes=spec['source_hashes'],
                  requested_harness_commit=spec['requested_harness_commit'], arms=spec['arms'],
                  metric_definitions=metric_defs, tables=summaries, source_rows=source_rows,
                  seed=spec['seed'], bootstrap_draws=spec['bootstrap_draws'],
                  estimator='Equal eligible paired variant mean within each source, then equal source mean',
                  resampling='Same source-index draw for all arms/endpoints with identical eligible source membership',
                  contrast='candidate minus S; negative is improvement for lower-is-better endpoints',
                  missingness='Pairwise finite candidate/S on identical variants; no imputation; full missing lists retained',
                  small_n_warning='Four-source bootstrap is exploratory and may be poorly calibrated',
                  selection_performed=False, pareto_claim=False, gate_eligible=False, protected_data_used=False,
                  controls=dict(source_balance=True, baseline_self_difference=True, undefined_draws_not_discarded=True),
                  missing_full_endpoints=['PQ', 'CE', 'CU', 'PC', 'ViSQOL', 'vocal supplement', 'whole-functional FAD'],
                  wall_s=time.monotonic() - started)
    if cohort:
        from src.lanes.c3.score_cohort_v33 import write_partitions
        result.update(score_results=spec['score_results'], cohort='DEV_FIT196_offset28',
                      n_sources=28, n_pairs=196, bound_score_rows=2352,
                      numerical_source_hashes=spec['numerical_source_hashes'],
                      small_n_warning='Pointwise exploratory source bootstrap; strata can have few sources',
                      source_draw_plans=[dict(source_ids=list(key), draws=spec['bootstrap_draws'],
                                              indices_i64_sha256=hashlib.sha256(value.astype('<i8').tobytes()).hexdigest())
                                         for key, value in draw_cache.items()])
        write_partitions(output, result, origins)
    (output / 'result.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
    print(json.dumps(dict(status='COMPLETE', tables=len(summaries), source_rows=len(source_rows))), flush=True)
