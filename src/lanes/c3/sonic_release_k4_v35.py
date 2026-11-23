"""Post-selection numerical readback of the registered private SonicMaster VAL tables."""

import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def aggregate_rows(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


def cell_key(row):
    fields = ('analysis', 'panel', 'separator', 'weighting', 'endpoint', 'row_id')
    return tuple(row.get(field, '') for field in fields)


def compare_tables(parent, replay, row_count):
    left_sha, right_sha = digest(parent), digest(replay)
    largest = 0.0
    if left_sha != right_sha:
        original = {cell_key(row): row for row in aggregate_rows(parent)}
        checked = set()
        for row in aggregate_rows(replay):
            key = cell_key(row)
            expected = original.get(key)
            if expected is None or key in checked or expected.keys() != row.keys():
                raise ValueError(f'{parent.name} identities differ on replay')
            checked.add(key)
            for field, value in row.items():
                old = expected[field]
                if old == value:
                    continue
                if old[:1] in ['{', '['] and json.loads(old) == json.loads(value):
                    continue
                try:
                    a, b = float(old), float(value)
                except ValueError:
                    raise ValueError(f'{parent.name} differs in {field}') from None
                if not math.isclose(a, b, rel_tol=1e-12, abs_tol=2e-10):
                    raise ValueError(f'{parent.name} numerical difference in {field}')
                largest = max(largest, abs(a-b))
        if len(checked) != row_count or checked != original.keys():
            raise ValueError(f'{parent.name} sample or row count differs')
    else:
        with parent.open(newline='') as stream:
            if sum(1 for _ in csv.DictReader(stream)) != row_count:
                raise ValueError(f'{parent.name} disagrees with its original status')
    return dict(rows=row_count, parent_sha256=left_sha, replay_sha256=right_sha,
                max_absolute_numerical_difference=largest)


MODELS = ('htdemucs', 'scnet_small', 'melband_kj')
ENDPOINTS = ('X', 'C', 'Cv', 'S', 'A', 'B', 'A_minus_B', 'S_minus_X', 'floor')


def common_membership(path):
    groups = defaultdict(lambda: defaultdict(set))
    with path.open(newline='') as stream:
        for row in csv.DictReader(stream):
            if row['analysis'] not in ('localisation', 'separator_floor', 'vocal_method'):
                continue
            key = row['analysis'], row['panel'], row['weighting']
            members = groups[key][row['separator']]
            if row['included'] == 'True':
                members.add((row['row_id'], row['source_id']))
    common = {}
    for key, members in groups.items():
        if set(members) != set(MODELS) or any(members[m] != members[MODELS[0]] for m in MODELS):
            raise ValueError(f'Separators have different paired rows on {key}')
        common[key] = members[MODELS[0]]
    for (analysis, panel, weighting), members in common.items():
        quartet = common['localisation', panel, weighting]
        if analysis == 'separator_floor' and members != quartet:
            raise ValueError('The floor and quartet use different rows')
        if analysis == 'vocal_method' and not members <= quartet:
            raise ValueError('Method-vocal rows lack a common endpoint pair')
    return common


def check_quartet(inputs, locate, root, parent, memberships):
    import numpy as np

    eligible = set(inputs['analysis_row_ids'])
    roster = {r['row_id']: r for r in inputs['roster'] if r['row_id'] in eligible}
    measured = {}
    for source in inputs['streams']:
        if source['kind'] != 'localisation':
            continue
        with locate(root, source['ref'], source['path']).open() as stream:
            for row in map(json.loads, stream):
                key = row['row_id']
                if key not in eligible:
                    continue
                model = row['separator']
                if (row['source_id'] != roster[key]['source_id'] or row['reference'] != 'z(C)'
                        or model not in MODELS or (key, model) in measured):
                    raise ValueError('Unexpected original quartet component')
                x, clean, cv, restored, direct = (row[k] for k in ('d_X_C', 'd_C_C', 'd_Cv_C', 'd_S_C', 'd_S_Cv'))
                if not all(v is not None and math.isfinite(v) for v in (x, clean, cv, restored, direct, row['floor'])):
                    continue
                measured[key, model] = [x, clean, cv, restored, cv, direct, cv-direct, restored-x, row['floor']]

    expected = {}
    for table in ('localisation', 'floors'):
        for row in aggregate_rows(parent / (table + '.csv')):
            k = row['panel'], row['weighting'], row['separator'], row['endpoint']
            if k in expected:
                raise ValueError('Duplicate registered quartet summary')
            expected[k] = row

    checked = set()
    largest = 0.0
    for (analysis, panel, weighting), members in memberships.items():
        if analysis != 'localisation':
            continue
        within_track = defaultdict(list)
        for key, sid in sorted(members):
            within_track[sid].append([measured[key, m] for m in MODELS])
        units = defaultdict(list)
        for sid, rows in sorted(within_track.items()):
            unit = inputs['credits'][sid]['credited_artist'] if weighting == 'equal_credit' else sid
            if not unit:
                raise ValueError('Missing resampling unit')
            units[unit].append(np.mean(rows, axis=0))
        values = np.asarray([np.mean(units[unit], axis=0) for unit in sorted(units)])
        if not len(values):
            raise ValueError('Unexpected empty quartet panel in this release')
        draws = inputs['draws']
        rng = np.random.default_rng(inputs['seed'])
        sample = np.empty((draws, len(MODELS), len(ENDPOINTS)))
        for start in range(0, draws, 128):
            size = min(128, draws-start)
            index = rng.integers(len(values), size=(size, len(values)))
            sample[start:start+size] = values[index].mean(axis=1)
        summary = (values.mean(axis=0), *np.quantile(sample, [.025, .975], axis=0))
        for i, model in enumerate(MODELS):
            for j, endpoint in enumerate(ENDPOINTS):
                key = panel, weighting, model, endpoint
                published = expected[key]
                if (int(published['n_tracks']) != len(within_track) or int(published['n_variants']) != len(members)
                        or int(published['draws']) != draws or int(published['seed']) != inputs['seed']):
                    raise ValueError('Quartet denominator or bootstrap definition differs')
                for field, actual in zip(('estimate', 'ci95_low', 'ci95_high'), summary):
                    delta = abs(float(published[field])-float(actual[i, j]))
                    largest = max(largest, delta)
                    if delta > 2e-10:
                        raise ValueError(f'Independent quartet bootstrap differs for {key}, {field}')
                checked.add(key)
    if checked != expected.keys():
        raise ValueError('Incomplete independent quartet readback')
    return dict(components=len(measured), summaries=len(checked), point_and_interval_values=3*len(checked),
                max_absolute_difference=largest)


def verify_release(config, out, run_parent, locate):
    """Replay the exact parent inputs. Only aggregate checks leave its private input environment."""
    cwd = Path.cwd()
    root = cwd.parent / 'input'
    if cwd != Path(cwd.anchor, 'kaggle', 'working') or not root.is_dir():
        raise RuntimeError('Original VAL measurements are read on private Kaggle')
    inputs = config['parent_spec']
    if inputs['ref'] != config['parent'] or inputs['draws'] != 10000 or inputs['seed'] != 20261120:
        raise ValueError('Unexpected registered input, bootstrap length or seed')
    parent = locate(root, config['parent'], 'val_tables/status.json').parent
    for name, expected in config['parent_digests'].items():
        if digest(parent / name) != expected:
            raise ValueError(f'Original parent digest differs for {name}')
    status = json.loads((parent/'status.json').read_bytes())
    if status['status'] != 'COMPLETE' or status['analysis_manifest_sha256'] != inputs['analysis_manifest_sha256']:
        raise ValueError('Parent did not complete on the registered analysis rows')
    with TemporaryDirectory(dir=cwd) as tmp:
        replay = Path(tmp) / 'val_tables'
        run_parent(dict(inputs), replay)
        observed = json.loads((replay/'status.json').read_bytes())
        if observed != status:
            raise ValueError('Original stream identities or component counts changed')
        checked = {}
        for name, count in status['summary_rows'].items():
            if count:
                f = name + '.csv'
                checked[name] = compare_tables(parent/f, replay/f, count)
        # Per-variant rows and their weights stay on the worker.
        private_row_count = checked.pop('membership')['rows']
        common_counts = []
        quartet = None
        if config['scope'] == 'vocal':
            common = common_membership(replay/'membership.csv')
            quartet = check_quartet(inputs, locate, root, parent, common)
            for (analysis, panel, weighting), members in sorted(common.items()):
                common_counts.append(dict(analysis=analysis, panel=panel, weighting=weighting,
                                          tracks=len({s for _,s in members}), variants=len(members)))
    out.mkdir(parents=True, exist_ok=True)
    result = dict(status='MATCH', ref=config['ref'], version=1, scope=config['scope'],
                  decision_commit=config['decision_commit'], parent=config['parent'], parent_version=1,
                  parent_source_sha256=config['parent_source_sha256'], parent_status_sha256=config['parent_digests']['status.json'],
                  analysis_manifest_sha256=inputs['analysis_manifest_sha256'], credit_sha256=inputs['credit_sha256'],
                  streams=len(inputs['streams']), draws=inputs['draws'], seed=inputs['seed'],
                  eligible_method_components=observed['eligible_method_components_verified'],
                  execution_checkpoint_components=observed['execution_checkpoint_components'],
                  membership_rows_checked=private_row_count, aggregate_tables=checked,
                  independent_quartet=quartet, common_support=common_counts)
    (out/'check.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
