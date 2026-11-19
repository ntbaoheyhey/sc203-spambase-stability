"""Locked test60 source bootstrap and operational verdict; Kaggle execution only."""
import itertools
import json
from pathlib import Path
import time
from localisation_metric_helpers import sha, mounted, write_json, CONTRASTS, REGIONS, VERSIONS


def scalar_values(row, kind):
    if kind == 'core':
        values = {k: row[k] for k in ['distance', 'floor', 'candidate_rms', 'reference_rms']}
        values.update(row['quality'])
        values = {k: v for k, v in values.items() if k in
                  ['distance', 'floor', 'candidate_rms', 'reference_rms', 'mel_ssim', 'kl', 'visqol']}
        values.update({'loss_' + k: v for k, v in row['loss'].items()})
        values['si_sdr'] = row['si_sdr']['value'] if row['si_sdr']['status'] == 'FINITE' else None
        return values
    values = {k: row[k] for k in ['pq_candidate', 'pq_reference', 'delta_pq']}
    features = row['vocal_features']
    if features:
        values.update({k: features[k] for k in ['pitch_median_absolute_cents',
            'voiced_disagreement', 'flatness_mean_absolute_difference', 'jointly_voiced_frames',
            'total_frames', 'candidate_voiced_frames', 'reference_voiced_frames']})
    return values


def main(spec):
    assert Path('/kaggle/input').is_dir(), 'Bootstrap only on Kaggle'
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(spec['offline_bootstrap'])
    import numpy as np
    started = time.perf_counter()
    for name, digest in spec['source_hashes'].items():
        assert sha(name) == digest
    cohort = spec['cohort']; ids = cohort['source_ids']; models = spec['models']
    assert len(ids) == len(set(ids)) == 60 and len(models) == 3
    items = {r['source_id']: r for r in cohort['rows']}
    assert list(items) == ids
    tasks = [(m, s) for m in models for s in ['vocal', 'accompaniment']] + [('mixture', 'mixture')]
    expected_parts = {p['kernel_ref']: p for p in spec['parts']}
    assert len(expected_parts) == 90
    parts_seen = set(); rows = {}; missing_records = []; leakage_rows = {}
    for bundle_pin in spec['bundles']:
        bp = mounted('v29-localisation-bundle/result.json', bundle_pin['sha256'])
        bundle = json.loads(bp.read_text())
        assert bundle['byte_copy_only'] and not bundle['cross_account_transport']
        assert bundle['cohort_sha256'] == spec['cohort_sha256']
        for entry in bundle['parts']:
            pin = expected_parts[entry['kernel_ref']]
            assert entry['kernel_ref'] not in parts_seen
            parts_seen.add(entry['kernel_ref'])
            assert all(entry[k] == pin[k] for k in pin)
            path = bp.parent / entry['path']; assert sha(path) == pin['sha256']
            result = json.loads(path.read_text()); kind = pin['kind']
            assert result['source_ids'] == pin['source_ids']
            for key in ['cohort_sha256', 'selection_sha256', 'prereg_sha256']:
                assert result[key] == spec[key]
            assert result['evaluator_binding'] == spec['evaluator_binding']
            assert result['source_hashes'] == spec['scorer_source_hashes'][kind]
            if kind == 'core':
                expected_leakage = set(itertools.product(pin['source_ids'], models, VERSIONS))
                seen_leakage = set()
                for row in result['leakage']:
                    key = (row['source_id'], row['separator'], row['version'])
                    assert key in expected_leakage and key not in seen_leakage and key not in leakage_rows
                    assert all(row[k] == items[row['source_id']][k] for k in ['group', 'vocal_class'])
                    seen_leakage.add(key); leakage_rows[key] = row
                assert seen_leakage == expected_leakage
            expected = {(sid, m, s, a, r, c) for sid in pin['source_ids']
                        for (m, s), a, r, c in itertools.product(tasks, [False, True], REGIONS, CONTRASTS)}
            seen = set(); absent = set()
            for row in result['rows']:
                sid = row['source_id']; item = items[sid]
                assert all(row[k] == item[k] for k in ['item_id', 'group', 'vocal_class'])
                key = tuple(row[k] for k in ['source_id', 'separator', 'stem', 'aligned', 'region', 'contrast'])
                assert key in expected and key not in seen and (kind, *key) not in rows
                seen.add(key); rows[(kind, *key)] = row
            for record in result['missing']:
                key = tuple(record[k] for k in ['source_id', 'separator', 'stem', 'aligned', 'region'])
                for contrast in CONTRASTS:
                    full = (*key, contrast); assert full not in absent
                    absent.add(full)
                missing_records.append(dict(kind=kind, **record))
            assert seen.isdisjoint(absent) and seen | absent == expected
    assert parts_seen == set(expected_parts), 'No partial-cohort aggregate'
    for kind in ['core', 'supplement']:
        covered = [sid for p in spec['parts'] if p['kind'] == kind for sid in p['source_ids']]
        assert covered == ids and len(covered) == len(set(covered))

    # One ordered RNG stream; paired source indices are reused for every endpoint.
    rng = np.random.default_rng(20261118); scopes = {}; draw_receipt = {}
    groups = sorted({r['group'] for r in items.values()}); assert len(groups) == 6
    for cls, count in [('vocal', 8), ('no_vocal', 2)]:
        class_ids = [sid for sid in ids if items[sid]['vocal_class'] == cls]
        assert len(class_ids) == 6 * count
        blocks = []
        for group in groups:
            members = [sid for sid in class_ids if items[sid]['group'] == group]
            assert len(members) == count
            index = rng.integers(0, count, size=(10000, count))
            scopes[(cls, group)] = (members, index)
            blocks.append(np.asarray([class_ids.index(sid) for sid in members])[index])
        index = np.concatenate(blocks, axis=1)
        scopes[(cls, 'ALL')] = (class_ids, index)
        draw_receipt[cls] = dict(source_ids=class_ids, groups=groups,
            indices_sha256=__import__('hashlib').sha256(index.astype('<i8').tobytes()).hexdigest())

    def summary(values, members, index):
        x = np.asarray([values.get(sid, np.nan) for sid in members], dtype=np.float64)
        finite = np.isfinite(x); n = int(finite.sum()); x[~finite] = np.nan
        if not n:
            return dict(mean=None, ci95=None, n=0, expected_n=len(members), finite_draws=0,
                        missing_ids=list(members), status='NA_NO_FINITE_SOURCE')
        sampled = x[index]; denom = np.isfinite(sampled).sum(axis=1)
        draws = np.divide(np.nansum(sampled, axis=1), denom,
                          out=np.full(10000, np.nan), where=denom > 0)
        good = draws[np.isfinite(draws)]
        return dict(mean=float(np.mean(x[finite])), ci95=np.quantile(good, [.025, .975]).tolist(),
            n=n, expected_n=len(members), finite_draws=len(good),
            missing_ids=[sid for sid, ok in zip(members, finite) if not ok],
            status='COMPLETE' if n == len(members) else 'DESCRIPTIVE_AVAILABLE_VALUES_WITH_MISSINGNESS')

    columns = {}
    for (kind, sid, model, stem, aligned, region, contrast), row in rows.items():
        for metric, value in scalar_values(row, kind).items():
            key = (kind, model, stem, aligned, region, contrast, metric)
            columns.setdefault(key, {})[sid] = np.nan if value is None else value
    tables = []
    for key, values in sorted(columns.items()):
        for (cls, group), (members, index) in scopes.items():
            tables.append(dict(zip(['kind', 'separator', 'stem', 'aligned', 'region', 'contrast', 'metric'], key),
                vocal_class=cls, group=group, **summary(values, members, index)))
    leakage_tables = []
    for model, version in itertools.product(models, VERSIONS):
        values = {sid: leakage_rows[(sid, model, version)]['leakage_db'] for sid in ids}
        for (cls, group), (members, index) in scopes.items():
            leakage_tables.append(dict(separator=model, version=version, vocal_class=cls, group=group,
                support='raw_whole_fixed_prefix', **summary(values, members, index)))

    members, index = scopes[('vocal', 'ALL')]
    primary = {}; coverage = True
    def metric_values(model, aligned, contrast, metric):
        return columns.get(('core', model, 'vocal', aligned, 'whole', contrast, metric), {})
    for model in models:
        primary[model] = {}
        for aligned in [False, True]:
            arrays = {}
            for c, metric in itertools.product(['A', 'B'], ['distance', 'floor', 'loss_mel_ssim', 'loss_visqol']):
                values = metric_values(model, aligned, c, metric)
                arrays[(c, metric)] = np.asarray([values.get(sid, np.nan) for sid in members], dtype=np.float64)
            complete = all(np.isfinite(v).all() for v in arrays.values())
            if not aligned: coverage = coverage and complete
            measurements = {}
            for name, c, d, metric in [('A_minus_F', 'A', 'F', 'distance'),
                    ('B_minus_F', 'B', 'F', 'distance'), ('A_minus_B', 'A', 'B', 'distance'),
                    ('B_minus_A', 'B', 'A', 'distance'),
                    ('loss_mel_A_minus_B', 'A', 'B', 'loss_mel_ssim'),
                    ('loss_mel_B_minus_A', 'B', 'A', 'loss_mel_ssim'),
                    ('loss_visqol_A_minus_B', 'A', 'B', 'loss_visqol'),
                    ('loss_visqol_B_minus_A', 'B', 'A', 'loss_visqol')]:
                delta = arrays[(c, metric)] - arrays[(c, 'floor') if d == 'F' else (d, metric)]
                measurements[name] = summary(dict(zip(members, delta)), members, index)
            for c in ['A', 'B']:
                measurements[c] = summary(dict(zip(members, arrays[(c, 'distance')])), members, index)
            measurements['F'] = summary(dict(zip(members, arrays[('A', 'floor')])), members, index)
            primary[model]['aligned' if aligned else 'raw'] = dict(complete=bool(complete), contrasts=measurements)

    def positive(model, mode, name):
        value = primary[model][mode]['contrasts'][name]
        return value['n'] == 48 and value['ci95'] is not None and value['ci95'][0] > 0
    def same_aligned_direction(model, name):
        value = primary[model]['aligned']['contrasts'][name]
        return value['n'] == 48 and value['mean'] is not None and value['mean'] > 0
    gates = {}
    for stage, chosen, other in [('VAE', 'A', 'B'), ('TRANSFORMER', 'B', 'A')]:
        direction = chosen + '_minus_' + other
        opposite = other + '_minus_' + chosen
        geometry = [m for m in models if positive(m, 'raw', chosen + '_minus_F') and positive(m, 'raw', direction)]
        confirmed = [m for m in geometry if primary[m]['aligned']['complete']
                     and same_aligned_direction(m, direction)
                     and same_aligned_direction(m, chosen + '_minus_F')]
        agreeing = [m for m in confirmed if positive(m, 'raw', 'loss_mel_' + direction)
                    and positive(m, 'raw', 'loss_visqol_' + direction)]
        veto = [dict(separator=m, mode=mode) for m in models for mode in ['raw', 'aligned']
                if positive(m, mode, opposite)]
        gates[stage] = dict(raw_geometry=geometry, aligned_confirmed=confirmed,
            metrics_agree=agreeing, opposite_direction_veto=veto,
            pass_all=bool(coverage and len(agreeing) >= 2 and not veto))
    accepted = [k for k, v in gates.items() if v['pass_all']]; assert len(accepted) <= 1
    verdict = 'LOCALISED_' + accepted[0] if accepted else 'SEPARATOR_FLOOR_TOO_HIGH'
    reason = None
    if not accepted:
        if not coverage: reason = 'MISSING_PRIMARY'
        elif any(len(g['raw_geometry']) >= 2 and g['opposite_direction_veto'] for g in gates.values()): reason = 'SEPARATOR_DISAGREEMENT'
        elif any(len(g['raw_geometry']) >= 2 and len(g['aligned_confirmed']) < 2 for g in gates.values()): reason = 'ALIGNMENT_SENSITIVE'
        elif any(len(g['aligned_confirmed']) >= 2 and len(g['metrics_agree']) < 2 for g in gates.values()): reason = 'METRIC_DISAGREEMENT'
        elif not any(sum(positive(m, 'raw', c + '_minus_F') for m in models) >= 2 for c in ['A', 'B']): reason = 'BELOW_ENVELOPE'
        else: reason = 'NO_DOMINANT_STAGE'
    out = Path('v29-localisation-aggregate'); out.mkdir(exist_ok=False)
    write_json(out/'tables.json', tables); write_json(out/'missing.json', missing_records)
    # Copy already-computed rows into bounded metadata files for the collector.
    # The canonical table, statistics, source draws and verdict remain unchanged.
    table_partitions = []
    for start in range(0, len(tables), 1000):
        path = out / f'tables-part-{start // 1000:03d}.json'
        write_json(path, tables[start:start + 1000])
        assert path.stat().st_size < 5_000_000
        table_partitions.append(dict(path=path.name, start=start,
            rows=len(tables[start:start + 1000]), sha256=sha(path)))
    write_json(out/'leakage.json', dict(rows=list(leakage_rows.values()), tables=leakage_tables))
    write_json(out/'draws.json', dict(seed=20261118, draws=10000, stratified=True, classes=draw_receipt,
        source_order=ids, secondary_missingness='Same full-cohort draws; finite values only, counts reported; never used to admit a primary verdict'))
    write_json(out/'result.json', dict(status='COMPLETE_V29_LOCALISATION_AGGREGATE',
        source_ids=ids, n_sources=60, selected_models=models, primary=primary, gates=gates,
        verdict=verdict, subreason=reason, primary_vocal_n=48, bootstrap_draws=10000, seed=20261118,
        source_hashes=spec['source_hashes'], cohort_sha256=spec['cohort_sha256'],
        selection_sha256=spec['selection_sha256'], prereg_sha256=spec['prereg_sha256'],
        evaluator_binding=spec['evaluator_binding'], residual_mode=True,
        native_resum_status='NOT_APPLICABLE_IDENTITY', test_outside_subset_accessed=False,
        table_partitions=table_partitions,
        files=[dict(path=p.name, sha256=sha(p)) for p in [out/'tables.json', out/'missing.json', out/'draws.json', out/'leakage.json',
            *[out/p['path'] for p in table_partitions]]],
        model_calls=0, metric_calls=0, bootstrap_calls=1, wall_s=time.perf_counter()-started,
        limitations=['No true stems', 'Automatic HTDemucs-derived labels', 'Pseudo-reference and shared separator bias',
            'Operational path dominance, not causal attribution', 'Pointwise intervals, not family-wise coverage']))


if __name__ == '__main__':
    raise RuntimeError('Use committed package')
