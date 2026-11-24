"""Measure movement towards the conditioning donor separately from error against clean."""
import csv
import json
import math
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np


METRICS = ('donor_projection', 'mse_shuffle_to_donor', 'mse_correct_to_donor',
           'delta_mse_to_donor', 'delta_mse_to_clean')
FIELDS = ('row_id', 'source_id', 'donor_id', 'arm', 'donor_target_energy', *METRICS)


def measure(shuffled, correct, donor, clean, direction, energy):
    change = shuffled - correct
    # For either reference, the change in MSE is mean(change * (change + 2*(correct-reference))).
    return dict(donor_projection=float(np.vdot(change, direction) / energy) if energy > 0 else None,
                mse_shuffle_to_donor=float(np.mean((shuffled-donor)**2)),
                mse_correct_to_donor=float(np.mean((correct-donor)**2)),
                delta_mse_to_donor=float(np.mean(change * (change + 2*(correct-donor)))),
                delta_mse_to_clean=float(np.mean(change * (change + 2*(correct-clean)))))


def summarize(records, members, arms, out):
    from devfit32_tables_v34 import draws
    from e0_focus_v34 import population, write
    _, vocal, focus = population(members)
    summaries, sources = [], []
    for scope, keys in (('DEV_FIT32', set(members)), ('FOCUS_union', focus), ('vocal_panel', vocal)):
        groups = defaultdict(list)
        for key in sorted(keys):
            groups[members[key]['source_id']].append(key)
        for arm in arms:
            for metric in METRICS:
                means = []
                available = 0
                paired = 0
                for sid, group in sorted(groups.items()):
                    values = [records.get((k,arm), {}).get(metric) for k in group]
                    present = sum(v is not None for v in values)
                    available += present
                    point = None
                    if present == len(group):
                        point = float(np.mean(values))
                        means.append(point)
                        paired += present
                    sources.append(dict(scope=scope, arm=arm, metric=metric, source_id=sid,
                                        n_pairs=present, target_pairs=len(group), value=point))
                n = len(means)
                ci = np.quantile(np.asarray(means)[draws(n)].mean(axis=1), [.025, .975]) if n > 1 else (None, None)
                summaries.append(dict(scope=scope, arm=arm, metric=metric, n_sources=n, target_sources=len(groups),
                                      n_pairs=paired, available_pairs=available, target_pairs=len(keys),
                                      mean=float(np.mean(means)) if n else None, lo=ci[0], hi=ci[1],
                                      draws=10000 if n > 1 else 0, seed=20261120))
    write(out/'donor_sources.csv', sources)
    write(out/'donor_summary.csv', summaries)


def main(spec, out):
    started = time.monotonic()
    modules = Path.cwd()/'c3_analysis'
    modules.mkdir(exist_ok=True)
    for name, body in spec['modules'].items():
        assert name in ('devfit32_batch_v34', 'devfit32_tables_v34', 'e0_focus_v34')
        (modules/(name+'.py')).write_text(body)
    sys.path.insert(0, str(modules))
    from devfit32_batch_v34 import waveform_reader
    from threadpoolctl import threadpool_limits
    root = Path.cwd().parent/'input'
    read = waveform_reader(root, 44100, 1320960)
    rows, arms, members = spec['rows'], spec['arms'], spec['members']
    assert len(rows) == 224 and rows.keys() == members.keys()
    records, failures = {}, []
    out.mkdir(exist_ok=True)
    if spec.get('resume'):
        slug = spec['resume'].split('/')[1]
        previous, = (p for p in root.rglob('shuffle_donor/donor_variants.csv') if slug in p.parts)
        prior = json.loads((previous.parent/'result.json').read_text())
        assert prior['request_sha256'] == spec['request_sha256'] and prior['split_lock'] == spec['lock']
        with previous.open() as stream:
            for row in csv.DictReader(stream):
                k, a = row['row_id'], row['arm']
                assert a in arms and row['donor_id'] == rows[k]['donor_id'] and row['source_id'] == members[k]['source_id']
                assert (k,a) not in records
                for field in ('donor_target_energy', *METRICS):
                    row[field] = float(row[field]) if row[field] else None
                records[k,a] = row
    with (out/'donor_variants.csv').open('w', newline='', buffering=1) as stream, threadpool_limits(limits=1):
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(records.values())
        for k, item in rows.items():
            todo = [a for a in arms if (k,a) not in records]
            if not todo:
                continue
            if time.monotonic()-started >= spec.get('worker_seconds', 4900):
                break
            try:
                donor = read(item['donor']).astype(np.float64)
                direction = donor - read(item['target'])
                energy = float(np.vdot(direction, direction))
                clean = read(item['clean']).astype(np.float64)
            except (OSError, RuntimeError, ValueError, AssertionError) as error:
                failures.append(dict(row_id=k, arms=todo, error=type(error).__name__, detail=str(error)[:150]))
                continue
            for arm in todo:
                try:
                    correct = read(item['correct'][arm]).astype(np.float64)
                    shuffled = read(item['shuffle'][arm]).astype(np.float64)
                    values = measure(shuffled, correct, donor, clean, direction, energy)
                    assert all(v is None or math.isfinite(v) for v in values.values())
                    row = dict(row_id=k, source_id=members[k]['source_id'], donor_id=item['donor_id'],
                               arm=arm, donor_target_energy=energy, **values)
                    writer.writerow(row)
                    records[k,arm] = row
                except (OSError, RuntimeError, ValueError, AssertionError) as error:
                    failures.append(dict(row_id=k, arm=arm, error=type(error).__name__, detail=str(error)[:150]))
            if len(records) % 100 == 0:
                print('Donor', len(records), 'of', len(rows)*len(arms), flush=True)
    summarize(records, members, arms, out)
    total = len(rows)*len(arms)
    result = dict(status='COMPLETE' if len(records)==total else 'PARTIAL', requested=total, complete=len(records),
                  undefined_projection=sum(r['donor_projection'] is None for r in records.values()),
                  split_lock=spec['lock'], request_sha256=spec['request_sha256'], failures=failures,
                  wall_s=time.monotonic()-started)
    (out/'result.json').write_text(json.dumps(result, allow_nan=False))
