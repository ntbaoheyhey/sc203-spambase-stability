"""C1-236 paired A−F and B−F contrasts on the previously released SonicMaster vocal sample."""
import csv
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np


PANELS = (('vocal', None), ('vocal_any_focus_single', 'any_focus_single'))
WEIGHTINGS = ('equal_track_all', 'equal_credit')
EFFECTS = ('A_minus_F', 'B_minus_F')


def member_digest(pairs):
    data = json.dumps(sorted(pairs), separators=(',', ':')).encode()
    return hashlib.sha256(data).hexdigest()


def original_levels(paths, population, models):
    """Read the original slots again, independently of ValTables and its common-sample index."""
    by_variant = defaultdict(dict)
    for path in paths:
        with path.open() as stream:
            for r in map(json.loads, stream):
                key, sid, model = r['row_id'], r['source_id'], r['separator']
                if not population.includes(key, sid):
                    continue
                if model not in models or r['reference'] != 'z(C)' or model in by_variant[key]:
                    raise ValueError('Unexpected or duplicated original quartet slot')
                fields = ('d_X_C', 'd_C_C', 'd_Cv_C', 'd_S_C', 'd_S_Cv', 'floor')
                if any(r.get(f) is None or not math.isfinite(float(r[f])) for f in fields):
                    continue
                ids = r.get('input_sha256') or {}
                hashes = tuple(ids.get(f) for f in ('x', 'c', 'cv', 's'))
                if not all(isinstance(h, str) and len(h)==64 and all(c in '0123456789abcdefABCDEF' for c in h)
                           for h in hashes):
                    continue
                by_variant[key][model] = (tuple(h.lower() for h in hashes), [r['d_Cv_C'], r['d_S_Cv'], r['floor']])
    return {key: np.array([slots[m][1] for m in models], dtype=float)
            for key, slots in by_variant.items() if set(slots)==set(models) and len({v[0] for v in slots.values()})==1}


def independent_bootstrap(levels, pairs, credits, weighting, draws, seed):
    """Resample absolute A, B and F together, then subtract F in each draw."""
    tracks = defaultdict(list)
    for key, sid in sorted(pairs):
        tracks[sid].append(levels[key])
    units = defaultdict(list)
    for sid in sorted(tracks):
        unit = credits[sid]['credited_artist'] if weighting=='equal_credit' else sid
        if not unit:
            raise ValueError('Unknown artist in the credited bootstrap')
        units[unit].append(np.mean(tracks[sid], axis=0))
    original = np.stack([np.mean(units[k], axis=0) for k in sorted(units)])
    rng = np.random.default_rng(seed)
    samples = np.empty((draws, original.shape[1], 2))
    for start in range(0, draws, 128):
        count = min(128, draws-start)
        idx = rng.integers(len(original), size=(count, len(original)))
        means = original[idx].mean(axis=1)
        samples[start:start+count] = means[:, :, :2] - means[:, :, 2:]
    return original.mean(axis=0), samples


def compute(spec, paths, parent_members):
    from sonic_val_eligibility_v35 import AnalysisPopulation
    from sonic_val_tables_v35 import MODELS, ValTables, group_tracks

    population = AnalysisPopulation(spec['roster'], spec['analysis_row_ids'])
    raw = []
    for path in paths:
        with path.open() as stream:
            batch = population.select(map(json.loads, stream))
        if any(r.get('recipe') != spec['recipe'] for r in batch):
            raise ValueError('Unexpected measurement recipe')
        raw.extend(batch)
    credits, draws, seed = spec['credits'], spec['draws'], spec['seed']
    producer = ValTables(population, localisation=raw, credits=credits, common_quartet=True)
    levels = original_levels(paths, population, MODELS)
    summary, members, checks = [], [], []
    for panel, fault in PANELS:
        rows = producer._rows(True, fault)
        parent_all = parent_members['localisation', panel, 'equal_track_all']
        values = {}
        for row in rows:
            key = row['row_id']
            if (key, row['source_id']) not in parent_all or key in producer.quartet_gaps:
                continue
            records = [producer.local[key, model] for model in MODELS]
            values[key] = np.array([r[field]-r['floor'] for r in records for field in ('d_Cv_C','d_S_Cv')])
        for weighting in WEIGHTINGS:
            grouped = group_tracks(rows, values, producer.quartet_gaps, credits, weighting)
            retained = [r for r in grouped.membership if r['included']]
            used = {(r['row_id'],r['source_id']) for r in retained}
            original_members = parent_members['separator_floor', panel, weighting]
            direct_members = {(k,s) for k,s in original_members if k in levels}
            if used != direct_members or not used:
                raise ValueError('Direct and primary joins differ or the registered panel is empty')
            original_mean, direct = independent_bootstrap(levels, direct_members, credits, weighting, draws, seed)
            point = grouped.means.mean(axis=0).reshape(len(MODELS), 2)
            bootstrap = grouped.bootstrap(draws, seed).reshape(draws, len(MODELS), 2)
            bounds = np.quantile(bootstrap, [.025,.975], axis=0)
            direct_point = original_mean[:,:2]-original_mean[:,2:]
            direct_bounds = np.quantile(direct, [.025,.975], axis=0)
            for primary, replay in ((point,direct_point),(bootstrap,direct),(bounds,direct_bounds)):
                np.testing.assert_allclose(primary, replay, rtol=1e-12, atol=2e-12)
            common = dict(panel=panel, weighting=weighting, resampling_unit=grouped.counts['resampling_unit'],
                          n_tracks=grouped.counts['n_tracks'], n_variants=len(used), n_artists=grouped.counts['n_credits'],
                          n_units=len(grouped.means), parent_variants=len(original_members),
                          membership_sha256=member_digest(used))
            checks.append(dict(common, parent_membership_match=used==original_members,
                               draw_values_checked=bootstrap.size,
                               max_abs_draw_difference=float(np.max(np.abs(bootstrap-direct)))))
            for r in retained:
                members.append(dict(panel=panel, weighting=weighting, **{k:r[k] for k in ('row_id','source_id','credited_artist','weight')}))
            for i, model in enumerate(MODELS):
                for j, effect in enumerate(EFFECTS):
                    summary.append(dict(common, separator=model, contrast=effect, reference='z(C)', scale='v29',
                                        stage_mean=float(original_mean[i,j]), floor_mean=float(original_mean[i,2]),
                                        estimate=float(point[i,j]), ci95_low=float(bounds[0,i,j]), ci95_high=float(bounds[1,i,j]),
                                        draws=draws, seed=seed))
    return summary, members, checks


def write_csv(path, rows):
    with path.open('w', newline='') as out:
        writer = csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def main(spec, out):
    cwd = Path.cwd()
    root = cwd.parent/'input'
    if cwd != Path(cwd.anchor)/'kaggle'/'working' or not root.is_dir():
        raise RuntimeError('Original floor measurements are read on private Kaggle')
    for name, text in spec.pop('files').items():
        if Path(name).name != name:
            raise ValueError('Unexpected runtime module name')
        Path(name).write_text(text)
    sys.path.insert(0,str(cwd))
    from sonic_release_k4_v35 import common_membership, digest
    from sonic_val_private_tables_v35 import mounted
    parent = mounted(root, spec['parent']['ref'], 'val_tables/status.json').parent
    for name, expected in spec['parent_files'].items():
        if digest(parent/name) != expected:
            raise ValueError('Original C1-233 table differs at '+name)
    k4 = mounted(root,spec['k4']['ref'],'val_release_check/check.json')
    if digest(k4)!=spec['k4']['check_sha256'] or json.loads(k4.read_bytes())['status']!='MATCH':
        raise ValueError('Unexpected C1-233 K4 result')
    paths = []
    for source in spec['streams']:
        path = mounted(root,source['ref'],source['path'])
        status = path.with_name('status.json')
        if digest(status)!=spec['stream_status'][source['ref']] or json.loads(status.read_bytes())['ref']!=source['ref']:
            raise ValueError('Original quartet source differs')
        paths.append(path)
    summary, members, checks = compute(spec,paths,common_membership(parent/'membership.csv'))
    with (parent/'localisation.csv').open(newline='') as loc, (parent/'floors.csv').open(newline='') as floors:
        original = {(r['panel'],r['weighting'],r['separator'],r['endpoint']):r for stream in (loc,floors)
                    for r in csv.DictReader(stream)}
    for r in summary:
        if r['n_variants']==r['parent_variants']:
            key = r['panel'],r['weighting'],r['separator']
            endpoint = 'A' if r['contrast']=='A_minus_F' else 'B'
            for field,term in (('stage_mean',endpoint),('floor_mean','floor')):
                np.testing.assert_allclose(r[field],float(original[(*key,term)]['estimate']),rtol=1e-12,atol=2e-12)
    out.mkdir(exist_ok=True)
    write_csv(out/'membership.csv',members)
    write_csv(out/'stage_minus_floor.csv',summary)
    status = {k:spec[k] for k in ('ref','request','decision_commit','parent','k4','recipe','analysis_manifest_sha256',
                                    'credit_sha256','draws','seed','stream_status')}
    status.update(status='MATCH',version=1,groups=checks,rows=len(summary),member_rows=len(members),
                  membership_sha256=digest(out/'membership.csv'),result_sha256=digest(out/'stage_minus_floor.csv'))
    (out/'status.json').write_text(json.dumps(status,indent=2,allow_nan=False)+'\n')
