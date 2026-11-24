"""C1-171/177 paired VAL tables. Each row ID is a variant and each eligible track has one vote."""
import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass

import numpy as np

from ext_summary_v35 import ALPHA, ARMS, DRAWS, EFFECTS, H, MODELS, SEED, all_roots, draw_means, independent_effect
from sonic_val_precision_v35 import matched
from sonic_val_eligibility_v35 import ANALYSIS_SHA, AnalysisPopulation, describe
from sonic_native_cache_v35 import EVALUATION_ROSTER


LOCAL_FIELDS = ('d_X_C', 'd_C_C', 'd_Cv_C', 'd_S_C', 'd_S_Cv')
QUARTET_INPUTS = ('x', 'c', 'cv', 's')
LOCAL_ENDPOINTS = ('X', 'C', 'Cv', 'S', 'A', 'B', 'A_minus_B', 'S_minus_X')
ANY_FOCUS_SINGLE = 'any_focus_single'
WEIGHTINGS = ('equal_track_all', 'equal_track_credit_known', 'equal_credit')
TECHNICAL_REASONS = frozenset(('MISSING_OR_NONFINITE','MISSING_IDENTITY','IDENTITY_MISMATCH','MISSING_CV',
                               'MISSING_X_C_OR_S','CLEAN_SEPARATOR_UNAVAILABLE','CROSS_C_BELOW_THRESHOLD',
                               'BOTH_STEMS_BELOW_THRESHOLD','PENDING','UNDEFINED','ERROR'))


def finite(record, field):
    value = record.get(field)
    if value is None or value == '':
        return None
    value = float(value)
    return value if math.isfinite(value) else None


HASH_FIELDS = ('audio_sha256','clean_sha256')


def measurement_hashes(record, fields=HASH_FIELDS):
    """Return normalized SHA-256 identities attached to this observation."""
    values = (record.get(k) for k in fields)
    return tuple(v.lower() if isinstance(v,str) and re.fullmatch('[0-9a-fA-F]{64}',v) else None for v in values)


def identified_quartet_record(record):
    """Keep only identified scalar contributions when combining retries for a shared quartet."""
    identities = record.get('input_sha256')
    hashes = measurement_hashes(identities if isinstance(identities, dict) else {}, QUARTET_INPUTS)
    if all(hashes):
        return dict(record, input_sha256=dict(zip(QUARTET_INPUTS, hashes)))
    fields = (*LOCAL_FIELDS, 'floor')
    placeholder = {k: v for k, v in record.items() if k not in (*fields, 'input_sha256', 'recipe')}
    if any(finite(record, f) is not None for f in fields):
        placeholder['reason'] = 'MISSING_IDENTITY quartet inputs'
    return placeholder


def common_quartet_gap(records):
    """Identify a missing measurement or waveform mismatch across the three instruments."""
    for model, record in zip(MODELS, records):
        missing = [f for f in (*LOCAL_FIELDS, 'floor') if finite(record, f) is None]
        if missing:
            reason = record.get('reason') or record.get('floor_reason') or 'MISSING_OR_NONFINITE ' + ','.join(missing)
            return f'{reason} ({model})'
    if any(r['input_sha256'] != records[0]['input_sha256'] for r in records[1:]):
        return 'IDENTITY_MISMATCH quartet inputs across separators'
    return ''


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
                raise ValueError('Resampled units differ from the multiplicity calculation')
        return values


def group_tracks(roster, values, reasons, credits=None, weighting=WEIGHTINGS[0]):
    if weighting not in WEIGHTINGS or (weighting != 'equal_track_all' and credits is None):
        raise ValueError('Unknown weighting or missing registered credits')
    paired = defaultdict(list)
    for row in roster:
        if row['row_id'] in values:
            paired[row['source_id']].append(row['row_id'])
    def credit(sid):
        return credits[sid]['credited_artist'] if credits is not None else ''
    omitted = {sid for sid in paired if not credit(sid)} if credits is not None else set()
    tracks = {sid:ids for sid,ids in paired.items() if weighting=='equal_track_all' or sid not in omitted}
    units = defaultdict(list)
    unit_of = {sid:credit(sid) if weighting=='equal_credit' else sid for sid in tracks}
    for sid in sorted(tracks):
        units[unit_of[sid]].append(sid)
    track_means = {sid:np.mean([values[k] for k in keys],axis=0) for sid,keys in tracks.items()}
    means = np.asarray([np.mean([track_means[sid] for sid in units[key]],axis=0) for key in sorted(units)])
    members = []
    for row in roster:
        key, sid = row['row_id'], row['source_id']
        n = len(tracks.get(sid, ()))
        included = key in values and sid in tracks
        credit_reason = credits[sid]['reason'] if credits is not None else ''
        reason = reasons.get(key,'')
        if key in values and not included:
            reason = credit_reason
        members.append(dict(row_id=key, source_id=sid, weighting=weighting, credited_artist=credit(sid),
                            credit_reason=credit_reason, finite_paired=key in values,
                            measurement_reason=reasons.get(key,''), included=included, retained_variants_in_track=n,
                            weight=1/(len(units)*len(units[unit_of[sid]])*n) if included else 0., reason=reason))
    retained = sum(map(len,tracks.values()))
    eligible = describe(roster,credits)
    counts = dict(weighting=weighting, resampling_unit='credited_artist' if weighting=='equal_credit' else 'track',
                  n_registered_tracks=eligible['tracks'], n_registered_variants=eligible['variants'],
                  n_eligible_credit_known_tracks=eligible.get('credit_known_tracks'),
                  n_eligible_credit_known_variants=eligible.get('credit_known_variants'),
                  n_eligible_credits=eligible.get('distinct_credits'),
                  n_measurement_missing_variants=len(roster)-len(values),
                  n_primary_tracks=len(paired), n_primary_variants=len(values), n_tracks=len(tracks), n_variants=retained,
                  n_credits=len({credit(s) for s in tracks if credit(s)}) if credits is not None else None,
                  n_missing_credit_tracks=len(omitted) if credits is not None else None,
                  n_missing_credit_variants=sum(len(paired[sid]) for sid in omitted) if credits is not None else None,
                  n_missing_variants=len(roster)-retained)
    if len(means):
        weighted = sum(r['weight']*values[r['row_id']] for r in members if r['included'])
        if not np.allclose(weighted,means.mean(axis=0),rtol=1e-12,atol=2e-12):
            raise ValueError('Explicit row weights differ from nested unit averages')
    return TrackPanel(means,members,counts)


class ValTables:
    """Inputs contain one scalar record per row and arm or separator, all on the registered support."""
    def __init__(self, roster, *, localisation=(), mixture=(), vocal=(), credits=None, common_quartet=False):
        self.credits = credits
        self.population = roster if isinstance(roster,AnalysisPopulation) else AnalysisPopulation(roster)
        self.roster = {r['row_id']:r for r in self.population.rows}
        if credits is not None:
            for r in self.population.rows:
                credit = credits[r['source_id']]
                if bool(credit['credited_artist']) == bool(credit['reason']):
                    raise ValueError('Expected a verified credit or its registered missing reason')
        self.local = self._index(localisation, ('row_id','separator'), identify_quartet=common_quartet)
        self.quartet_gaps = {}
        if common_quartet:
            for row in self._rows(True, None):
                key = row['row_id']
                gap = common_quartet_gap([self.local.get((key, model), {}) for model in MODELS])
                if gap:
                    self.quartet_gaps[key] = gap
        self.mix = self._index(mixture, ('row_id','arm'))
        self.voice = self._index(vocal, ('row_id','arm','separator'))

    def _index(self, records, fields, *, identify_quartet=False):
        result = {}
        metrics = LOCAL_FIELDS+('floor',) if 'arm' not in fields else (('d_to_C',) if 'separator' in fields else ('pq','mel_ssim','mmsnr'))
        paired_metric = 'd_to_C' if 'separator' in fields else 'pq'
        for r in records:
            if not self.population.includes(r['row_id'],r['source_id']):
                continue
            if identify_quartet:
                r = identified_quartet_record(r)
            key = tuple(r[field] for field in fields)
            if r.get('role','held_out_for_design')!='held_out_for_design' or r.get('scoring_support',[0,1320960])!=[0,1320960]:
                raise ValueError('Unexpected VAL role or scoring support')
            if 'separator' in fields and (r['separator'] not in MODELS or r['reference'] != 'z(C)'):
                raise ValueError('Expected the same measurement separator on the clean reference')
            if 'arm' in fields and r['arm'] not in (H, *ARMS):
                raise ValueError('Unexpected frozen arm or blend node')
            if 'arm' in fields:
                hashes = measurement_hashes(r) if finite(r,paired_metric) is not None else (None,None)
                r = dict(r,paired_measurement_hashes=hashes)
            old = result.get(key)
            if old is not None and old.get('release_missing', False) != r.get('release_missing', False):
                # An observed waveform supersedes an earlier release notice, even if a metric failed.
                if r.get('release_missing'):
                    continue
                old = None
            if old is not None and old != r:
                for field in ('recipe','input_sha256'):
                    if field in old and field in r and old[field]!=r[field]:
                        raise ValueError('Conflicting VAL waveform or recipe for the same key')
                if any(a and b and a!=b for a,b in zip(measurement_hashes(old),measurement_hashes(r))):
                    raise ValueError('Conflicting VAL waveform or recipe for the same key')
                merged=dict(old,**r)
                for field,a,b in zip(HASH_FIELDS,measurement_hashes(old),measurement_hashes(r)):
                    if a and not b:
                        merged[field]=a
                for metric in metrics:
                    a,b=finite(old,metric),finite(r,metric)
                    if a is not None and b is not None and a!=b:
                        raise ValueError('Conflicting VAL measurements for the same key')
                    if a is not None:
                        merged[metric]=a
                if 'arm' in fields:
                    # A partial retry can contribute a metric, but a different metric cannot identify its bytes.
                    previous_hashes=old['paired_measurement_hashes']
                    if all(previous_hashes) or (not all(r['paired_measurement_hashes']) and finite(old,paired_metric) is not None):
                        merged['paired_measurement_hashes']=previous_hashes
                if any(finite(merged,metric) is None for metric in metrics):
                    merged['reason']=' | '.join(sorted({v['reason'] for v in (old,r) if v.get('reason')}))
                else:
                    merged['reason']=''
                r=merged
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

    def localise(self, separator, fault=None, *, draws=DRAWS, seed=SEED, weighting=WEIGHTINGS[0], floor=False):
        if separator not in MODELS:
            raise ValueError('Unregistered measurement separator')
        rows = self._rows(True, fault)
        values, reasons = {}, {}
        fields = (*LOCAL_FIELDS,'floor') if floor else LOCAL_FIELDS
        endpoints = ('floor',) if floor else LOCAL_ENDPOINTS
        for row in rows:
            key = row['row_id']
            if key in self.quartet_gaps:
                reasons[key] = self.quartet_gaps[key]
                continue
            record = self.local.get((key,separator), {})
            distances = [finite(record,f) for f in fields]
            missing = [f for f,v in zip(fields,distances) if v is None]
            if missing:
                reasons[key] = record.get('reason') or (record.get('floor_reason') if floor else '') or 'MISSING_OR_NONFINITE ' + ','.join(missing)
                continue
            if floor:
                values[key] = np.array([distances[-1]])
            else:
                x, c, cv, restored, direct_b = distances
                values[key] = np.array([x, c, cv, restored, cv, direct_b, cv-direct_b, restored-x])
        panel = group_tracks(rows, values, reasons, self.credits, weighting)
        samples = panel.bootstrap(draws, seed)
        name = 'vocal' if fault is None else 'vocal_'+fault
        table = []
        if len(samples):
            means = panel.means.mean(axis=0)
            low, high = np.quantile(samples, [.025,.975], axis=0)
        for j, endpoint in enumerate(endpoints):
            table.append(dict(panel=name, separator=separator, reference='z(C)', endpoint=endpoint, **panel.counts,
                              estimate=float(means[j]) if len(samples) else None, ci95_low=float(low[j]) if len(samples) else None,
                              ci95_high=float(high[j]) if len(samples) else None, draws=len(samples), seed=seed))
        return table, panel.membership

    def matched_pq(self, fault=None, *, separator=None, draws=DRAWS, seed=SEED, weighting=WEIGHTINGS[0]):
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
                if is_voice and pq is not None and endpoints[0] is not None:
                    for field,a,b in zip(HASH_FIELDS,mix['paired_measurement_hashes'],record['paired_measurement_hashes']):
                        if not a or not b:
                            missing.append('MISSING_IDENTITY '+arm+'.'+field)
                        elif a!=b:
                            missing.append('IDENTITY_MISMATCH '+arm+'.'+field)
                if pq is None:
                    missing.append('MISSING_OR_NONFINITE '+arm+'.pq'+(' '+mix['reason'] if mix.get('reason') else ''))
                missing.extend('MISSING_OR_NONFINITE '+arm+'.'+f+(' '+record['reason'] if record.get('reason') else '')
                               for f,v in zip(fields,endpoints) if v is None)
                if pq is not None and all(v is not None for v in endpoints):
                    curve.append([pq, *(v*direction for v in endpoints)])
            if missing:
                reasons[key] = ' | '.join(missing)
            else:
                values[key] = np.array(curve)
        panel = group_tracks(rows, values, reasons, self.credits, weighting)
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


def evaluation_tables(roster, *, localisation=(), mixture=(), vocal=(), credits=None, native_x_batches=(),
                      faults=(None,*EFFECTS,ANY_FOCUS_SINGLE), separators=MODELS,
                      analyses=('localisation','mixture','vocal'), draws=DRAWS, seed=SEED, common_quartet=False):
    """Run the registered VAL comparisons and preserve membership for every comparison."""
    if draws < 1 or not set(analyses) <= {'localisation','floor','mixture','vocal'}:
        raise ValueError('Invalid VAL resampling or analysis request')
    from sonic_native_cache_v35 import read_native_batch
    population = roster if isinstance(roster,AnalysisPopulation) else AnalysisPopulation(roster)
    supplied = population.select(mixture)
    mixtures = []
    voices = population.select(vocal)
    locations = population.select(localisation)
    endpoints = {}
    for batch in native_x_batches:
        cached,aliases = read_native_batch(**batch,eligible_row_ids=population.ids)
        mixtures.extend(cached)
        for key,identity in aliases.items():
            if endpoints.setdefault(key,identity)!=identity:
                raise ValueError('Conflicting canonical endpoints across VAL releases')
    if native_x_batches:
        for row in supplied:
            key = row['row_id'],row['arm']
            if key[1] not in ('X','S') or all(finite(row,m) is None for m in ('pq','mel_ssim','mmsnr')):
                mixtures.append(row)
                continue
            if key not in endpoints:
                mixtures.append(dict(row_id=key[0],source_id=row['source_id'],arm=key[1],reason='MISSING_REGISTERED_'+key[1]+'_ALIAS'))
            elif (row.get('clean_sha256'),row.get('audio_sha256'))!=endpoints[key]:
                raise ValueError('Mixture '+key[1]+' differs from its frozen blend alias')
            elif key[1]=='S':
                mixtures.append(row)
            # The X values already came from the original, identified C1-174 cache.
    else:
        mixtures.extend(supplied)
    if 'vocal' in analyses and endpoints:
        for record in locations:
            for arm,field in [('X','d_X_C'),('S','d_S_C')]:
                key = record['row_id'],arm
                if key not in endpoints or field not in record:
                    continue
                checksums = record.get('input_sha256') or {}
                if not checksums.get('c') or not checksums.get(arm.lower()):
                    voices.append(dict(row_id=key[0],source_id=record['source_id'],arm=arm,separator=record['separator'],
                                       reference=record['reference'],d_to_C=None,reason='MISSING_IDENTITY '+arm+' localisation input'))
                    continue
                if (checksums['c'],checksums[arm.lower()])!=endpoints[key]:
                    raise ValueError('Localisation waveform differs from the frozen blend endpoint')
                voices.append(dict(row_id=key[0],source_id=record['source_id'],arm=arm,separator=record['separator'],
                                   reference=record['reference'],d_to_C=record[field],
                                   clean_sha256=checksums['c'],audio_sha256=checksums[arm.lower()],
                                   reason=(record.get('reason') or '') if record[field] is None else ''))
    producer = ValTables(population,localisation=locations,mixture=mixtures,vocal=voices,credits=credits)
    tables = {'localisation':[], 'floors':[], 'matched':[], 'membership':[], 'coverage':[]}
    shared = None
    if common_quartet:
        if 'localisation' not in analyses:
            raise ValueError('Shared quartet estimates require localisation')
        shared = ValTables(population, localisation=locations, credits=credits, common_quartet=True)
        tables.update(common_localisation=[], common_floors=[])
    def add(kind, label, output):
        summary, membership = output
        manifests = dict(execution_manifest_sha256=EVALUATION_ROSTER,analysis_manifest_sha256=ANALYSIS_SHA)
        tables[kind].extend(dict(r,**manifests) for r in summary)
        cell = summary[0]
        comparison = dict(analysis=label,panel=cell['panel'],separator=cell['separator'])
        tables['membership'].extend(dict(**comparison,**r) for r in membership)
        # Keep original per-row reasons private. Public coverage only carries known technical codes.
        missing_codes = Counter()
        for r in membership:
            if not r['finite_paired']:
                codes = TECHNICAL_REASONS.intersection(r['measurement_reason'].replace('|',' ').split())
                missing_codes.update(codes or {'MEASUREMENT_UNAVAILABLE'})
        tables['coverage'].append(dict(**comparison,weighting=cell['weighting'],**manifests,
            eligible_tracks=cell['n_registered_tracks'],eligible_variants=cell['n_registered_variants'],
            eligible_credit_known_tracks=cell['n_eligible_credit_known_tracks'],
            eligible_credit_known_variants=cell['n_eligible_credit_known_variants'],eligible_credits=cell['n_eligible_credits'],
            finite_paired_tracks=cell['n_primary_tracks'],finite_paired_variants=cell['n_primary_variants'],
            missing_measurement_variants=cell['n_measurement_missing_variants'],rows_by_missing_reason=dict(sorted(missing_codes.items())),
            finite_missing_credit_tracks=cell['n_missing_credit_tracks'],finite_missing_credit_variants=cell['n_missing_credit_variants'],
            retained_tracks=cell['n_tracks'],retained_variants=cell['n_variants'],retained_credits=cell['n_credits']))
    for weighting in WEIGHTINGS if credits is not None else WEIGHTINGS[:1]:
        options = dict(draws=draws,seed=seed,weighting=weighting)
        for fault in faults:
            if 'mixture' in analyses and fault != ANY_FOCUS_SINGLE:
                add('matched','mix_primary',producer.matched_pq(fault,**options))
            for separator in separators:
                if 'localisation' in analyses:
                    add('localisation','localisation',producer.localise(separator,fault,**options))
                if 'floor' in analyses:
                    add('floors','separator_floor',producer.localise(separator,fault,floor=True,**options))
                if shared is not None:
                    add('common_localisation','common_localisation',shared.localise(separator,fault,**options))
                    add('common_floors','common_separator_floor',shared.localise(separator,fault,floor=True,**options))
                if 'vocal' in analyses:
                    add('matched','vocal_method',producer.matched_pq(fault,separator=separator,**options))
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
                writer.writerow({k:json.dumps(v,separators=(',',':')) if isinstance(v,(list,dict)) else v for k,v in row.items()})
        tmp.replace(target)
    return tables
