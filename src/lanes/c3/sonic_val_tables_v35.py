"""C1-171/177 paired VAL tables. Each row ID is a variant and each eligible track has one vote."""
import math
from collections import defaultdict
from dataclasses import dataclass

import numpy as np

from ext_summary_v35 import ALPHA, ARMS, DRAWS, EFFECTS, H, MODELS, SEED, all_roots, draw_means, independent_effect
from sonic_val_precision_v35 import matched


LOCAL_FIELDS = ('d_X_C', 'd_C_C', 'd_Cv_C', 'd_S_C', 'd_S_Cv')
LOCAL_ENDPOINTS = ('X', 'C', 'Cv', 'S', 'A', 'B', 'A_minus_B', 'S_minus_X')
ANY_FOCUS_SINGLE = 'any_focus_single'


def finite(record, field):
    value = record.get(field)
    if value is None or value == '':
        return None
    value = float(value)
    return value if math.isfinite(value) else None


@dataclass
class TrackPanel:
    means: np.ndarray
    membership: list
    counts: dict

    def bootstrap(self, draws, seed):
        n = len(self.means)
        if not n:
            return np.empty((0, *self.means.shape[1:]))
        index = np.random.default_rng(seed).integers(n, size=(draws, n))
        values = draw_means(self.means, index)
        for start in range(0, draws, 64):
            direct = self.means[index[start:start+64]].mean(axis=1)
            if not np.allclose(direct, values[start:start+64], rtol=1e-12, atol=2e-12):
                raise ValueError('Resampled complete tracks differ from the multiplicity calculation')
        return values


def group_tracks(roster, values, reasons):
    groups = defaultdict(list)
    for row in roster:
        key = row['row_id']
        if key in values:
            groups[row['source_id']].append(key)
    means = np.asarray([np.mean([values[key] for key in groups[sid]], axis=0) for sid in sorted(groups)])
    members = []
    for row in roster:
        key, sid = row['row_id'], row['source_id']
        n = len(groups.get(sid, ()))
        included = key in values
        members.append(dict(row_id=key, source_id=sid, included=included, retained_variants_in_track=n,
                            weight=1 / (len(groups)*n) if included else 0.0,
                            reason='' if included else reasons[key]))
    counts = dict(n_registered_tracks=len({r['source_id'] for r in roster}), n_registered_variants=len(roster),
                  n_tracks=len(groups), n_variants=len(values), n_missing_variants=len(roster)-len(values))
    if len(means):
        weighted = sum(r['weight']*values[r['row_id']] for r in members if r['included'])
        if not np.allclose(weighted, means.mean(axis=0), rtol=1e-12, atol=2e-12):
            raise ValueError('Explicit row weights differ from equal-track averages')
    return TrackPanel(means, members, counts)


class ValTables:
    """Inputs contain one scalar record per row and arm or separator, all on the registered support."""
    def __init__(self, roster, *, localisation=(), mixture=(), vocal=()):
        self.roster = {}
        for r in roster:
            key = r['row_id']
            if (key in self.roster or r['design_role'] != 'held_out_for_design' or r['inner_split'] != 'val'
                    or not key.startswith(r['source_id']+'_deg')):
                raise ValueError('Unexpected or duplicate registered VAL row')
            self.roster[key] = r
        self.local = self._index(localisation, ('row_id','separator'))
        self.mix = self._index(mixture, ('row_id','arm'))
        self.voice = self._index(vocal, ('row_id','arm','separator'))

    def _index(self, records, fields):
        result = {}
        for r in records:
            row = self.roster.get(r['row_id'])
            key = tuple(r[field] for field in fields)
            if row is None or row['source_id'] != r['source_id']:
                raise ValueError('Unknown or mismatched VAL measurement')
            if key in result:
                if result[key] != r:
                    raise ValueError('Conflicting VAL measurements for the same key')
                continue
            if 'separator' in fields and (r['separator'] not in MODELS or r['reference'] != 'z(C)'):
                raise ValueError('Expected the same measurement separator on the clean reference')
            if 'arm' in fields and r['arm'] not in (H, *ARMS):
                raise ValueError('Unexpected frozen arm or blend node')
            result[key] = r
        return result

    def _rows(self, vocal, fault):
        if fault == ANY_FOCUS_SINGLE:
            if not vocal:
                raise ValueError('The registered single-fault union is a vocal panel')
            allowed = set(EFFECTS)
        elif fault is None or fault in EFFECTS:
            allowed = {fault} if fault is not None else {None, *EFFECTS}
        else:
            raise ValueError('Unregistered single fault')
        return [r for _,r in sorted(self.roster.items()) if r['focus_union']
                and (not vocal or r['vocal_label']=='vocal')
                and r['focus_fault'] in allowed]

    def localise(self, separator, fault=None, *, draws=DRAWS, seed=SEED):
        if separator not in MODELS:
            raise ValueError('Unregistered measurement separator')
        rows = self._rows(True, fault)
        values, reasons = {}, {}
        for row in rows:
            key = row['row_id']
            record = self.local.get((key,separator), {})
            distances = [finite(record,f) for f in LOCAL_FIELDS]
            missing = [f for f,v in zip(LOCAL_FIELDS,distances) if v is None]
            if missing:
                reasons[key] = record.get('reason') or 'MISSING_OR_NONFINITE ' + ','.join(missing)
                continue
            x, c, cv, restored, direct_b = distances
            values[key] = np.array([x, c, cv, restored, cv, direct_b, cv-direct_b, restored-x])
        panel = group_tracks(rows, values, reasons)
        samples = panel.bootstrap(draws, seed)
        name = 'vocal' if fault is None else 'vocal_'+fault
        table = []
        if len(samples):
            means = panel.means.mean(axis=0)
            low, high = np.quantile(samples, [.025,.975], axis=0)
        for j, endpoint in enumerate(LOCAL_ENDPOINTS):
            table.append(dict(panel=name, separator=separator, reference='z(C)', endpoint=endpoint, **panel.counts,
                              estimate=float(means[j]) if len(samples) else None, ci95_low=float(low[j]) if len(samples) else None,
                              ci95_high=float(high[j]) if len(samples) else None, draws=len(samples), seed=seed))
        return table, panel.membership

    def matched_pq(self, fault=None, *, separator=None, draws=DRAWS, seed=SEED):
        if separator is not None and separator not in MODELS:
            raise ValueError('Unregistered measurement separator')
        is_voice = separator is not None
        rows = self._rows(is_voice, fault)
        fields = ('d_to_C',) if is_voice else ('mel_ssim','mmsnr')
        direction = -1 if is_voice else 1
        values, reasons = {}, {}
        for row in rows:
            key = row['row_id']
            missing, curve = [], []
            for arm in (H, *ARMS):
                mix = self.mix.get((key,arm), {})
                record = self.voice.get((key,arm,separator), {}) if is_voice else mix
                pq = finite(mix,'pq')
                endpoints = [finite(record,f) for f in fields]
                if pq is None:
                    missing.append(arm+'.pq')
                missing.extend(arm+'.'+f for f,v in zip(fields,endpoints) if v is None)
                if pq is not None and all(v is not None for v in endpoints):
                    curve.append([pq, *(v*direction for v in endpoints)])
            if missing:
                reasons[key] = 'MISSING_OR_NONFINITE '+','.join(missing)
            else:
                values[key] = np.array(curve)
        panel = group_tracks(rows, values, reasons)
        boot = panel.bootstrap(draws, seed)
        name = ('vocal' if fault is None else 'vocal_'+fault) if is_voice else (fault or 'focus_union')
        root_alphas, plateaus = [], []
        if len(boot):
            mean = panel.means.mean(axis=0)
            target = float(mean[0,0])
            root_alphas = sorted({round(float(ALPHA[i]*(1-t)+ALPHA[i+1]*t),12) for i,t in all_roots(mean)})
            pq_grid = mean[1:,0]
            plateaus = [[float(ALPHA[i]),float(ALPHA[i+1])] for i,(a,b) in enumerate(zip(pq_grid,pq_grid[1:]))
                        if abs(a-b)<=1e-12 and abs(target-a)<=1e-12]
            point = independent_effect(mean)
            effects = matched(boot)
            k4 = np.array([independent_effect(curve) for curve in boot])
            if not np.allclose(k4,effects,rtol=0,atol=2e-10,equal_nan=True):
                raise ValueError('Independent all-crossing readback differs')
        table = []
        for j, field in enumerate(fields):
            valid = effects[np.isfinite(effects[:,j]),j] if len(boot) else np.empty(0)
            low, high = np.quantile(valid,[.025,.975]) if len(valid) else (None,None)
            estimate = float(point[j]) if len(boot) and root_alphas else None
            candidate = float(mean[0,j+1]*direction) if len(boot) else None
            table.append(dict(panel=name, separator=separator, endpoint=field, reference='z(C)' if is_voice else 'C',
                              **panel.counts, matching_pq=target if len(boot) else None, hc1_endpoint=candidate,
                              best_blend_endpoint=candidate-estimate*direction if estimate is not None else None,
                              oriented_effect=estimate, alpha_roots=root_alphas, alpha_plateaus=plateaus,
                              ci95_low=None if low is None else float(low), ci95_high=None if high is None else float(high),
                              n_cross=len(valid), n_missing_intersection=len(boot)-len(valid), n_positive=int(np.sum(valid>0)),
                              win_fraction_all_draws=float(np.sum(valid>0))/len(boot) if len(boot) else None,
                              draws=len(boot), seed=seed))
        return table, panel.membership


def evaluation_tables(roster, *, localisation=(), mixture=(), vocal=(), faults=(None,*EFFECTS,ANY_FOCUS_SINGLE), separators=MODELS,
                      analyses=('localisation','mixture','vocal'), draws=DRAWS, seed=SEED):
    """Run the registered VAL comparisons and preserve membership for every comparison."""
    if draws < 1 or not set(analyses) <= {'localisation','mixture','vocal'}:
        raise ValueError('Invalid VAL resampling or analysis request')
    producer = ValTables(roster,localisation=localisation,mixture=mixture,vocal=vocal)
    tables = {'localisation':[], 'matched':[], 'membership':[]}
    def add(kind, label, output):
        summary, membership = output
        tables[kind].extend(summary)
        tables['membership'].extend(dict(analysis=label,panel=summary[0]['panel'],separator=summary[0]['separator'],**r)
                                    for r in membership)
    for fault in faults:
        if 'mixture' in analyses and fault != ANY_FOCUS_SINGLE:
            add('matched','mix_primary',producer.matched_pq(fault,draws=draws,seed=seed))
        for separator in separators:
            if 'localisation' in analyses:
                add('localisation','localisation',producer.localise(separator,fault,draws=draws,seed=seed))
            if 'vocal' in analyses:
                add('matched','vocal_method',producer.matched_pq(fault,separator=separator,draws=draws,seed=seed))
    return tables


def write_registered_tables(out, roster, **inputs):
    """Write VAL estimates and the exact row weights used by each comparison."""
    import csv
    import json
    from pathlib import Path
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    tables = evaluation_tables(roster, **inputs)
    for name, rows in tables.items():
        if not rows:
            continue
        target = out / (name+'.csv')
        tmp = target.with_suffix('.tmp')
        with tmp.open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
            writer.writeheader()
            for row in rows:
                writer.writerow({k:json.dumps(v,separators=(',',':')) if isinstance(v,list) else v for k,v in row.items()})
        tmp.replace(target)
    return tables
