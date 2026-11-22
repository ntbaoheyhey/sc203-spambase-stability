"""Independent C1-170 scoring of final restored mixtures and paired track-level evidence."""
import csv
import hashlib
import json
import math
import sys
import tempfile
import time
from functools import lru_cache
from pathlib import Path

METRICS = ('pq', 'visqol', 'mel_ssim')
TOLERANCES = (.05, .02, .015)


def write_csv(path, fields, records):
    tmp = path.with_suffix('.tmp')
    with tmp.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)
    tmp.replace(path)


def paired(measurements, models, seconds, draws=10000):
    import numpy as np
    by_slot = {(r['source_id'], r['row_id'], r['model']): r for r in measurements}
    if len(by_slot) != len(measurements):
        raise ValueError('Duplicate scored selector key')
    ids = sorted({r['source_id'] for r in measurements})
    common, tracks, values = [], [], []
    for sid in ids:
        track = []
        for k in range(1, 8):
            key = f'{sid}_deg{k}'
            rows = [by_slot.get((sid,key,m), {}) for m in models]
            if any(any(r.get(f) is None or not math.isfinite(r[f]) for f in METRICS) for r in rows):
                continue
            common.append(key)
            track.append([[r[f] for f in METRICS] for r in rows])
        if len(track) == 7:
            tracks.append(sid)
            values.append(np.mean(track, axis=0))
    table, surviving = [], []
    winner = None
    if tracks:
        data = np.array(values)
        n = len(data)
        index = np.random.default_rng(20261120).integers(n,size=(draws,n))
        boot = data[index].mean(axis=1)
        counts = np.array([np.bincount(row,minlength=n) for row in index])
        k4 = ((counts @ data.reshape(n,-1))/n).reshape(boot.shape)
        np.testing.assert_allclose(k4, boot, rtol=0, atol=2e-12)
        for j, model in enumerate(models):
            for k, metric in enumerate(METRICS):
                vals = data[:,j,k]
                delta = vals - data[:,0,k]
                interval = np.quantile(boot[:,j,k], [.025,.975])
                delta_ci = np.quantile(boot[:,j,k] - boot[:,0,k], [.025,.975])
                table.append(dict(model=model, endpoint=metric, n_tracks=n, n_rows=7*n,
                                  estimate=math.fsum(vals)/n, ci95_low=interval[0], ci95_high=interval[1],
                                  reference=models[0], paired_delta=math.fsum(delta)/n,
                                  delta_ci95_low=delta_ci[0], delta_ci95_high=delta_ci[1], draws=draws, seed=20261120))
        if n == 24:
            means=data.mean(axis=0)
            eligible=list(range(len(models)))
            for k,tol in enumerate(TOLERANCES):
                best=max(means[j,k] for j in eligible)
                eligible=[j for j in eligible if best-means[j,k] <= tol+1e-12]
                surviving.append([models[j] for j in eligible])
            if all(seconds.get(models[j]) is not None for j in eligible):
                winner=models[min(eligible, key=lambda j:(seconds[models[j]],j))]
    return table, dict(paired_row_ids=common, complete_track_ids=tracks, quality_survivors=surviving,
                       fastest_supported_configuration=winner)


def timing_evidence(result, spec, measurements, raw_timings):
    rows, valid = [], {}
    timings = {(r['row_id'],r['arm']): r for r in raw_timings}
    if len(timings) != len(raw_timings):
        raise ValueError('Duplicate original timing row')
    upstream = result.get('pr5_stage') or {}
    for m, arm in spec['models'].items():
        run = result['arms'].get(m,{})
        fresh = [r for (key,a),r in timings.items() if a == arm and r['status']=='READY' and r['reused']=='False']
        native = sum(int(r['frames'])/int(r['sample_rate']) for r in fresh)
        eligible = {r['row_id'] for r in measurements if r['model']==m and all(r.get(k) is not None for k in METRICS)}
        elapsed = run.get('reconstructed_full_pipeline_s')
        reason = run.get('pr5_time_reason') or ''
        usable = None
        if elapsed is not None:
            if (len(fresh) == 168 and eligible == {r['row_id'] for r in fresh} and native == 5040
                    and len({r['measurement_ref'] for r in fresh})==1
                    and upstream.get('n_reused')==0 and upstream.get('ref')==spec['pr5']
                    and (upstream.get('hardware') or {}).get('matches_registered_hardware') is True):
                recomputed = upstream['pr5_worker_wall_s'] - upstream['setup_s'] + run['post_pr5_wall_s']
                if not math.isclose(recomputed,elapsed,rel_tol=1e-12) or not math.isfinite(elapsed) or elapsed <= 0:
                    raise ValueError('Staged time differs from disjoint original worker times')
                usable = elapsed/native
                if not math.isclose(usable,run['reconstructed_s_per_audio_s'],rel_tol=1e-12):
                    raise ValueError('Original timing denominator differs')
            else:
                reason='Matched fresh timing on the registered hardware is incomplete'
        valid[m]=usable
        rows.append(dict(model=m, arm=arm, timing_ref=spec['render_ref'], pr5_ref=spec['pr5'],
                         fresh_rows=len(fresh), native_audio_s=native, post_pr5_s=run.get('post_pr5_wall_s'),
                         pr5_model_load_s=upstream.get('model_load_s'), separator_load_s=run.get('separator_load_s'),
                         decoder_load_s=run.get('decoder_load_s'), reconstructed_full_s=elapsed,
                         comparable_s_per_audio_s=usable, reason=reason or ('' if usable is not None else 'MISSING_COMPARABLE_TIMING')))
    return rows,valid


def main(spec,out):
    deadline=time.monotonic()+spec['seconds']
    import numpy as np
    import soundfile as sf
    root=Path.cwd().parent/'input'
    if root.parent.name!='kaggle' or not root.is_dir():
        raise RuntimeError('Selector scoring requires Kaggle')
    for name, body in spec.pop('files').items():
        dest=Path(name)
        if dest.is_absolute() or '..' in dest.parts: raise ValueError('Invalid packaged metric path')
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_text(body)
    sys.path.insert(0,str(Path.cwd()))
    out.mkdir(exist_ok=True)
    bases={}
    def mount(ref, path):
        relative=Path(path)
        if relative.is_absolute() or '..' in relative.parts or not relative.parts:
            raise ValueError('Invalid mounted output path')
        if ref not in bases:
            hits=[p for p in root.rglob(path) if ref.split('/')[1] in p.parts and p.is_file()]
            if len(hits)!=1: raise ValueError('Missing or ambiguous mounted output '+path)
            bases[ref]=hits[0].parents[len(relative.parts)-1]
        return bases[ref]/relative
    producer=mount(spec['render_ref'],'selector/manifest.json')
    if hashlib.sha256(producer.read_bytes()).hexdigest()!=spec['manifest_sha']:
        raise ValueError('C2 private manifest differs from release')
    @lru_cache(maxsize=8)
    def native(ref,path,checksum,role):
        f=mount(ref,path)
        if hashlib.sha256(f.read_bytes()).hexdigest()!=checksum: raise ValueError('Waveform digest differs')
        info=sf.info(f)
        if (info.frames,info.channels,info.samplerate)!=(1323000,2,44100): raise ValueError('Full native support differs')
        if role=='audio' and (info.format,info.subtype)!=('WAV','FLOAT'): raise ValueError('Expected final FLOAT mixture')
        wave=sf.read(f,frames=1320960,always_2d=True,dtype='float32')[0]
        if not np.isfinite(wave).all(): raise ValueError('Nonfinite samples on scored prefix')
        return wave
    def wave(loc,role):
        return native(loc['ref'],loc['path'],loc['sha256'],role)
    levels,errors={},{}
    declared={(r['row_id'],r['arm']):r for r in spec['rows']}
    def scalar_table():
        measurements=[]
        for (key,arm), member in declared.items():
            row=dict(row_id=key,source_id=member['source_id'],arm=arm,model=member['model'])
            missing=[]
            for metric in METRICS:
                slot=key,arm,metric
                row[metric]=levels.get(slot)
                if row[metric] is None: missing.append(metric+' '+(member['reason'] or errors.get(slot,'PENDING')))
            row['reason']=' | '.join(missing)
            measurements.append(row)
        write_csv(out/'measurements.csv',list(measurements[0]),measurements)
        return measurements
    def progress():
        tmp=out/'progress.tmp'
        tmp.write_text(json.dumps(dict(status='PARTIAL',pipeline_sha256=spec['pipeline_sha'],
                       roster_sha256=spec['roster_sha'],render_ref=spec['render_ref'],completed_measurements=len(levels),
                       expected_measurements=len(declared)*len(METRICS),n_scoring_errors=len(errors))))
        tmp.replace(out/'result.json')
        scalar_table()
    progress()
    from src.lanes.c3.eval.scorer_v33 import configure_runtime,Scorer
    from src.lanes.c3.devfit32_batch_v34 import load_quality_model
    pins=configure_runtime(spec['account'],full=False)
    import torch
    torch.set_num_threads(2)
    from stage_metric_cache import main as stage_models
    stage_models(pins)
    from ablation_metrics import Extras
    scorer=Scorer(pins, profile='fast')
    checkpoint=out/'records.jsonl'
    with checkpoint.open('w',buffering=1) as store:
        def save(raw):
            slot=(raw['row_id'],raw['arm'],raw['metric'])
            member=declared[slot[:2]]
            if (not member['audio'] or raw['recipe']!=spec['recipe'] or raw['metric'] not in METRICS or not math.isfinite(raw['value'])
                    or (member['clean']['sha256'],member['audio']['sha256'])!=(raw['clean_sha'],raw['audio_sha'])):
                raise ValueError('Incompatible selector measurement')
            if slot in levels:
                if levels[slot]!=raw['value']: raise ValueError('Conflicting selector measurement')
                return
            store.write(json.dumps(raw,allow_nan=False)+'\n')
            levels[slot]=raw['value']
            if len(levels)%63==0: progress()
        for ref in spec['resume']:
            for line in mount(ref,'selector_scores/records.jsonl').open():
                save(json.loads(line))
        with tempfile.TemporaryDirectory() as folder:
            candidate=Path(folder)/'mixture.wav'; reference=Path(folder)/'reference.wav'
            for metric in METRICS:
                if time.monotonic()>=deadline: break
                if metric=='pq': engine=load_quality_model('pq',pins['metric_pins'])
                elif metric=='visqol': engine=Extras(scorer.engine,pins)
                else: engine=None
                for member in spec['rows']:
                    if time.monotonic()>=deadline: break
                    key,arm=member['row_id'],member['arm']
                    slot=key,arm,metric
                    if slot in levels or not member['audio']: continue
                    try:
                        audio=wave(member['audio'],'audio')
                        if metric=='mel_ssim':
                            clean=wave(member['clean'],'clean')
                            value=scorer.engine.ns['scalar'](audio.astype(np.float64),clean.astype(np.float64),[])['ssim']
                        else:
                            sf.write(candidate,audio,44100,subtype='FLOAT')
                            if metric=='pq':
                                value=engine.forward([dict(path=str(candidate))])[0]['PQ']
                            else:
                                sf.write(reference,wave(member['clean'],'clean'),44100,subtype='FLOAT')
                                value=engine.visqol(candidate,reference)['value']
                        save(dict(row_id=key,arm=arm,metric=metric,value=float(value),recipe=spec['recipe'],
                                  audio_sha=member['audio']['sha256'],clean_sha=member['clean']['sha256']))
                    except (ValueError,OSError,RuntimeError,AssertionError) as exc:
                        errors[slot]=f'{type(exc).__name__} {str(exc)[:130]}'
                del engine
                print('SELECTOR_METRIC',metric,len(levels),flush=True)

    measurements=scalar_table()
    with (out/'measurements.csv').open() as stream:
        readback=list(csv.DictReader(stream))
    for row in readback:
        for metric in METRICS: row[metric]=float(row[metric]) if row[metric] else None
    if readback!=measurements: raise ValueError('Original scalar readback differs')
    timing_result=json.loads((producer.parent/'result.json').read_text())
    with (producer.parent/'timing.csv').open() as stream: raw_times=list(csv.DictReader(stream))
    timing,seconds=timing_evidence(timing_result,spec,readback,raw_times)
    table,meta=paired(readback,list(spec['models']),seconds)
    write_csv(out/'timing.csv',list(timing[0]),timing)
    write_csv(out/'paired.csv',list(table[0]) if table else ('model','endpoint','n_tracks','n_rows','estimate',
              'ci95_low','ci95_high','reference','paired_delta','delta_ci95_low','delta_ci95_high','draws','seed'),table)
    result=dict(status='COMPLETE' if len(levels)==len(declared)*len(METRICS) else 'PARTIAL',
                pipeline_sha256=spec['pipeline_sha'],roster_sha256=spec['roster_sha'],render_ref=spec['render_ref'],
                expected_measurements=len(declared)*len(METRICS),completed_measurements=len(levels),n_scoring_errors=len(errors),
                native_frames=1323000,scoring_support=[0,1320960],hardware_timing_protocol='C4-v35-015',
                checkpoint_exposure='unknown', **meta)
    (out/'result.json').write_text(json.dumps(result,allow_nan=False,indent=2)+'\n')
