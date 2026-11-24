"""C1-174 primary endpoints and outcome-free collection for the private X cache."""
import csv
import hashlib
import json
import math
from pathlib import Path

METRICS = {'pq':'pq', 'mel_ssim':'fidelity', 'mmsnr':'fidelity'}
EVALUATION_ROSTER = '62b453c08515a07e2335814fbb8b957de8bcc230275d43e95a6ddaafe4413c37'
NATIVE_SCORER = '44795ceac8a5547fdc9b3b2529febc11eec2acff76e0021a0b973cb47181da98'
BLEND_FREEZE = '314f0566aab60d1fef38d19a3b8d8a14ba8e7362'


def fidelity(namespace, candidate, reference, multi_mel_snr):
    import numpy as np
    # The frozen scalar routine passes these two log-mel arrays to compute_ssim.
    a=namespace['logmel'](candidate.astype(np.float64))
    b=namespace['logmel'](reference.astype(np.float64))
    ssim=namespace['MEL']['compute_ssim'](a,b)
    return dict(mel_ssim=float(ssim), mmsnr=multi_mel_snr(reference.T,candidate.T,44100)['value'])


def identity(item, population):
    return dict(role=population['role'], source_id=item['source_id'], arm='X', scoring_support=[0,1320960],
                x=item['x'],c=item['c'],scorer_sha256=population['scorer_sha256'])


def read_native_batch(cache_dir, stage_path, shared_path, blend_paths, *, eligible_row_ids=None):
    """Read cached X scores and the clean/arm identities for each released S/X endpoint."""
    cache = Path(cache_dir)
    status = json.loads((cache/'status.json').read_bytes())
    population = status['population']
    stage_bytes = Path(stage_path).read_bytes()
    stage_digest = hashlib.sha256(stage_bytes).hexdigest()
    stage = json.loads(stage_bytes)
    shared = json.loads(Path(shared_path).read_bytes())
    support = [0, 1320960]
    role = 'held_out_for_design'
    if (status['release'] != 'C1-174' or status['version'] != 1
            or population['candidate'] != 'X' or population['scorer_sha256'] != NATIVE_SCORER
            or population['roster_sha256'] != EVALUATION_ROSTER or shared['roster_sha256'] != EVALUATION_ROSTER
            or population['stage_ref'] != stage['ref'] or shared['stage_ref'] != stage['ref']
            or population['stage_sha256'] != stage_digest or shared['stage_sha256'] != stage_digest
            or any(m['role'] != role for m in (population, stage, shared))
            or any(m['scoring_support'] != support for m in (status, stage, shared))
            or stage['revision'] != population['revision'] or shared['dataset_revision'] != population['revision']
            or stage['version'] != 1 or shared['version'] != 1):
        raise ValueError('X cache and evaluation waveforms have different identities')
    native = {r['row_id']: r for r in stage['rows'] if r['status']=='READY'
              and (eligible_row_ids is None or r['row_id'] in eligible_row_ids)}
    pr5 = {r['row_id']: r for r in shared['rows'] if r['status']=='READY'}
    if any(len(m['rows']) != len({r['row_id'] for r in m['rows']}) for m in (stage,shared)):
        raise ValueError('Duplicate registered input row')
    endpoints = {}
    for path in blend_paths:
        manifest = json.loads(Path(path).read_bytes())
        if (manifest['split'] != 'SONIC_VAL' or manifest['role'] != role or manifest['freeze_commit'] != BLEND_FREEZE
                or manifest['evaluation_roster_sha256'] != EVALUATION_ROSTER
                or manifest['dataset_revision'] != population['revision'] or manifest['scoring_support'] != support):
            raise ValueError('Expected a frozen evaluation blend manifest')
        for row in manifest['rows']:
            key = row['row_id']
            if row['status'] != 'READY' or row['alpha'] not in (0,1) or key not in native:
                continue
            released = pr5.get(key)
            arm = 'X' if row['alpha']==1 else 'S'
            asset = arm.lower()
            if (released is None or released['source_id'] != native[key]['source_id']
                    or row['source_id'] != released['source_id'] or row['alias_of'] != arm
                    or released['x']['sha256'] != native[key]['x']['sha256']
                    or row['audio'] != released[asset] or manifest['source_inputs'][key][asset] != released[asset]):
                raise ValueError(f'Blend {arm} is not the original staged input for {key}')
            endpoints[key,arm] = (native[key]['c']['sha256'],released[asset]['sha256'])
    aliases = {key for key,arm in endpoints if arm=='X'}
    joined = {k:dict(row_id=k,source_id=native[k]['source_id'],arm='X',clean_sha256=endpoints[k,'X'][0],
                     audio_sha256=endpoints[k,'X'][1]) for k in sorted(aliases)}
    with (cache/'records.jsonl').open() as stream:
        for line in stream:
            record = json.loads(line)
            key, component = record['row_id'], record['component']
            if key not in aliases:
                continue
            if (record['arm'] != 'X' or record['recipe'] != status['recipe']
                    or record['input_identity'] != identity(native[key],population)):
                raise ValueError(f'Private X measurement identity differs for {key}')
            fields = [metric for metric,part in METRICS.items() if part==component]
            if not fields or set(record['values']) != set(fields):
                raise ValueError(f'Unexpected native X component for {key}')
            for field in fields:
                value = record['values'][field]
                if value is not None and not math.isfinite(value):
                    value = None
                if field in joined[key] and joined[key][field] != value:
                    raise ValueError(f'Conflicting native X measurements for {key} {field}')
                joined[key][field] = value
    if status['status'] == 'COMPLETE':
        for key,row in joined.items():
            if any(row.get(metric) is None for metric in METRICS):
                raise ValueError(f'Complete private X cache lacks a finite measurement for {key}')
    return list(joined.values()),endpoints


def read_aliased_x(cache_dir, stage_path, shared_path, blend_paths):
    return read_native_batch(cache_dir,stage_path,shared_path,blend_paths)[0]


def coverage(spec, records, errors, out, final):
    counts={k:0 for k in METRICS}
    complete=set()
    sources=set()
    table=[]
    for key,item in spec['rows'].items():
        row=dict(role=spec['population']['role'],row_id=key,source_id=item['source_id'],arm='X',
                 support_start=0,support_stop_exclusive=1320960,scorer_sha256=spec['population']['scorer_sha256'])
        for role in ('x','c'):
            for field in ('ref','version','path','sha256'):
                row[role+'_'+field]=item[role][field]
        reasons=[]
        for metric,component in METRICS.items():
            slot=(key,'X',component)
            measurement=records.get(slot)
            if measurement is None:
                reason=errors.get(slot)
                status='ERROR' if reason else 'PENDING'
                reasons.append(metric+' '+(reason.split(' ',1)[0] if reason else 'PENDING'))
            else:
                value=measurement['values'].get(metric)
                if value is not None and math.isfinite(value):
                    status='READY'; counts[metric]+=1
                else:
                    status='UNDEFINED'; reasons.append(metric+' UNDEFINED')
            row[metric+'_status']=status
        row['reason']=' | '.join(reasons)
        if not reasons:
            complete.add(key);sources.add(item['source_id'])
        table.append(row)
    if final:
        temp=out/'coverage.tmp'
        with temp.open('w',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(table[0]));writer.writeheader();writer.writerows(table)
        temp.replace(out/'coverage.csv')
    public=dict(release='C1-174', design=spec['design'], population=spec['population'], recipe=spec['recipe'],
                scoring_support=[0,1320960], metrics=list(METRICS), n_requested=len(table),
                n_sources=len(spec['catalog']), n_paired_rows=len(complete), n_sources_with_paired_rows=len(sources),
                n_valid_by_metric=counts, status='COMPLETE' if len(complete)==len(table) else 'PARTIAL',
                score_path='val_native_scores/records.jsonl', version=1, numeric_values_released=False)
    temp=out/'status.tmp';temp.write_text(json.dumps(public,indent=2,allow_nan=False)+'\n');temp.replace(out/'status.json')
