"""Measure X/C/Cv/S on held-out SonicMaster audio with the three frozen vocal separators."""
import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

FIELDS = ('d_X_C', 'd_C_C', 'd_Cv_C', 'd_S_C', 'd_S_Cv')


def direct_distances(clean, codec, degraded, restored, distance):
    return dict(d_X_C=distance(degraded,clean), d_C_C=distance(clean,clean),
                d_Cv_C=distance(codec,clean), d_S_C=distance(restored,clean), d_S_Cv=distance(restored,codec))


def separator_floors(clean, calibration, distance):
    cross = defaultdict(list)
    for index, left in enumerate(calibration):
        for right in list(calibration)[index+1:]:
            d = distance(clean[left],clean[right]) if left in clean and right in clean else None
            cross[left].append(d)
            cross[right].append(d)
    return {m:max([level,*cross[m]]) if all(d is not None for d in cross[m]) else None
            for m,level in calibration.items()}


def slot_identity(item, model, recipe):
    return dict(row_id=item['row_id'],source_id=item['source_id'],separator=model,reference='z(C)',
                recipe=recipe, input_sha256={asset:item[asset]['sha256'] for asset in ('x','c','cv','s')})


def restore(records, previous, items, models, recipe):
    for record in previous:
        key, model = record['row_id'], record['separator']
        if key not in items or model not in models or items[key]['reason']:
            continue
        identity = slot_identity(items[key],model,recipe)
        if any(record.get(field) != value for field,value in identity.items()):
            raise ValueError(f'Incompatible localisation checkpoint for {key} {model}')
        if record['status'] not in ('READY','UNDEFINED'):
            continue
        if (key,model) in records and records[key,model] != record:
            raise ValueError(f'Conflicting localisation checkpoints for {key} {model}')
        records[key,model] = record


def main(spec, out):
    cwd = Path.cwd()
    root = cwd.parent/'input'
    if cwd.name!='working' or cwd.parent.name!='kaggle' or not root.is_dir():
        raise RuntimeError('Real VAL measurements run on private Kaggle')
    start = time.monotonic()
    deadline = start + spec['worker_seconds']
    for filename, contents in spec['files'].items():
        path = Path(filename)
        if path.is_absolute() or '..' in path.parts:
            raise ValueError('Unexpected runtime path')
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(contents)
    sys.path.insert(0,str(Path.cwd()))
    import numpy as np
    from ext_assess_v35 import native_reader
    from ext_codec_effects_v35 import write_json
    from ext_codec_verify_v35 import agrees, independent_distance
    from localisation_metric_helpers import distance
    from src.lanes.c3.eval.extractors import prepare_runtime, ResidualExtractor

    def checked_distance(left,right):
        result = distance(left,right)
        if not agrees(result,independent_distance(left,right)):
            raise ValueError('Frozen distance and independent stereo reduction differ')
        return result

    out.mkdir(exist_ok=True)
    inputs = spec['rows']
    models = spec['pin']['models']
    recipe = spec['recipe']
    records = {}
    errors = {}
    for ref in spec['resume']:
        slug = ref.split('/')[1]
        matches = [p for p in root.rglob('val_localisation/records.jsonl') if slug in p.parts]
        if len(matches) != 1:
            raise ValueError('Missing or ambiguous original localisation checkpoint')
        with matches[0].open() as stream:
            restore(records,(json.loads(line) for line in stream if line.strip()),inputs,models,recipe)
    reused = len(records)
    allocated = []
    by_track = defaultdict(list)
    for row in inputs.values():
        by_track[row['source_id']].append(row)

    def report():
        counts = Counter(r['status'] for r in records.values())
        missing_inputs = sum(bool(r['reason']) for r in inputs.values())*len(models)
        elapsed = time.monotonic()-start
        write_json(out/'status.json',dict(
            role='held_out_for_design',ref=spec['ref'],version=1,recipe=recipe,roster_sha256=spec['roster_sha256'],
            stage=spec['stage'],shared=spec['shared'],scoring_support=[0,1320960],reference='z(C)',
            n_tracks=len(by_track),n_variants=len(inputs),requested=len(inputs)*len(models),n_retained=len(records),
            n_ready=counts['READY'],n_undefined=counts['UNDEFINED'],n_partial=counts['PARTIAL'],n_reused=reused,
            n_missing_inputs=missing_inputs,n_errors=len(errors),errors=errors,
            status='COMPLETE' if counts['READY']+counts['UNDEFINED']==len(inputs)*len(models) else 'PARTIAL',
            missing_rows={k:v['reason'] for k,v in inputs.items() if v['reason']},
            hardware=allocated,wall_s=elapsed,gpu_hours=len(allocated)*elapsed/3600,
            records='val_localisation/records.jsonl'))

    read = native_reader(root)
    def wave(loc):
        return np.ascontiguousarray(read(loc['ref'],loc['path'],loc['sha256']).T)

    def stem(model, loc):
        with torch.cuda.device(devices[model]):
            values = nets[model](wave(loc))[0][0].T
        if values.shape != (1320960,2) or not np.isfinite(values).all():
            raise ValueError('Unexpected frozen vocal stem support')
        return values

    report()
    with (out/'records.jsonl').open('w',buffering=1) as stream:
        for prior in records.values():
            stream.write(json.dumps(prior,allow_nan=False)+'\n')
        try:
            assets,_ = prepare_runtime(spec['pin'],spec['bundle'])
            import torch
            allocated.extend(torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count()))
            if not allocated:
                raise RuntimeError('VAL separation needs a GPU')
            torch.backends.cuda.matmul.allow_tf32 = False
            torch.backends.cudnn.allow_tf32 = False
            devices = {m:i%len(allocated) for i,m in enumerate(models)}
            nets = {m:ResidualExtractor(m,assets,Path.cwd(),device=f'cuda:{devices[m]}') for m in models}
            for sid,group in sorted(by_track.items()):
                work = [r for r in group if not r['reason'] and any((r['row_id'],m) not in records for m in models)]
                if not work or time.monotonic() >= deadline:
                    continue
                clean, codec, failed = {}, {}, {}
                for model in models:
                    try:
                        clean[model] = stem(model,work[0]['c'])
                        codec[model] = stem(model,work[0]['cv'])
                    except (OSError,RuntimeError,ValueError) as exc:
                        failed[model] = f'{type(exc).__name__} {str(exc)[:160]}'
                floors = separator_floors(clean,spec['calibration'],checked_distance)
                for item in work:
                    key = item['row_id']
                    for model in models:
                        if (key,model) in records or time.monotonic() >= deadline:
                            continue
                        if model in failed:
                            errors[key+'|'+model] = failed[model]
                            continue
                        try:
                            values = direct_distances(clean[model],codec[model],stem(model,item['x']),
                                                      stem(model,item['s']),checked_distance)
                        except (OSError,RuntimeError,ValueError) as exc:
                            errors[key+'|'+model] = f'{type(exc).__name__} {str(exc)[:160]}'
                            continue
                        missing = [k for k in FIELDS if values[k] is None]
                        floor_reason = ''
                        if floors[model] is None:
                            floor_reason = 'CLEAN_SEPARATOR_UNAVAILABLE' if len(clean)<len(models) else 'CROSS_C_BELOW_THRESHOLD'
                        status = 'UNDEFINED' if missing or floor_reason else 'READY'
                        record = dict(slot_identity(item,model,recipe),**values,floor=floors[model],
                                      floor_reason=floor_reason,
                                      status='PARTIAL' if floor_reason=='CLEAN_SEPARATOR_UNAVAILABLE' else status,
                                      reason='BOTH_STEMS_BELOW_THRESHOLD '+','.join(missing) if missing else '')
                        records[key,model] = record
                        stream.write(json.dumps(record,allow_nan=False)+'\n')
                    report()
        finally:
            report()
