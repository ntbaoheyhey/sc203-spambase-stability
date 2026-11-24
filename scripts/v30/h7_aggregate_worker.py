"""Locked H7 source bootstrap and descriptive concordance; Kaggle execution only."""
import hashlib
import json
from pathlib import Path
import time

CONTRASTS = {'S_on_minus_S_off': ('S_on', 'S_off'),
             'P5_minus_S_off': ('P5', 'S_off'), 'S_on_minus_P5': ('S_on', 'P5')}
REGIONS = ['whole', 'tail']


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def direction(ci):
    if ci is None:
        return 'incomplete'
    return 'positive' if ci[0] > 0 else 'negative' if ci[1] < 0 else 'uncertain'


def main(spec):
    assert Path('/kaggle/input').is_dir() and spec['account'] == 'hoangan269'
    for name, digest in spec['source_hashes'].items():
        assert sha(name) == digest
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(spec['offline_bootstrap'])
    import numpy as np
    started = time.perf_counter()
    ids = spec['source_ids']; assert len(ids) == len(set(ids)) == 64
    index = np.random.default_rng(20261119).integers(64, size=(10000, 64))
    index_sha = hashlib.sha256(index.astype('<i8').tobytes()).hexdigest()
    rows = []; settings = None; covered = []; missing = []
    for part in spec['parts']:
        hits = [p for p in Path('/kaggle/input').rglob('h7-score/result.json') if sha(p) == part['sha256']]
        assert len(hits) == 1
        result = json.loads(hits[0].read_text())
        assert result['status'] == 'COMPLETE_H7_SCORE'
        for key in ['cohort_sha256', 'prereg_sha256', 'source_pin_sha256']:
            assert result[key] == spec[key]
        assert result['source_hashes'] == spec['scorer_source_hashes']
        assert result['source_ids'] == part['source_ids']
        assert result['official_split'] == 'train' and result['test_accessed'] is False
        assert result['new_inference_calls'] == 0 and result['predicted_mos'] is False
        assert result['environment'] == spec['environment']
        if settings is None:
            settings = result['settings']
        assert settings == result['settings']
        covered.extend(result['source_ids']); rows.extend(result['rows']); missing.extend(result['missing'])
    assert covered == ids and [row['source_id'] for row in rows] == ids
    values = {region: {arm: [] for arm in ['S_off', 'S_on', 'P5']} for region in REGIONS}
    for row in rows:
        assert set(row['input_pins']) == {'C', 'S_off', 'S_on', 'P5'}
        assert set(row['scores']) == set(REGIONS)
        for region in REGIONS:
            for arm in values[region]:
                score = row['scores'][region][arm]
                channels = score['channel_distances']; value = score['distance']
                complete = (score['error'] is None and value is not None and len(channels) == 2
                            and np.isfinite(channels).all() and np.isfinite(value))
                values[region][arm].append(float(value) if complete else np.nan)
                if not complete:
                    missing.append(dict(source_id=row['source_id'], region=region, arm=arm,
                                        reason='Incomplete/nonfinite stereo metric evidence'))
    def summary(data):
        array = np.asarray(data, dtype=np.float64); assert array.shape == (64,)
        finite = np.isfinite(array)
        base = dict(n=int(finite.sum()), expected_n=64,
                    missing_ids=[sid for sid, ok in zip(ids, finite) if not ok],
                    unit='source', indices_sha256=index_sha, seed=20261119, bootstrap_draws=10000)
        if not finite.all():
            return dict(base, mean=None, ci95=None, direction='incomplete', status='INCOMPLETE')
        ci = np.quantile(array[index].mean(axis=1), [.025, .975]).tolist()
        return dict(base, mean=float(array.mean()), ci95=ci, direction=direction(ci), status='COMPLETE')
    per_arm = {}; contrasts = {name: {} for name in CONTRASTS}
    for region in REGIONS:
        per_arm[region] = {arm: summary(data) for arm, data in values[region].items()}
        for name, (candidate, comparator) in CONTRASTS.items():
            # Positive means improvement: lower distance to C for the candidate.
            contrasts[name][region] = summary(np.asarray(values[region][comparator])
                                             - np.asarray(values[region][candidate]))
    h1 = spec['h1_aggregate_result']
    assert h1['status'] == 'COMPLETE_H1_AGGREGATE' and h1['source_ids'] == ids
    assert h1['cohort_sha256'] == spec['cohort_sha256']
    assert h1['seed'] == 20261119 and h1['bootstrap_draws'] == 10000
    assert h1['indices_sha256'] == index_sha
    concordance = []
    for name in CONTRASTS:
        for region in REGIONS:
            z = contrasts[name][region]
            for metric in ['pq', 'visqol']:
                other = h1['contrasts']['raw'][name][region][metric]
                assert other['expected_n'] == 64 and other['indices_sha256'] == index_sha
                d = direction(other['ci95'])
                comparison = ('INCOMPLETE' if 'incomplete' in [z['direction'], d]
                    else 'CONCORDANT_SIGN' if z['direction'] == d and d != 'uncertain'
                    else 'OPPOSING_SIGNS' if {z['direction'], d} == {'positive', 'negative'}
                    else 'UNRESOLVED')
                concordance.append(dict(contrast=name, region=region, other_metric=metric,
                    zimtohrli=z, other=dict(other, direction=d), comparison=comparison,
                    comparison_mode='H1 raw; Zimtohrli retains internal DTW and energy matching'))
    complete = not missing and all(contrasts[n][r]['n'] == 64 for n in CONTRASTS for r in REGIONS)
    out = Path('h7-aggregate'); out.mkdir(exist_ok=False)
    def write(path, value):
        path.write_text(json.dumps(value, indent=2, allow_nan=False)+'\n')
    write(out/'source-rows.json', rows); write(out/'missing.json', missing)
    write(out/'concordance.json', concordance)
    write(out/'result.json', dict(status='COMPLETE_H7_AGGREGATE',
        verdict='COMPLETE_SECONDARY' if complete else 'INCOMPLETE', study='H7',
        source_ids=ids, n_sources=64, source_hashes=spec['source_hashes'],
        cohort_sha256=spec['cohort_sha256'], prereg_sha256=spec['prereg_sha256'],
        source_pin_sha256=spec['source_pin_sha256'], parts=spec['parts'],
        h1_aggregate=spec['h1_aggregate'], environment=spec['environment'], settings=settings,
        regions=REGIONS, contrasts=contrasts, per_arm=per_arm, coverage_complete=complete,
        bootstrap_draws=10000, seed=20261119, indices_sha256=index_sha,
        improvement_sign='d(C,comparator)-d(C,candidate)',
        model_calls=0, metric_calls=0, bootstrap_calls=1, official_split='train', test_accessed=False,
        new_inference_calls=0, primary_verdicts_changed=False, predicted_mos=False,
        files=[dict(path=p.name,sha256=sha(p)) for p in sorted(out.iterdir()) if p.is_file()],
        wall_s=time.perf_counter()-started,
        limitations=['Secondary, reused TRAIN64 after K outcomes; pointwise intervals, not FWER',
            'Published codec validation does not establish restoration or vocal validity',
            'Internal energy matching and DTW differ from the H1 raw clock',
            'Metric agreement is descriptive and cannot change primary decisions']))


if __name__ == '__main__':
    raise RuntimeError('Use committed Kaggle package')
