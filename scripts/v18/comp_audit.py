"""Validation-only compression audit; never invokes PQ or an official scorer.

Synthetic controls compare the upstream evaluator to independent arithmetic.
Real-data diagnostics reconstruct waveforms only for descriptive features;
existing selected outputs must match their immutable render hashes. No study,
score cache, trial, route, threshold or selection output is written.
"""
import argparse
from dataclasses import replace
import hashlib
import io
import json
from pathlib import Path
import resource
import tempfile
import time

import numpy as np
import soundfile as sf
from scipy.stats import spearmanr
from threadpoolctl import threadpool_limits

from common import OUT, artifact, now, read, stop
from b1_val_score_cache import hash_value, validate_bundle
from b1_transfer import transfer, LOCK
from b1_selection_transform import SelectionConfig, render, smooth_ratio
from lossless_float_archive import raw_array_bytes

LOCAL = OUT/'local-only/b1-official-validation'
STUDY = LOCAL/'study'
DEST = OUT/'v18/comp-audit-v2'


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write('\n')


def content(pin):
    assert pin['name'] == pin['sha256']+'.json'
    p = STUDY/'artifacts'/pin['name']
    assert artifact(p)['sha256'] == pin['sha256']
    return read(p)


def index(name):
    return content(read(STUDY/name)['artifact'])


def envelope(wave):
    mono = wave.mean(axis=1) if wave.ndim == 2 else wave
    frames = np.lib.stride_tricks.sliding_window_view(mono, 2048)[::1024]
    return np.sqrt(np.mean(frames*frames, axis=1))


def compression(wave, clean):
    return float(abs(np.std(envelope(wave))-np.std(envelope(clean))))


def pcm(wave):
    stream = io.BytesIO()
    sf.write(stream, np.clip(wave, -1., 1.), 44100, subtype='PCM_16', format='WAV')
    raw = stream.getvalue()
    decoded, sr = sf.read(io.BytesIO(raw), dtype='float64', always_2d=True)
    assert sr == 44100 and decoded.shape == wave.shape
    return raw, decoded


def corr(a, b):
    return float(np.corrcoef(a, b)[0, 1]) if np.std(a)>0 and np.std(b)>0 else None


def controls():
    from upstream_runtime import CONTROL, attributes
    from b1_execution import write_pcm
    from b1_selection_cv import crossfit_guard
    # A memoryless hard-knee compressor with precisely specified samples.
    n = 44100*3
    t = np.arange(n)/44100
    c = (.05+.3*(.5+.5*np.sin(2*np.pi*.7*t)))*np.sin(2*np.pi*440*t)
    clean = np.column_stack([c, .7*c])
    compressed = np.sign(clean)*np.minimum(abs(clean), .12)
    checks = []
    for label, wave in [('identity',clean),('compressor',compressed),('gain_half',clean*.5),('gain_double',clean*2)]:
        expected = compression(wave,clean)
        upstream = float(CONTROL['evaluate_sample'](clean.mean(1),wave.mean(1),wave.mean(1),
            ['comp'],clean,wave,wave)['comp']['abs_error_after'])
        wrapped = attributes(wave,clean,['comp'])['comp']
        assert abs(expected-upstream)<1e-12 and wrapped == upstream
        checks.append(dict(case=label, independent=expected, upstream=upstream, wrapped=wrapped))
    d = float(np.std(envelope(clean)))
    assert checks[0]['independent'] == 0
    assert abs(checks[2]['independent']-.5*d)<1e-12
    assert abs(checks[3]['independent']-d)<1e-12
    signal = np.array([[-2.,.6],[-.3,1.2],[.7,-.1],[0.,0.]],dtype=np.float64)
    raw,decoded=pcm(signal)
    with tempfile.TemporaryDirectory() as temp:
        p=Path(temp)/'control.wav'; write_pcm(p,signal)
        assert p.read_bytes() == raw
    assert decoded[0,0] == -1 and decoded[1,1] == 32767/32768
    encoded=raw_array_bytes(signal)
    assert encoded.startswith(b'\x93NUMPY')
    assert np.array_equal(np.load(io.BytesIO(encoded),allow_pickle=False),signal)
    # A single-channel impulse must stay in that channel through both transfers.
    x=np.zeros((8192,2));x[2048,0]=.2;x[4096,1]=.4
    for variant in ('B1-0','B1-C'):
        y,_=transfer(x,x,x,variant)
        assert np.max(abs(y-x))<1e-12
    predictions=[]
    for i in range(10):
        delta=.4 if i<5 else -.6
        predictions.append(dict(sample_id=str(i),source_id=str(i),attributes=['comp'],
            candidate=dict(errors=dict(comp=1+delta)),baseline=dict(errors=dict(comp=1)),
            fitting_denominators=dict(comp=2)))
    guard=crossfit_guard(predictions,include_clip=True)
    item=next(a for a in guard['attributes'] if a['attribute']=='comp')
    assert item['normalized_deterioration']==0 and item['eligible']
    # The fitting normalizer is per held-out sample; positive-part follows averaging.
    for i,p in enumerate(predictions):
        p['candidate']['errors']['comp']=1.1
        p['fitting_denominators']['comp']=2 if i<5 else 4
    guard=crossfit_guard(predictions,include_clip=True)
    item=next(a for a in guard['attributes'] if a['attribute']=='comp')
    assert abs(item['normalized_deterioration']-.0375)<1e-12
    result=dict(utc=now(),status='PASS',synthetic=checks,
        gain_law='d(g*y)=abs(g)*d(y); comp error uses linear amplitude units',
        pcm_file_memory_bytes_identical=True,asymmetric_channels_preserved=True,
        fitting_denominator_and_positive_part_checks=True,
        independent_of_real_guard_outcome=True,new_official_metric_calls=0,
        sources=[artifact(p) for p in [__file__, 'scripts/v16/upstream_runtime.py',
          'vendor/sonicmaster/evaluation/evaluate_control_multiple_degs_mass.py',
          'scripts/v16/b1_execution.py','scripts/v16/b1_selection_cv.py']])
    write(DEST/'controls.json',result)
    return result


def features(wave, clean):
    a,b=envelope(wave),envelope(clean)
    rms=float(np.sqrt(np.mean(wave**2)));peak=float(np.max(abs(wave)))
    return dict(comp_error=float(abs(np.std(a)-np.std(b))),rms=rms,
        dynamic_std=float(np.std(a)),peak=peak,
        crest_db=float(20*np.log10(max(peak,1e-20)/max(rms,1e-20))),
        envelope_correlation_C=corr(a,b),envelope=a.tolist())


def mechanism():
    import librosa
    binding=read(OUT/'b1-official-validation/binding.json')
    engine=read(LOCAL/'execution/binding.json')
    assert binding['input_pins']==engine['input_pins']
    assert engine['runtime']['support_frames']==1320960
    assert engine['scope']=='official_val'
    rows=[r for r in binding['rows'] if 'comp' in r['attributes']]
    assert len(rows)==28 and len({r['source_id'] for r in rows})==27
    outer=[index(f'outer-{f}-result.json') for f in range(5)]
    predictions={p['sample_id']:(p,o['choice']['config']) for o in outer for p in o['evaluation']['predictions']}
    signed={r['sample_id']:(predictions[r['sample_id']][0]['candidate']['errors']['comp']-
        predictions[r['sample_id']][0]['baseline']['errors']['comp'])/
        predictions[r['sample_id']][0]['fitting_denominators']['comp'] for r in rows}
    ordered=sorted(signed,key=lambda sid:(signed[sid],sid))
    chosen=dict(worst=ordered[-3:][::-1],median=ordered[12:15])
    selected=set(chosen['worst']+chosen['median'])
    result=[]; file_pins=[]; figures=[]; render_pins=[]
    for row in rows:
        stop();sid=row['sample_id'];waves={}
        for branch,path in engine['paths'][sid].items():
            assert artifact(path)['sha256']==binding['input_pins'][sid][branch]
            info=sf.info(path);expected=1323000 if branch in ('X','C') else 1320960
            assert info.samplerate==44100 and info.channels==2 and info.frames==expected and info.subtype=='PCM_16'
            a,sr=sf.read(path,dtype='float64',always_2d=True);waves[branch]=a[:1320960]
            file_pins.append(artifact(path))
        p,cfg=predictions[sid]
        float_stats={};diagnostics={}
        for branch in ('B1-0','B1-C'):
            y,diag=transfer(waves['X'],waves['V'],waves['S'],branch)
            _,waves[branch]=pcm(y);diagnostics[branch]=diag
            float_stats[branch]=dict(comp_error=compression(y,waves['C']),
                out_of_range_fraction=float(np.mean(abs(y)>1)))
        if p['branch']=='S':
            waves['outer']=waves['S'];diagnostics['outer']=dict(route='S')
        else:
            config=replace(SelectionConfig(**cfg),transfer=p['branch'])
            y,diag=render(waves['X'],waves['V'],waves['S'],config,scope='official_val')
            raw,waves['outer']=pcm(y);diagnostics['outer']=diag
            spec=dict(inputs={b:binding['input_pins'][sid][b] for b in ('X','V','S')},
                branch=p['branch'],config=dict(cfg,transfer=p['branch']),runtime=hash_value(engine['runtime']))
            path=LOCAL/'execution/renders'/(hash_value(spec)+'.json');receipt=read(path)
            assert receipt['specification']==spec
            assert hashlib.sha256(raw).hexdigest()==receipt['pcm_sha256']
            assert hashlib.sha256(raw_array_bytes(y)).hexdigest()==receipt['float_sha256']
            render_pins.append(artifact(path))
            float_stats['outer']=dict(comp_error=compression(y,waves['C']),
                out_of_range_fraction=float(np.mean(abs(y)>1)))
        values={b:features(a,waves['C']) for b,a in waves.items()}
        for branch,expected in [('X',p['input_errors']['comp']),('S',p['baseline']['errors']['comp']),('outer',p['candidate']['errors']['comp'])]:
            assert abs(values[branch]['comp_error']-expected)<1e-12
        ratio_detail=[]
        if sid in selected:
            config=SelectionConfig(**cfg)
            for channel in range(2):
                transforms={b:librosa.stft(waves[b][:,channel],n_fft=2048,hop_length=512,
                    win_length=2048,window='hann',center=True,pad_mode='constant') for b in ('X','V','S','C')}
                v,s=abs(transforms['V']),abs(transforms['S'])
                eps=max(LOCK.eps_relative*float(v.max()),np.finfo(float).tiny)
                raw=s/np.maximum(v,eps);clamped=np.clip(raw,1/config.clamp_factor,config.clamp_factor)
                smoothed,diag=smooth_ratio(v,s,config)
                def effective(r):return np.sqrt(np.sum((v*r)**2,axis=0)/np.maximum(np.sum(v*v,axis=0),1e-30))
                target=np.sqrt(np.sum(abs(transforms['C'])**2,axis=0)/np.maximum(np.sum(abs(transforms['X'])**2,axis=0),1e-30))
                gains={name:effective(a) for name,a in [('raw',raw),('clamped',clamped),('smoothed',smoothed)]}
                ratio_detail.append(dict(channel=channel,diagnostics=diag,
                    target_gain_C_over_X=target.tolist(),
                    gains={k:a.tolist() for k,a in gains.items()},
                    target_gain_correlations={k:corr(a,target) for k,a in gains.items()},
                    log_gain_std={k:float(np.std(np.log(np.maximum(a,1e-30)))) for k,a in gains.items()}))
            figures.append(dict(sample_id=sid,category='worst' if sid in chosen['worst'] else 'median',
                signed_guard_contribution=signed[sid],features=values,ratio_detail=ratio_detail))
        for v in values.values():v.pop('envelope') if sid not in selected else None
        result.append(dict(sample_id=sid,source_id=row['source_id'],attributes=row['attributes'],
            fold=p['fold'],outer_branch=p['branch'],outer_config=cfg,
            signed_normalized_delta=signed[sid],features=values,float_features=float_stats,
            render_diagnostics=diagnostics))
        print(json.dumps(dict(phase='validation_mechanism',completed=len(result),expected=28,sample_id=sid)),flush=True)
    write(DEST/'mechanism.json',dict(utc=now(),scope='official_val',status='PASS',
        samples=result,selected_cases=chosen,figures=figures,input_files=file_pins,
        reconstructed_outer_receipts=render_pins,pcm_hash_checks=len(render_pins),
        official_score_repeats=0,new_trials=0,new_gpu_hours=0,
        fixed_B1_diagnostic_renders=56,descriptive_only=True,
        definition='Independent waveform feature arithmetic; no scorer/PQ invocation and no official score cache writes'))
    return dict(status='PASS',samples=len(result),pcm_hash_checks=len(render_pins))


def ledger():
    binding=read(OUT/'b1-official-validation/binding.json');runtime=read(LOCAL/'execution/binding.json')['runtime']
    final=[index(p.name) for p in sorted(STUDY.glob('final-*.json')) if len(p.stem)==70]
    assert len(final)==150
    evaluated=[r for r in final if r['status']=='EVALUATED']
    assert len(evaluated)==147 and sum(r['status']=='UNAVAILABLE' for r in final)==3
    rows=binding['rows'];comp=[r for r in rows if 'comp' in r['attributes']]
    records=[];seen=set();receipts=0
    for item in evaluated:
        stop();bundle=content(item['bundle_evidence'])
        table,_=validate_bundle(bundle,rows=rows,config=SelectionConfig(**item['config']),
            input_pins=binding['input_pins'],runtime=runtime,scope='official_val')
        for row in comp:
            sid=row['sample_id']
            for branch in ('X','S','B1-0','B1-C'):
                rp=bundle['receipts'][branch][sid]
                request=dict(audio=rp['render']['pcm_sha256'],clean=binding['input_pins'][sid]['C'],
                    attributes=row['attributes'],runtime=hash_value(runtime))
                path=LOCAL/'execution/metrics'/hash_value(request)/'result.json'
                if str(path) not in seen:
                    saved=read(path);assert saved['request']==request
                    assert artifact(saved['render']['path'])==saved['render']
                    rendered=read(saved['render']['path'])
                    assert rendered['shape']==[1320960,2]
                    assert rendered['specification']['inputs']=={b:binding['input_pins'][sid][b] for b in ('X','V','S')}
                    assert saved['scores']==table[branch][sid]
                    seen.add(str(path));receipts+=1
                records.append(dict(config_sha256=item['config_sha256'],sample_id=sid,branch=branch,
                    config=item['config'],comp_error=table[branch][sid]['errors']['comp']))
    config_records=[]
    for item in evaluated:
        ps=[p for f in item['evaluation']['folds'] for p in f['predictions'] if 'comp' in p['attributes']]
        config_records.append(dict(config_sha256=item['config_sha256'],**item['config'],
            mean_comp_error=float(np.mean([p['candidate']['errors']['comp'] for p in ps])),
            signed_normalized_change=float(np.mean([(p['candidate']['errors']['comp']-p['baseline']['errors']['comp'])/p['fitting_denominators']['comp'] for p in ps])),
            feasible=item['evaluation']['summary']['feasible']))
    correlations={}
    for branch in ('ALL','B1-0','B1-C','route'):
        sub=[r for r in config_records if branch=='ALL' or r['transfer']==branch]
        correlations[branch]=dict(n=len(sub),spearman={})
        for k in ('alpha','time_width','frequency_width','clamp_factor'):
            x=[r[k] for r in sub];y=[r['signed_normalized_change'] for r in sub]
            value=float(spearmanr(x,y).statistic) if len(set(x))>1 and len(set(y))>1 else None
            correlations[branch]['spearman'][k]=value
    events=[json.loads(line) for line in (STUDY/'journal/events.jsonl').read_text().splitlines()]
    slots={e['details']['slot_id']:e['details'] for e in events if 'slot_id' in e['details']}
    inner=[]
    for slot in slots.values():
        if slot['status']!='COMPLETE':continue
        trial=content(slot['result']['evidence']['evaluation'])
        bundle=content(trial['bundle_evidence'])
        subrows=[r for r in rows if r['sample_id'] in bundle['scores']['X']]
        table,_=validate_bundle(bundle,rows=subrows,config=SelectionConfig(**slot['config']),
            input_pins={r['sample_id']:binding['input_pins'][r['sample_id']] for r in subrows},
            runtime=runtime,scope='official_val')
        inner.append(dict(slot_id=slot['slot_id'],fold=slot['fold'],config=slot['config'],
            config_sha256=slot['config_sha256'],evaluation_summary=trial['evaluation']['summary'],
            comp_scores={b:{r['sample_id']:table[b][r['sample_id']]['errors']['comp']
                for r in subrows if 'comp' in r['attributes']} for b in table}))
    assert len(inner)==148 and any(r['slot_id']==37 for r in inner)
    result=dict(utc=now(),status='PASS',evaluated=147,unavailable=3,comp_samples=28,
        original_inner_evaluations=inner,inner_evaluations_count=148,
        unique_metric_receipts_checked=receipts,per_sample_records=records,
        configuration_records=config_records,associations=correlations,
        causal=False,all_sampled_configs_retained=True,new_official_metric_calls=0)
    write(DEST/'ledger.json',result)
    return dict(status='PASS',evaluated=147,unique_metric_receipts_checked=receipts)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['controls','mechanism','ledger']);a=parser.parse_args()
    stop();start=time.monotonic();before=resource.getrusage(resource.RUSAGE_SELF)
    result=dict(status='FAIL')
    try:
        with threadpool_limits(limits=2):result=globals()[a.stage]()
    except BaseException as exc:
        result=dict(status='FAIL',error_type=type(exc).__name__,error=str(exc))
        raise
    finally:
        after=resource.getrusage(resource.RUSAGE_SELF)
        write(DEST/(a.stage+'-execution.json'),dict(utc=now(),source=artifact(__file__),
            wall_seconds=time.monotonic()-start,cpu_seconds=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime,
            result=result,new_gpu_hours=0))
    print(json.dumps(dict(stage=a.stage,**{k:v for k,v in result.items() if k in ('status','samples','evaluated','pcm_hash_checks','unique_metric_receipts_checked')})))


if __name__=='__main__':main()
