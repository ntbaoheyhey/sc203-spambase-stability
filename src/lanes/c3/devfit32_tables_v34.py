"""DEV_FIT32 source means, available-case paired baseline gaps and bootstrap CIs."""
import csv
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

import numpy as np

SEED, DRAWS = 20261120, 10000


@lru_cache(None)
def draws(n):
    return np.random.default_rng(SEED).integers(n, size=(DRAWS, n))


def stats(by_source):
    ids = sorted(by_source)
    if not ids:
        return dict(n=0, pairs=0, mean=None, lo=None, hi=None)
    a = np.array([np.mean(by_source[s]) for s in ids], dtype=np.float64)
    assert np.isfinite(a).all()
    ci = np.quantile(a[draws(len(a))].mean(axis=1), [.025, .975]) if len(a) > 1 else (None, None)
    return dict(n=len(ids), pairs=sum(map(len, by_source.values())),
                mean=float(a.mean()), lo=ci[0], hi=ci[1])


def write_csv(path, rows):
    with path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


def main(spec, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    members, base = spec['rows'], spec['baseline']
    scores = {(k, a): v for k, a, v in spec['data']}
    if len(scores) != len(spec['data']) or len(members) != 224:
        raise ValueError('Duplicate or incomplete DEV_FIT32 input')
    all_ids = sorted(members)
    sources = sorted({r['source_id'] for r in members.values()})
    assert len(sources) == 32
    assert all(k in members for k, _ in scores)
    arms = list(dict.fromkeys(spec['expected'] + sorted({a for k, a in scores})))
    if 'DFT0_SONIC' in arms and 'DFT0_SONIC' not in base:
        base = [*base, 'DFT0_SONIC']
    extra = sorted({m for v in scores.values() for m in v if m.startswith('attr.')})
    metrics = list(spec['metrics'])
    types = sorted({v for r in members.values() for v in r['types']})
    groups = sorted({v for r in members.values() for v in r['groups']})
    assert (len(types), len(groups)) == (19, 5)

    def values(ids, arm, metric, reference=None):
        out_values = defaultdict(list)
        for k in ids:
            value = scores.get((k, arm), {}).get(metric)
            if value is None:
                continue
            if reference is not None:
                ref = scores.get((k, reference), {}).get(metric)
                if ref is None:
                    continue
                value -= ref
            out_values[members[k]['source_id']].append(value)
        return out_values

    scope = [('all','all',all_ids)]
    for field, labels in [('types',types), ('groups',groups)]:
        scope.extend((field[:-1], label, [k for k in all_ids if label in members[k][field]]) for label in labels)
    scope.extend(('single_type', label, [k for k in all_ids if members[k]['types'] == [label]]) for label in types)
    scope.extend(('locked_single', label, [k for k in all_ids if members[k]['types'] == [label]
                                          and not members[k]['hidden_clipping'][0]]) for label in types)
    e2_sources = sorted({members[k]['source_id'] for k,a in scores if a == 'DFT0_ORACLE'})
    assert len(e2_sources) == 4
    e2_ids = [k for k in all_ids if members[k]['source_id'] in e2_sources]
    source_rows, summaries, by_type, withheld, paired = [], [], [], [], []
    release_attributes = spec.get('focus_pin') == '0096927e2665a03bf21786d93b3a0c1c21c72ce6'
    for m in metrics + extra:
        valid_ids = all_ids if m in metrics else [k for k in all_ids if m.split('.')[1] in members[k]['types']]
        if m == 'vocal_mmsnr_htdemucs':
            valid_ids = [k for k in valid_ids if members[k]['vocal_label'] == 'vocal']
        srow = dict(metric=m, n_sources_target=len({members[k]['source_id'] for k in valid_ids}))
        for a in arms:
            # Detailed IAD attribute rows stay in the private result until FOCUS is locked.
            if m in extra and a.startswith('IAD') and not release_attributes:
                continue
            grouped = values(valid_ids, a, m)
            est = stats(grouped)
            for col, val in est.items():
                srow[f'{a}_{col}'] = val
            for sid in sources:
                applicable = sum(members[k]['source_id']==sid for k in valid_ids)
                if not applicable:
                    continue
                x = grouped.get(sid, [])
                source_rows.append(dict(source_id=sid, arm=a, metric=m, n_variants=len(x), n_eligible=applicable,
                                        value=float(np.mean(x)) if x else None))
        summaries.append(srow)
    for m in metrics:
        ids = [k for k in e2_ids if m != 'vocal_mmsnr_htdemucs' or members[k]['vocal_label'] == 'vocal']
        line = dict(metric=m, n_sources_target=len({members[k]['source_id'] for k in ids}))
        for a in arms:
            for col, val in stats(values(ids, a, m)).items():
                line[f'{a}_{col}'] = val
        summaries.append(line)
    for i,line in enumerate(summaries):
        line['cohort'] = 'DEV_FIT_E2_4' if i >= len(metrics)+len(extra) else 'DEV_FIT32'
    # DictWriter requires identical columns even for metrics restricted until FOCUS.
    fields = list(summaries[0])
    summaries = [{f:r.get(f) for f in fields} for r in summaries]
    for kind,label,ids in scope:
        for m in metrics:
            prefix = dict(stratum=kind, label=label, metric=m,
                          eligible_sources=len({members[k]['source_id'] for k in ids}), eligible_pairs=len(ids))
            line = dict(prefix)
            for a in base:
                for col,val in stats(values(ids,a,m)).items():
                    line[f'{a}_{col}'] = val
            for a in ('S','Cv_FLOAT','C_ORACLE_ROUNDTRIP','X'):
                for col,val in stats(values(ids,a,m,'C')).items():
                    line[f'{a}_minus_C_{col}'] = val
            by_type.append(line)
            for a in arms:
                if a.startswith('IAD') and kind != 'all':
                    withheld.append(dict(prefix, arm=a, **stats(values(ids,a,m))))
            if m in ('mel_ssim','mmsnr','lsd','kl','pq'):
                # S contrasts describe source-to-source dispersion for E0. No gate outcome is used.
                for a in base:
                    if a in ('C','S'):
                        continue
                    v = values(ids,a,m,'S')
                    mean_values = [np.mean(v[s]) for s in sorted(v)]
                    paired.append(dict(prefix, arm=a, reference='S', **stats(v),
                                       paired_sd=float(np.std(mean_values,ddof=1)) if len(mean_values)>1 else None))
    write_csv(out/'source_arm_metric.csv', source_rows)
    write_csv(out/'arm_summary.csv', summaries)
    write_csv(out/'baseline_by_type.csv', by_type)
    write_csv(out/'e0_baseline_spread.csv', paired)
    if withheld:
        write_csv(out/'iad_by_type_private.csv', withheld)
    assert len({r['source_id'] for r in source_rows}) == 32
    assert all(not any('IAD' in field for field in r) for r in by_type)
    for file in out.glob('*.csv'):
        with file.open() as stream:
            for row in csv.DictReader(stream):
                assert not any(str(v).lower() in {'nan','inf','-inf'} for v in row.values())
    print('DEV_FIT32 complete',len(source_rows),'source-arm-metric rows',len(by_type),'baseline rows',flush=True)
