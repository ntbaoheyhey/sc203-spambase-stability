"""Private method measurements on the original C1-171 waveforms and scored stereo support."""
import json
import csv
import math
import time
from pathlib import Path


def waveform_identity(item, arm, role):
    return dict(role=role,source_id=item['source_id'],support=[0,1320960],
                c=item['c'],audio=item['arms'][arm])


def public_status(out, spec, summary, records, errors, reused, final):
    fields = ('status','n_requested','n_complete','n_sources','n_variants','n_failures','wall_s','n_gpu','gpu_hours')
    status = {k:summary[k] for k in fields}
    status.update(population=spec['population'],kind=spec['kind'],recipe=spec['recipe'],n_reused_components=reused,
                  score_dir='val_method_scores',numeric_values_released=False)
    if final:
        counts = {}
        tmp = out/'coverage.tmp'
        with tmp.open('w',newline='') as stream:
            writer = csv.writer(stream)
            writer.writerow(('row_id','source_id','arm','component','metric','status','reason','clean_sha256','audio_sha256'))
            for key,item in spec['rows'].items():
                for arm,loc in item['arms'].items():
                    for component in spec['components']:
                        slot = key,arm,component
                        record = records.get(slot)
                        metrics = {'pq':('pq',),'fidelity':('mel_ssim','mmsnr')}.get(component,('distance',))
                        for field in metrics:
                            metric = component if field=='distance' else field
                            reason = ''
                            if record is None:
                                state = 'ERROR' if slot in errors else 'PENDING'
                                reason = errors[slot].split(' ',1)[0] if slot in errors else state
                            elif record['values'].get(field) is None or not math.isfinite(record['values'][field]):
                                state,reason = 'UNDEFINED',record['reason'] or 'UNDEFINED'
                            else:
                                state = 'READY'
                            counts.setdefault(metric,dict(READY=0,ERROR=0,PENDING=0,UNDEFINED=0))[state]+=1
                            writer.writerow((key,item['source_id'],arm,component,metric,state,reason,item['c']['sha256'],loc['sha256']))
        tmp.replace(out/'coverage.csv')
        status['by_metric']=counts
        status['missing_at_release'] = spec['missing_at_release']
    tmp = out/'status.tmp'
    tmp.write_text(json.dumps(status,indent=2,allow_nan=False)+'\n')
    tmp.replace(out/'status.json')


def write_normalized(out, spec, records, errors):
    """Keep partial measurements and reasons in the private stream consumed by ValTables."""
    kind = spec['kind']
    name = 'mixture' if kind=='mix' else 'vocal'
    tmp = out/(name+'.tmp')
    with tmp.open('w') as stream:
        for key,item in spec['rows'].items():
            for arm,loc in item['arms'].items():
                base = dict(row_id=key,source_id=item['source_id'],arm=arm,
                            role=spec['population']['role'],scoring_support=[0,1320960],
                            clean_sha256=item['c']['sha256'],audio_sha256=loc['sha256'])
                if kind=='mix':
                    values = {}
                    reasons = []
                    for component,fields in [('pq',('pq',)),('fidelity',('mel_ssim','mmsnr'))]:
                        slot = key,arm,component
                        record = records.get(slot)
                        if record:
                            values.update({f:record['values'][f] for f in fields})
                            if record['reason']:
                                reasons.append(component+' '+record['reason'])
                        else:
                            reasons.append(component+' '+errors.get(slot,'PENDING'))
                    stream.write(json.dumps(dict(base,**values,reason=' | '.join(reasons)),allow_nan=False)+'\n')
                else:
                    for model in spec['pin']['models']:
                        slot = key,arm,model
                        record = records.get(slot)
                        value = record['values']['distance'] if record else None
                        reason = record['reason'] if record else errors.get(slot,'PENDING')
                        stream.write(json.dumps(dict(base,separator=model,reference='z(C)',d_to_C=value,reason=reason),
                                                allow_nan=False)+'\n')
    tmp.replace(out/(name+'.jsonl'))


def score_vocal(spec, records, errors, waveform, save, output, deadline, assets, ngpu):
    import numpy as np
    import torch
    from src.lanes.c3.eval.extractors import ResidualExtractor
    from ext_codec_verify_v35 import agrees,independent_distance
    from localisation_metric_helpers import distance

    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    devices = {m:i%ngpu for i,m in enumerate(spec['pin']['models'])}
    nets = {m:ResidualExtractor(m,assets,Path.cwd(),device=f'cuda:{i}')
            for m,i in devices.items()}

    def extract(model, loc):
        wave = np.ascontiguousarray(waveform(loc).T)
        with torch.cuda.device(devices[model]):
            stem = nets[model](wave)[0][0].T
        if stem.shape!=(1320960,2) or not np.isfinite(stem).all():
            raise ValueError('Invalid measured vocal shape or signal')
        return stem

    def checked(stem,clean):
        score,check = distance(stem,clean),independent_distance(stem,clean)
        if not agrees(score,check):
            raise ValueError('Independent distance to the same clean separator differs')
        return dict(distance=score,distance_k4=check)

    measure_vocal_arms(spec['rows'],devices,extract,checked,records,errors,save,output,deadline)


def measure_vocal_arms(rows, models, extract, checked, records, errors, save, output, deadline):
    previous_clean = None
    for key,item in sorted(rows.items(),key=lambda pair:(pair[1]['source_id'],pair[0])):
        if time.monotonic()>=deadline:
            break
        clean_id = (item['source_id'],item['c']['sha256'])
        if clean_id!=previous_clean:
            previous_clean = clean_id
            clean_stems,clean_errors = {},{}
        for arm,loc in item['arms'].items():
            for model in models:
                slot = key,arm,model
                if slot in records or time.monotonic()>=deadline:
                    continue
                if model not in clean_stems and model not in clean_errors:
                    try:
                        clean_stems[model]=extract(model,item['c'])
                    except (OSError,ValueError,RuntimeError) as exc:
                        clean_errors[model]=f'{type(exc).__name__} {str(exc)[:180]}'
                if model in clean_errors:
                    errors[slot]=clean_errors[model]
                    continue
                try:
                    values=checked(extract(model,loc),clean_stems[model])
                    save(slot,values,'BOTH_STEMS_BELOW_THRESHOLD' if values['distance'] is None else '')
                except (OSError,ValueError,RuntimeError) as exc:
                    errors[slot]=f'{type(exc).__name__} {str(exc)[:180]}'
        output()
