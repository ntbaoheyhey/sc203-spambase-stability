"""Summarize the missing POST pilot components and retain each scalar for DEV_FIT32."""
import json
import math
from collections import defaultdict

from src.lanes.c3.devfit32_tables_v34 import stats, write_csv


def summarize(spec, path, out):
    records = {}
    with path.open() as stream:
        for line in stream:
            row = json.loads(line)
            key, metric = row['row_id'], row['component']
            assert row['arm'] == 'POST' and metric in ('pq', 'visqol')
            assert row['plan_id'] == spec['plan_id'] and row['source_id'] == spec['membership'][key]['source_id']
            item = spec['rows'][key]
            record = records.setdefault(key, dict(source_id=row['source_id'], values={},
                                                  clean_sha256=item['clean']['sha256'],
                                                  candidate_sha256=item['arms']['POST']['sha256']))
            value = row['values'][metric]
            assert metric not in record['values'] and math.isfinite(value)
            record['values'][metric] = value
    groups = defaultdict(list)
    for key, member in spec['membership'].items():
        groups[member['source_id']].append(key)
    assert len(groups) == 4 and all(len(keys) == 7 for keys in groups.values())
    table = []
    for metric in ('pq', 'visqol'):
        for reference in ('absolute', 'S'):
            values = {}
            for sid, keys in groups.items():
                if all(metric in records.get(k, {}).get('values', {}) for k in keys):
                    values[sid] = [records[k]['values'][metric] -
                                   (spec['reference_s'][k][metric] if reference == 'S' else 0.0) for k in sorted(keys)]
            estimate = stats(values)
            table.append(dict(scope='DEV_FIT_E2_4', arm='POST', reference=reference, metric=metric,
                              n_sources=estimate['n'], n_pairs=estimate['pairs'], target_sources=4,
                              mean=estimate['mean'], lo=estimate['lo'], hi=estimate['hi'],
                              draws=10000 if estimate['n'] > 1 else 0, seed=20261120))
    write_csv(out/'post_summary.csv', table)
    result_path = out/'result.json'
    result = json.loads(result_path.read_text())
    assert sum(len(r['values']) for r in records.values()) == result['complete']
    result.update(panel=spec['panel'], post_scores=records)
    temporary = result_path.with_suffix('.tmp')
    temporary.write_text(json.dumps(result, allow_nan=False))
    temporary.replace(result_path)
