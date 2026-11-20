"""Source-paired exploratory E0 uncertainty and one-endpoint power, Kaggle only."""
import hashlib
from functools import lru_cache
import json
from pathlib import Path
import time


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(spec):
    assert (Path('/') / 'kaggle/input').is_dir(), 'Statistics run only on Kaggle'
    import numpy as np
    import scipy
    from scipy.stats import nct, norm, t
    started = time.monotonic()
    for name, digest in spec['source_hashes'].items():
        assert sha(Path(name)) == digest
    out = Path('c3-v33-e0'); out.mkdir(exist_ok=False)
    alpha_values = [0.05, 0.0125, 0.003125]
    targets = {'mel_ssim': 0.03, 'mmsnr': 0.5, 'pq': 0.05}

    def power(n, sd, effect, alpha):
        return float(nct.sf(t.ppf(1 - alpha, n - 1), n - 1, effect * np.sqrt(n) / sd))

    @lru_cache(maxsize=None)
    def needed(sd, effect, alpha):
        assert effect > 0 and 0 < alpha < 1
        if not np.isfinite(sd) or sd <= 0:
            return dict(status='DEGENERATE_SD', n=None)
        lo, hi = 2, 2
        while power(hi, sd, effect, alpha) < 0.8 and hi < 2000000:
            hi = min(2000000, hi * 2)
        if power(hi, sd, effect, alpha) < 0.8:
            return dict(status='EXCEEDS_SEARCH_LIMIT', n=None, lower_bound=hi)
        while lo < hi:
            mid = (lo + hi) // 2
            if power(mid, sd, effect, alpha) >= 0.8:
                hi = mid
            else:
                lo = mid + 1
        return dict(status='ESTIMATED', n=lo, power=power(lo, sd, effect, alpha),
                    previous_n_power=power(lo - 1, sd, effect, alpha) if lo > 2 else None,
                    normal_approximation_n=max(2, int(np.ceil(((norm.ppf(1-alpha) + norm.ppf(0.8))*sd/effect)**2))))

    # A numerical search check protects the actual planning calculation.
    check = needed(1, 0.5, 0.05)
    assert check['power'] >= 0.8 and check['previous_n_power'] < 0.8
    assert power(check['n'] + 1, 1, 0.5, 0.05) >= check['power']
    size_checks = [abs(power(n, 1, 0, alpha) - alpha) for n in [4, 30, 150] for alpha in alpha_values]
    assert max(size_checks) < 1e-10, 'Noncentral-t must recover the nominal central null size'
    tables, coverage, source_deltas = [], [], []
    draw_cache = {}

    def value(row, metric):
        if metric == 'pq':
            return (row.get('audiobox') or {}).get('PQ')
        if metric == 'mmsnr':
            obj = row.get('mmsnr') or {}
            return obj.get('value') if obj.get('status') == 'VALID' else None
        return row.get(metric)

    for pin in spec['score_results']:
        hits = [p for p in (Path('/') / 'kaggle/input').rglob(pin['path']) if p.is_file() and sha(p) == pin['sha256']]
        assert len(hits) == 1, 'Result input must be uniquely hash-bound'
        result = json.loads(hits[0].read_text())
        assert result['status'] == 'COMPLETE' and not result['failures'] and result['gate_eligible'] is False
        assert result['split_lock_sha256'] == spec['split_lock_sha256']
        rows = result['rows']
        serialized = ''.join(json.dumps(row, allow_nan=False) + '\n' for row in rows).encode()
        assert hashlib.sha256(serialized).hexdigest() == result['rows_sha256']
        indexed = {(row['row_id'], row['arm']): row for row in rows}
        assert len(indexed) == len(rows)
        assert all(row['split'] == 'DEV_FIT' and row['gate_eligible'] is False for row in rows)
        arms = {row['arm'] for row in rows}
        for candidate in ['Cv_FLOAT', 'BLEND_01', 'BLEND_02', 'M1']:
            if candidate not in arms or 'S' not in arms:
                continue
            eligible = [row for row in rows if row['arm'] == 'S']
            strata = [('all', 'all')] + [(kind, name) for kind, names in spec['strata'].items() for name in names]
            for kind, label in strata:
                subset = [r for r in eligible if kind == 'all' or
                          (label in r['groups'] if kind == 'group' else label in r['types'] if kind == 'type' else r['vocal_label'] == label)]
                for metric in targets:
                    by_source = {}; variant_ids = {}; missing = []
                    for reference in subset:
                        other = indexed.get((reference['row_id'], candidate))
                        assert other is not None
                        for field in ['source_id', 'types', 'groups', 'vocal_label', 'reference_record', 'source_hashes', 'split_lock_sha256', 'request_sha256']:
                            assert reference[field] == other[field], 'Unpaired score metadata: ' + field
                        for role in ['C', 'X', 'S']:
                            assert reference['audio_pins'][role] == other['audio_pins'][role]
                        a, b = value(reference, metric), value(other, metric)
                        if a is None or b is None or not np.isfinite([a, b]).all():
                            missing.append(reference['row_id']); continue
                        by_source.setdefault(reference['source_id'], []).append(float(b - a))
                        variant_ids.setdefault(reference['source_id'], []).append(reference['row_id'])
                    identities = sorted(by_source)
                    deltas = np.array([np.mean(by_source[source]) for source in identities], dtype=np.float64)
                    base = dict(input_job=pin['job'], input_result_sha256=pin['sha256'], profile=result['profile'],
                                contrast=candidate + '-S', metric=metric, stratum_kind=kind, stratum=label,
                                eligible_variants=len(subset), eligible_sources=len({r['source_id'] for r in subset}),
                                paired_variants=sum(map(len, by_source.values())), n_sources=len(identities),
                                missing_variants=missing, source_ids=identities)
                    coverage.append(base)
                    source_deltas.extend(dict(input_job=pin['job'], profile=result['profile'], contrast=candidate+'-S', metric=metric,
                                              stratum_kind=kind, stratum=label, source_id=source,
                                              n_variants=len(by_source[source]), variant_ids=sorted(variant_ids[source]), delta=float(delta))
                                         for source, delta in zip(identities, deltas))
                    if len(identities) < 2:
                        tables.append(dict(base, status='INSUFFICIENT_SOURCE_PAIRS',
                                           mean_delta=float(deltas[0]) if len(deltas) else None,
                                           paired_sd=None, power=[]))
                        continue
                    sd = float(np.std(deltas, ddof=1))
                    draw_key = tuple(identities)
                    if draw_key not in draw_cache:
                        draw_cache[draw_key] = np.random.default_rng(spec['seed']).integers(0, len(deltas), size=(spec['bootstrap_draws'], len(deltas)))
                    draws = deltas[draw_cache[draw_key]]
                    mean_ci = np.quantile(draws.mean(axis=1), [0.025, 0.975]).tolist()
                    sd_ci = np.quantile(draws.std(axis=1, ddof=1), [0.025, 0.975]).tolist()
                    estimates = [dict(alpha=alpha, distance_from_null=targets[metric],
                                      true_delta=0.0 if metric == 'pq' else targets[metric],
                                      null_delta=-0.05 if metric == 'pq' else 0.0,
                                      hypothesis='PQ NI true_delta=0 versus margin=-0.05' if metric == 'pq' else 'Superiority versus zero at stated true effect',
                                      **needed(sd, targets[metric], alpha),
                                      sd_ci_n=[needed(bound, targets[metric], alpha) for bound in sd_ci])
                                 for alpha in alpha_values]
                    sensitivity = [dict(alpha=alpha, sd_multiplier=multiplier,
                                        **needed(sd * multiplier, targets[metric], alpha))
                                   for alpha in alpha_values for multiplier in [0.5, 1.0, 1.5, 2.0]]
                    ni_sensitivity = [dict(alpha=alpha, true_delta=effect, null_delta=-0.05,
                                           distance_from_null=effect+0.05,
                                           **needed(sd, effect+0.05, alpha))
                                      for alpha in alpha_values for effect in [-0.04, -0.025, 0.0, 0.025]] if metric == 'pq' else []
                    tables.append(dict(base, status='EXPLORATORY_ESTIMATE', mean_delta=float(deltas.mean()), mean_ci95=mean_ci,
                                       paired_sd=sd, paired_sd_ci95=sd_ci, power=estimates,
                                       sd_sensitivity=sensitivity, ni_true_delta_sensitivity=ni_sensitivity,
                                       undefined_mean_bootstrap_draws=0, zero_sd_bootstrap_draws=int(np.sum(draws.std(axis=1, ddof=1) == 0)),
                                       warning='Small source count; bootstrap SD can be poorly calibrated. Endpoint power is not joint-GO power.'))
    covariance = []
    keys = sorted({(r['input_job'], r['profile'], r['stratum_kind'], r['stratum']) for r in coverage})
    for job, profile, kind, label in keys:
        selected = [r for r in source_deltas if (r['input_job'], r['profile'], r['stratum_kind'], r['stratum']) == (job, profile, kind, label)]
        cols = sorted({(r['contrast'], r['metric']) for r in selected})
        expected_cols = sorted({(r['contrast'], r['metric']) for r in coverage
                                if (r['input_job'], r['profile'], r['stratum_kind'], r['stratum']) == (job, profile, kind, label)})
        columns = {col: {r['source_id']: r for r in selected if (r['contrast'], r['metric']) == col} for col in cols}
        common = sorted(set.intersection(*(set(c) for c in columns.values()))) if cols else []
        paired = [source for source in common if len({tuple(columns[col][source]['variant_ids']) for col in cols}) == 1]
        entry = dict(input_job=job, profile=profile, stratum_kind=kind, stratum=label,
                     columns=[dict(contrast=c, metric=m) for c, m in cols],
                     missing_columns=[dict(contrast=c, metric=m) for c, m in expected_cols if (c, m) not in cols],
                     source_ids=paired, n_sources=len(paired),
                     excluded_variant_mismatch_sources=sorted(set(common)-set(paired)),
                     pairing='Identical source and eligible variant identities across every included column')
        if len(paired) < 2 or len(cols) < 2:
            entry.update(status='INSUFFICIENT_JOINT_PAIRS', covariance=None, correlation=None)
        else:
            matrix = np.array([[columns[col][source]['delta'] for col in cols] for source in paired])
            cov = np.cov(matrix, rowvar=False, ddof=1)
            scales = np.sqrt(np.maximum(np.diag(cov), 0))
            corr = [[float(cov[i,j]/scales[i]/scales[j]) if scales[i] > 0 and scales[j] > 0 else None
                     for j in range(len(cols))] for i in range(len(cols))]
            entry.update(status='EXPLORATORY_COVARIANCE', covariance=cov.tolist(), correlation=corr,
                         rank=int(np.linalg.matrix_rank(cov)), warning='Proxy contrasts, small source count; no IAD variance claim')
        covariance.append(entry)
    result = dict(status='COMPLETE', campaign='v33', task='D.4', tables=tables, coverage=coverage,
                  source_deltas=source_deltas, covariance=covariance, score_results=spec['score_results'], source_hashes=spec['source_hashes'],
                  split_lock_sha256=spec['split_lock_sha256'], seed=spec['seed'], bootstrap_draws=spec['bootstrap_draws'],
                  unit='Source; equal mean of eligible paired variants within source, then equal source means',
                  bootstrap='Shared source-index draws across endpoints with identical source membership; percentile CI95',
                  power_method='One-sided paired noncentral-t under normally distributed independent source differences',
                  variance_scope='Between-source baseline proxy contrasts; not repeat/numerical noise or measured IAD variance',
                  alpha_scope='Planning sensitivity only; does not authorize gate reuse or claim FWER control',
                  metric_scales=dict(mel_ssim=dict(unit='unitless raw Mel-SSIM', direction='higher', target=0.03),
                                     mmsnr=dict(unit='dB official MSR multi-mel SNR', direction='higher', target=0.5),
                                     pq=dict(unit='raw Audiobox PQ', direction='higher', ni_margin=-0.05)),
                  unestimated=['Whole-functional FAD', 'Matched-PQ frontier', 'Joint-GO with Holm and all quality/type NI',
                               'Perceptual justification of NI margins', 'Fresh gate panels and reserve allocation'],
                  joint_go_power='NOT_ESTIMATED; detect power alone cannot satisfy the joint threshold and NI rule',
                  controls=dict(noncentral_t_minimum_n_search=check, central_null_size_max_error=max(size_checks)),
                  packages=dict(numpy=np.__version__, scipy=scipy.__version__),
                  reserve_or_gate_used=False, gate_eligible=False, wall_s=time.monotonic()-started)
    (out / 'result.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
    print(json.dumps(dict(status='COMPLETE', tables=len(tables), source_pair_rows=len(source_deltas))), flush=True)
