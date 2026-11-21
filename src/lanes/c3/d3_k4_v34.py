"""Recompute the D3 rule from original per-variant PQ and separated-vocal scores."""
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np


ARMS = ('SEP_SM', 'SEP_SM_V')
METRICS = ('pq', 'vocal_mmsnr')
SEED, DRAWS = 20261120, 10000


def main(spec, out):
    working = Path.cwd()
    assert working.parts == (working.anchor, 'kaggle', 'working')
    root = working.parent/'input'
    if 'primary_module' in spec:
        import sys
        (working/'d3_primary.py').write_text(spec.pop('primary_module'))
        sys.path.insert(0,str(working))
        from d3_primary import summarize_joint
        join_outputs(spec,root,out,summarize_joint)
        verify(spec,root,out,comparison_dir=out)
    else:
        verify(spec,root,out)


def join_outputs(spec, root, out, summarize_joint):
    """Build the primary tables from the exported measurements, before reading K4 inputs."""
    mix, = (p for p in root.rglob('batch_v34/d3_mix_sources.csv') if spec['mix'].split('/')[1] in p.parts)
    vocal, = (p for p in root.rglob('d3_vocal/d3_vocal_variants.csv') if spec['vocal'].split('/')[1] in p.parts)
    for path in (mix,vocal):
        assert json.loads(path.with_name('result.json').read_text())['status'] == 'COMPLETE'
    with mix.open() as f:
        quality = [r for r in csv.DictReader(f) if r['metric']=='pq']
    items, scores = spec['items'], {}
    with vocal.open() as f:
        for row in csv.DictReader(f):
            key, arm = row['row_id'], row['arm']
            assert key in items and items[key]['source_id'] == row['source_id']
            assert (key,arm) not in scores and arm in ('S',*ARMS)
            scores[key,arm] = dict(value=float(row['vocal_mmsnr']),clean_stem=row['clean_vocal_sha256'])
    assert len(scores) == len(items)*(1+len(ARMS))
    out.mkdir(exist_ok=True)
    if not summarize_joint(items,scores,quality,out):
        raise ValueError('Incomplete D3 panel in the primary joint tables')


def verify(spec, root, out, comparison_dir=None):
    items = spec['items']
    s = {k:dict(v) for k,v in spec['reference'].items()}
    assert s.keys() == items.keys()
    mix_path, = (p for p in root.rglob('batch_v34/scores.jsonl') if spec['mix'].split('/')[1] in p.parts)
    result_path, = (p for p in root.rglob('d3_vocal/result.json') if spec['vocal'].split('/')[1] in p.parts)
    vocal_root = result_path.parent
    comparison_dir = comparison_dir or vocal_root
    assert json.loads(result_path.read_text())['status'] == 'COMPLETE'
    vocal_path = vocal_root/('component_rows.jsonl' if 'roster' in spec else 'native_1/rows.jsonl')
    plan = json.loads(mix_path.with_name('result.json').read_text())
    assert plan['status'] == 'COMPLETE' and plan['split_lock'] == spec['lock']
    records = defaultdict(dict)
    clean_stems = {}
    for field, path in zip(METRICS, (mix_path, vocal_path)):
        with path.open() as stream:
            for line in stream:
                row = json.loads(line)
                if field == 'pq' and row['component'] != 'pq':
                    continue
                key, arm = row['row_id'], row['arm']
                assert key in items and items[key]['source_id'] == row['source_id']
                if field == 'pq':
                    assert arm in ARMS and row['plan_id'] == plan['plan_id']
                    value = row['values']['pq']
                else:
                    assert arm in ('S', *ARMS)
                    assert row['split_lock_sha256'] == spec['lock'] and row['score_support'] == [0, 1320960]
                    assert row['vocal']['status'] == 'VALID'
                    stem = row['vocal']['clean_vocal_pcm_sha256']
                    assert clean_stems.setdefault(key, stem) == stem
                    if 'vocal_pin' in spec:
                        assert row['vocal']['pin'] == spec['vocal_pin']
                    assert all(row['audio_pins'][a]['sha256'] == items[key]['arms'][a]['sha256'] for a in ('C','X',arm))
                    value = row['vocal']['mmsnr']['value']
                    if arm == 'S':
                        assert field not in s[key] and math.isfinite(value)
                        s[key].update(vocal_mmsnr=value, clean_vocal_sha256=stem)
                        continue
                assert field not in records[key, arm] and math.isfinite(value)
                records[key, arm][field] = value
    assert records.keys() == {(k, arm) for k in items for arm in ARMS}
    assert all(set(r) == set(METRICS) for r in records.values())
    assert all(clean_stems[k] == s[k]['clean_vocal_sha256'] and
               all(math.isfinite(s[k][metric]) for metric in METRICS) for k in items)
    groups = defaultdict(list)
    for key, item in items.items():
        groups[item['source_id']].append(key)
    if 'roster' in spec:
        assert {k:i['source_id'] for k,i in items.items()} == spec['roster']
    else:
        assert set(groups) == {'1492585', '1683638'}
    assert all(len(keys) == 7 for keys in groups.values())
    source_ids = sorted(groups)
    draw = np.random.Generator(np.random.PCG64(SEED)).integers(len(groups), size=(DRAWS, len(groups)))
    results = []
    with (comparison_dir/'d3_joint_sources.csv').open() as stream:
        source_table = list(csv.DictReader(stream))
    source_table_by_key = {(r['arm'],r['source_id']):r for r in source_table}
    assert len(source_table_by_key) == len(source_table) == len(groups)*len(ARMS)
    for arm in ARMS:
        rows = []
        for metric in METRICS:
            diffs = [math.fsum(records[k, arm][metric] - s[k][metric] for k in groups[sid]) / len(groups[sid])
                     for sid in source_ids]
            source_field = 'mix_pq_delta' if metric == 'pq' else 'vocal_mmsnr_delta'
            published = [source_table_by_key[arm,sid] for sid in source_ids]
            assert all(r['reference'] == 'S' and r['n_vocal_pairs'] == '7' for r in published)
            source_error = max(abs(value-float(old[source_field])) for value,old in zip(diffs,published))
            samples = np.asarray(diffs)[draw].mean(axis=1)
            lo, hi = np.quantile(samples, [0.025, 0.975])
            rows.append(dict(arm=arm, reference='S', metric=metric, n_sources=len(diffs), n_pairs=len(items),
                             delta=math.fsum(diffs) / len(diffs), lo=lo, hi=hi, draws=DRAWS, seed=SEED,
                             max_source_difference=source_error))
        pq_pass, vocal_pass = rows[0]['delta'] >= -0.05, rows[1]['lo'] > 0
        for r in rows:
            r.update(mean_pq_ge_minus_005=pq_pass, vocal_lower_gt_zero=bool(vocal_pass),
                     probe_decision='GO' if pq_pass and vocal_pass else 'KILL')
        results.extend(rows)

    with (comparison_dir/'d3_joint.csv').open() as f:
        reported = list(csv.DictReader(f))
    prior = {r['arm']:r for r in reported}
    assert len(reported) == len(ARMS) and set(prior) == set(ARMS)
    overall = 'GO' if any(r['probe_decision']=='GO' for r in results) else 'KILL'
    for r in results:
        old = prior[r['arm']]
        cols = (('mix_pq_delta','pq_lo','pq_hi') if r['metric'] == 'pq'
                else ('vocal_mmsnr_delta','vocal_lo','vocal_hi'))
        error = max(abs(r[k] - float(old[c])) for k, c in zip(('delta', 'lo', 'hi'), cols))
        same = all(str(r[k]) == old[k] for k in ('mean_pq_ge_minus_005','vocal_lower_gt_zero',
                                                   'n_sources','n_pairs','draws','seed'))
        if 'roster' in spec:
            same = same and old['verdict'] == r['probe_decision'] and old['panel_verdict'] == overall
        error = max(error, r['max_source_difference'])
        r.update(panel_verdict=overall,max_abs_difference=error, k4_status='MATCH' if same and error <= 1e-10 else 'REVIEW')
    out.mkdir(exist_ok=True)
    with (out/'d3_k4.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=results[0])
        writer.writeheader()
        writer.writerows(results)
