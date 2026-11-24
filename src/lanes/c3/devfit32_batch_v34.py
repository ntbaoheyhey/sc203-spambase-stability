"""Evaluate source-matched work in metric priority order on Kaggle CPU."""
import hashlib
import json
import sys
import tempfile
import time
from functools import lru_cache
from pathlib import Path


def load_quality_model(component, pins):
    from metric_runtime import checkpoint as resolve_weights, load_clap, load_pq
    package, factory = {'pq': ('audiobox', load_pq), 'clap': ('clap', load_clap)}[component]
    pin = next(item for item in pins if package in item['repo'])
    return factory(resolve_weights(pin))


def visqol_pair(row, arm):
    return row['clean']['sha256'], row['arms'][arm]['sha256']


def waveform_reader(input_root, rate, frames):
    """Read raw stereo audio on the scoring support, resolving each declared file by digest."""
    import numpy as np
    import soundfile as sf
    @lru_cache(None)
    def roots(name):
        return sorted(input_root.rglob(name))

    def locate(pin):
        path=Path(pin['path'])
        if path.is_absolute() or '..' in path.parts:
            raise ValueError('Unexpected waveform path')
        for folder in roots(path.parts[0]):
            candidate=folder.joinpath(*path.parts[1:])
            if candidate.is_file() and hashlib.sha256(candidate.read_bytes()).hexdigest()==pin['sha256']:
                return candidate
        raise FileNotFoundError(pin['path'])
    @lru_cache(maxsize=48)
    def resolve(path,sha):
        return locate(dict(path=path,sha256=sha))
    def read(pin):
        wave, actual_rate=sf.read(resolve(pin['path'],pin['sha256']), dtype='float32', always_2d=True)
        assert actual_rate==rate and wave.shape in ((frames,2),(1323000,2)) and np.isfinite(wave).all()
        return wave[:frames]
    return read


def main(spec, out):
    started = time.monotonic()
    for name, text in spec['files'].items():
        path=Path(name)
        if not name.startswith('src/lanes/c3/') or '..' in path.parts:
            raise ValueError('Invalid source path')
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(text)
    sys.path.insert(0,str(Path.cwd()))
    from src.lanes.c3.eval.scorer_v33 import configure_runtime, Scorer, FRAMES, RATE
    pins=configure_runtime(spec['account'], full=False)
    import numpy as np
    import soundfile as sf
    import torch
    from stage_metric_cache import main as stage_models
    torch.set_num_threads(2)
    active = set(spec.get('run_components',spec['components']))
    assert active and active<=set(spec['components'])
    if active & {'pq','clap'}:
        stage_models(pins)
    input_root = Path.cwd().parent / 'input'
    read = waveform_reader(input_root, RATE, FRAMES)

    out.mkdir(exist_ok=True)
    rows_path=out/'scores.jsonl'
    members=spec['membership']; rows=spec['rows']
    assert set(rows)==set(members)
    sources={v['source_id'] for v in members.values()}
    d3 = spec.get('panel') in ('D3_DEV_FIT2','D3_DEV_FIT')
    if d3:
        if 'd3_roster' in spec:
            assert {k:v['source_id'] for k,v in members.items()} == spec['d3_roster']
        else:
            assert sources=={'1492585','1683638'} and len(rows)==14
        assert all(set(r['arms'])=={'S','SEP_SM','SEP_SM_V'} for r in rows.values())
    elif spec.get('panel') == 'POST_DEV_FIT_E2_4':
        assert sources == {'1184762','1290444','1492585','1683638'} and len(rows) == 28
        assert active == {'pq','visqol'} and all(set(r['arms']) == {'POST'} for r in rows.values())
    elif spec.get('panel') == 'FOCUS_EQ_DEV_FIT16':
        assert len(rows) == 17 and len(sources) == 16
        assert all(r['types'] in (['dark'],['xband']) and not r['hidden_clipping'][0] for r in members.values())
        assert all(set(r['arms']) == {'DEEPAFX_ST_EQ'} for r in rows.values())
    else:
        assert len(rows)==224 and len(sources)==32
    planned={(k,a,c) for k,item in rows.items() for a,pin in item['arms'].items() for c in pin['components']}
    expected={slot for slot in planned if slot[2] in active}
    finished=set()
    visqol_cache={}
    inconsistent_pairs=set()
    reused_visqol=0
    if spec.get('resume'):
        if 'scalar_resume' in spec:
            from io import StringIO
            prior = StringIO(spec['scalar_resume'])
        else:
            slug=spec['resume'].split('/')[1]
            hits=[p for p in input_root.rglob('batch_v34/scores.jsonl') if slug in p.parts]
            assert len(hits)==1,'Expected exactly one resume checkpoint'
            prior = hits[0].open()
        with prior as f,rows_path.open('w') as fp:
            for line in f:
                r=json.loads(line)
                slot = (r['row_id'],r['arm'],r['component'])
                assert r['plan_id']==spec['plan_id'] and slot in planned
                assert r['source_id']==members[r['row_id']]['source_id']
                if slot not in expected:
                    continue
                if slot in finished:
                    raise ValueError('Repeated component in the original checkpoint')
                fp.write(line)
                finished.add(slot)
                if slot[2]=='visqol':
                    value=r['values']['visqol']
                    if value is not None and np.isfinite(value):
                        pair=visqol_pair(rows[slot[0]],slot[1])
                        if visqol_cache.setdefault(pair,r['values'])!=r['values']:
                            inconsistent_pairs.add(pair)
    for pair in inconsistent_pairs:
        del visqol_cache[pair]
    inherited=len(finished)
    failures=[]
    def save_progress():
        result=dict(status='COMPLETE' if finished==expected else 'PARTIAL',requested=len(expected),
                    complete=len(finished),failures=failures,plan_id=spec['plan_id'],split_lock=spec['split_lock'],
                    wall_s=time.monotonic()-started)
        if d3:
            result.update(panel=spec['panel'],n_sources=len(sources),n_pairs=len(rows))
        if spec.get('pcm_aliases'):
            result['pcm_aliases'] = spec['pcm_aliases']
        if spec.get('run_components'):
            result['run_components'] = spec['run_components']
        if spec.get('resume'):
            result['inherited_components']=inherited
        if reused_visqol:
            result['new_rows_reusing_identical_visqol_pair']=reused_visqol
        tmp=out/'result.tmp'
        tmp.write_text(json.dumps(result,allow_nan=False))
        tmp.replace(out/'result.json')
        return result['status']
    save_progress()
    fast_scorer = None
    models=pins['metric_pins']
    # References and interpolation endpoints are scored first. Every completed item can be resumed.
    with rows_path.open('a',buffering=1) as fp, tempfile.TemporaryDirectory() as tmp:
        target=Path(tmp)/'candidate.wav'
        clean_target=Path(tmp)/'clean.wav'
        # Complete PQ and fast first. Let the complementary batch choose CLAP before a longer ViSQOL pass.
        order = ['pq', 'fast', *(c for c in spec['components'] if c in ('visqol','clap'))]
        for component in dict.fromkeys(order):
            if component not in active: continue
            if time.monotonic()-started>=spec.get('worker_seconds',float('inf')):break
            work=[(key,arm) for key in rows for arm,pin in rows[key]['arms'].items()
                  if component in pin['components'] and (key,arm,component) not in finished]
            if not work: continue
            if component in ('pq','clap'):
                model = load_quality_model(component, models)
            elif component=='fast':
                fast_scorer = Scorer(pins, profile='fast')
                model = fast_scorer
            else:
                from ablation_metrics import Extras
                if fast_scorer is None:
                    fast_scorer = Scorer(pins,profile='fast')
                model = Extras(fast_scorer.engine,pins)
            cache=visqol_cache if component=='visqol' else {}
            for key,arm in work:
                if time.monotonic()-started>=spec.get('worker_seconds',float('inf')):break
                item=rows[key];pin=item['arms'][arm]
                ident=visqol_pair(item,arm) if component=='visqol' else (pin['sha256'],component)
                try:
                    if component=='fast' or ident not in cache or arm=='C3_REPEAT_S':
                        wave=read(pin)
                        if component=='fast':
                            meta=dict(members[key],row_id=key,split='DEV_FIT',inner_split='train')
                            raw=model.score(read(item['clean']),read(item['x']),wave,item=meta)
                            vals=dict(mel_ssim=raw['mel_ssim'],kl=raw['kl'],lsd=raw['lsd']['value'],mmsnr=raw['mmsnr']['value'])
                            for kind,res in raw['attributes']['metrics'].items():
                                for field,val in (res['values'] or {}).items():
                                    if field.endswith('abs_error_after'):
                                        vals[f'attr.{kind}.{field}']=val
                        elif component=='clap':
                            vals={'clap':list(map(float,model(wave.astype(np.float64))))}
                        else:
                            sf.write(target,wave,RATE,subtype='FLOAT')
                            if component=='pq':
                                vals={'pq':float(model.forward([dict(path=str(target))])[0]['PQ'])}
                            else:
                                sf.write(clean_target,read(item['clean']),RATE,subtype='FLOAT')
                                vals={'visqol':model.visqol(target,clean_target)['value']}
                                if vals['visqol'] is None or not np.isfinite(vals['visqol']):
                                    raise ValueError('ViSQOL did not return a finite score')
                        if component in ('pq','clap') or (component=='visqol' and ident not in inconsistent_pairs):
                            cache[ident]=vals
                    else:
                        vals=cache[ident]
                        if component=='visqol':
                            reused_visqol+=1
                    assert all(v is None or np.isfinite(v).all() for v in vals.values())
                    record=dict(row_id=key,source_id=members[key]['source_id'],arm=arm,component=component,
                                plan_id=spec['plan_id'],values=vals)
                    fp.write(json.dumps(record,allow_nan=False)+'\n')
                    finished.add((key,arm,component))
                except (FileNotFoundError,ValueError,RuntimeError,AssertionError) as e:
                    failures.append(dict(row_id=key,arm=arm,component=component,reason=type(e).__name__,detail=str(e)[:180]))
                if (len(finished)+len(failures)) % 100 == 0:
                    save_progress()
                    print(component,len(finished),'rows',len(failures),'failures',flush=True)
            save_progress()
            del model,cache
    print(save_progress(),len(finished),len(failures),flush=True)
    if d3:
        from src.lanes.c3.d3_mix_summary_v34 import summarize
        summarize(spec, rows_path, out)
    if spec.get('panel') == 'POST_DEV_FIT_E2_4':
        from src.lanes.c3.post4_summary_v34 import summarize
        summarize(spec, rows_path, out)
