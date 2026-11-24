"""Descriptive, complete-support analysis of immutable train-dev baseline scores.

No audio/model/network calls, fitting, selection, or scientific gate decisions.
"""
import argparse
import collections
import hashlib
import json
from pathlib import Path

import numpy as np

BRANCHES = ('input', 'vae', 'sonicmaster', 'M1', 'B1-0')
ATTRS = ('clarity', 'boom', 'airy', 'bright', 'dark', 'mud', 'warm', 'vocal',
         'mic', 'xband', 'comp', 'punch', 'small', 'big', 'mix', 'real',
         'volume', 'stereo', 'clip')
METRICS = ('ssim', 'pq', 'kl_x1000', 'mr_stft', 'lsd', 'visqol',
           'aligned_ssim', 'rms', 'secondary_dynamics_db_std', 'dynamics_abs_error')
SEED, RESAMPLES = 20261111, 10000
FIXED_M1 = dict(steps=40, loudness_weight=0.1, envelope_weight=0.1)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def validate_support(manifest, results, manifest_sha256):
    assert manifest['role'] == 'fgd-dev'
    expected = {r['id']: r for r in manifest['rows']}
    assert len(expected) == len(manifest['rows'])
    assert all(r['official_split'] == 'train' and r['role'] == 'fgd-dev' for r in expected.values())
    counts = collections.Counter(r['source_id'] for r in expected.values())
    assert len(counts) == manifest['sources'] and set(counts.values()) == {7}
    actual, cleans, owner_sources = {}, {}, set()
    for result in results:
        assert result['status'] == 'COMPLETE_FIXED_TRAIN_DEV_BASELINES'
        assert result['official_split'] == 'train' and result['role'] == 'fgd-dev'
        assert result['manifest_sha256'] == manifest_sha256
        assert result['selection'] is False and result['training'] is False
        assert result['descriptive_only'] is True and result['fresh_test_accessed'] is False
        assert result['samples'] == len(result['rows'])
        sources = {r['source_id'] for r in result['rows']}
        assert len(sources) == result['sources'] and not sources & owner_sources
        owner_sources |= sources
        clean = {r['source_id']: r for r in result['clean_rows']}
        assert len(clean) == len(result['clean_rows']) and set(clean) == sources
        for source, record in clean.items():
            assert record['official_split'] == 'train' and set(record['scores']) == {'clean', 'Cv'}
            assert source not in cleans
            cleans[source] = record
        for row in result['rows']:
            sid = row['sample_id']
            assert sid in expected and sid not in actual
            meta = expected[sid]
            assert row['source_id'] == meta['source_id']
            assert row['role'] == 'fgd-dev' and row['official_split'] == 'train'
            assert row['manifest_sha256'] == manifest_sha256
            assert row['selection'] is False and row['clean_used_for_fit'] is False
            assert row['attributes'] == meta['specifics']
            assert set(row['scores']) == set(BRANCHES)
            assert row['clean_sha256'] == clean[row['source_id']]['audio_hashes']['clean']
            actual[sid] = row
    assert set(actual) == set(expected), 'Complete cohort required before statistics'
    assert set(cleans) == set(counts)
    return [actual[sid] for sid in sorted(actual)], cleans


def field(score, metric, clean=None):
    if metric == 'visqol':
        return score['visqol']['value']
    if metric == 'aligned_ssim':
        return score['alignment']['aligned_ssim']
    if metric == 'dynamics_abs_error':
        value, reference = score['secondary_dynamics_db_std'], clean['secondary_dynamics_db_std']
        return None if value is None or reference is None else abs(value-reference)
    return score[metric]


def estimate(source_ids, values):
    """Equal source means; seven variants never count as seven independent units."""
    assert len(source_ids) == len(values) and source_ids
    grouped = collections.defaultdict(list)
    for source, value in zip(source_ids, values):
        assert value is not None and np.isfinite(value)
        grouped[source].append(float(value))
    means = np.array([np.mean(grouped[s]) for s in sorted(grouped)])
    point = float(means.mean())
    result = dict(mean=point, ci_low=None, ci_high=None, sources=len(means), samples=len(values))
    if len(means) < 2:
        return dict(result, status='POINT_ONLY_SINGLE_SOURCE')
    draws = np.random.default_rng(SEED).integers(len(means), size=(RESAMPLES, len(means)))
    low, high = np.quantile(means[draws].mean(1), [.025, .975])
    return dict(result, ci_low=float(low), ci_high=float(high), status='DESCRIPTIVE_SOURCE_BOOTSTRAP')


def compare(source_ids, method, comparator):
    assert len(source_ids) == len(method) == len(comparator)
    # Missing secondary values are reported, never silently dropped or imputed.
    missing = sum(a is None or b is None for a, b in zip(method, comparator))
    if missing:
        return dict(status='UNRESOLVED_MISSING_VALUES', missing_pairs=missing,
                    samples=len(source_ids), sources=len(set(source_ids)))
    return dict(method=estimate(source_ids, method), comparator=estimate(source_ids, comparator),
                delta_method_minus_comparator=estimate(source_ids, [a-b for a,b in zip(method, comparator)]))


def summaries(records, cleans):
    sources = [r['source_id'] for r in records]
    def values(branch, metric):
        return [field(r['scores'][branch], metric, cleans[r['source_id']]['scores']['clean']) for r in records]
    table, contrasts = {}, {}
    for metric in METRICS:
        arrays = {b: values(b, metric) for b in BRANCHES}
        table[metric] = {b: (estimate(sources, vals) if all(v is not None for v in vals) else
            dict(status='UNRESOLVED_MISSING_VALUES', missing=sum(v is None for v in vals))) for b, vals in arrays.items()}
        contrasts[metric] = {b: compare(sources, arrays[b], arrays['sonicmaster']) for b in ('M1', 'B1-0')}
    attrs = {}
    for attr in ATTRS:
        selected = [r for r in records if attr in r['attributes']]
        units = [r['source_id'] for r in selected]
        if not selected:
            attrs[attr] = dict(status='NO_SUPPORT', sources=0, samples=0)
            continue
        attrs[attr] = dict(sources=len(set(units)), samples=len(selected),
            error={b: estimate(units, [r['scores'][b][attr] for r in selected]) for b in BRANCHES},
            error_vs_sonicmaster={b: compare(units, [r['scores'][b][attr] for r in selected],
                [r['scores']['sonicmaster'][attr] for r in selected]) for b in ('M1', 'B1-0')},
            scalar_vs_sonicmaster={m:{b:compare(units,
                [field(r['scores'][b], m) for r in selected],
                [field(r['scores']['sonicmaster'], m) for r in selected]) for b in ('M1', 'B1-0')}
                for m in ('ssim', 'pq', 'kl_x1000', 'visqol')})
        if attr == 'comp':
            attrs[attr]['rms'] = {b:estimate(units, [r['scores'][b]['rms'] for r in selected]) for b in BRANCHES}
    clean_table = {}
    ordered = sorted(cleans)
    for branch in ('clean', 'Cv'):
        clean_table[branch] = {}
        for metric in METRICS:
            vals = [field(cleans[s]['scores'][branch], metric, cleans[s]['scores']['clean']) for s in ordered]
            clean_table[branch][metric] = (estimate(ordered, vals) if all(v is not None for v in vals)
                else dict(status='UNRESOLVED_MISSING_VALUES', missing=sum(v is None for v in vals)))
    return dict(table=table, contrasts=contrasts, all_19_types=attrs, clean_codec=clean_table)


def load_audited(manifest_path, folders):
    manifest = read(manifest_path)
    assert manifest['sources'] == 64 and len(manifest['rows']) == 448
    results, evidence, seen_requests, bindings, builds = [], [], set(), set(), set()
    for folder in map(Path, folders):
        assert read(folder/'latest-status.json')['status'] == 'COMPLETE'
        receipt = read(folder/'metadata-collection.json')
        # Verify original collected bytes, including every intent/result/seal.
        for pin in receipt['files']:
            assert sha(pin['path']) == pin['sha256']
        result_path = folder/'collected/fgd-baseline-scored/result.json'
        result = read(result_path)
        audit_path = result_path.parent/'metric-audit.json'
        assert sha(audit_path) == result['metric_audit_sha256']
        audit = read(audit_path)
        assert audit['status'] == 'PASS'
        assert audit['pending_intents'] == audit['changed_imported_results'] == 0
        keys = set(audit['new_request_results'])
        assert len(keys) == audit['new_requests'] and not keys & seen_requests
        assert audit['sealed_requests'] == audit['imported_requests'] + len(keys)
        seen_requests |= keys
        lock = read(result_path.parent/'run-lock.json')
        assert lock['manifest_sha256'] == sha(manifest_path) and lock['m1_config'] == FIXED_M1
        assert lock['official_split'] == 'train' and lock['role'] == 'fgd-dev'
        assert lock['selection'] is False and lock['training'] is False and lock['descriptive_only'] is True
        bindings.add(lock['metric_binding'])
        builds.add(json.dumps(lock['visqol'], sort_keys=True))
        expected = read(folder/'inputs.json')['rows']
        assert {r['id'] for r in expected} == {r['sample_id'] for r in result['rows']}
        results.append(result)
        evidence.append(dict(folder=str(folder), result_sha256=sha(result_path),
            metadata_collection_sha256=sha(folder/'metadata-collection.json'),
            run_lock_sha256=sha(result_path.parent/'run-lock.json'), metric_audit_sha256=sha(audit_path)))
    assert len(bindings) == len(builds) == 1
    records, cleans = validate_support(manifest, results, sha(manifest_path))
    assert set(ATTRS) == {a for r in records for a in r['attributes']}
    return records, cleans, evidence, next(iter(bindings))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('folders', nargs='+')
    args = parser.parse_args()
    assert not args.output.exists()
    records, cleans, evidence, binding = load_audited(args.manifest, args.folders)
    result = dict(status='COMPLETE_DESCRIPTIVE_TRAIN_DEV_BASELINES', sources=64, samples=448,
        seed=SEED, resamples=RESAMPLES, aggregation='mean variants within source, then equal source means',
        uncertainty='Marginal descriptive 95% percentile intervals; no confirmatory p-values or selection',
        selection=False, scientific_gate_opened=False, metric_calls=0, official_split='train',
        manifest_sha256=sha(args.manifest), metric_binding=binding, evidence=evidence,
        **summaries(records, cleans))
    # Reuse the validated full-covariance implementation on stored CLAP vectors.
    import sys
    sys.path.insert(0, 'scripts/v20')
    from s2_lite import FAD
    arrays = {b:np.array([r['scores'][b]['clap'] for r in records]) for b in BRANCHES}
    arrays['clean'] = np.array([cleans[r['source_id']]['scores']['clean']['clap'] for r in records])
    arrays['Cv'] = np.array([cleans[r['source_id']]['scores']['Cv']['clap'] for r in records])
    fad = FAD([r['source_id'] for r in records], arrays)
    result['fad_clap_point'] = fad.values(np.ones(len(fad.units)), list(BRANCHES)+['Cv'])
    result['fad_scope'] = 'Descriptive point only, 448 rows; each clean/Cv vector repeated for its seven variants'
    result['fad_implementation_sha256'] = sha('scripts/v20/s2_lite.py')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x') as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write('\n')
    print(json.dumps(dict(status=result['status'], path=str(args.output), sha256=sha(args.output))))


if __name__ == '__main__':
    main()
