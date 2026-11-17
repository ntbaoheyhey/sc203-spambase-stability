"""Pinned K1+/K6 TRAIN pilot scores using the K4 support contract; Kaggle only."""
import csv,hashlib,inspect,json,time,uuid
from datetime import datetime,timezone
from pathlib import Path

def write_line(path,row):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('a') as f:f.write(json.dumps(row,allow_nan=False)+'\n')

def chunk2_diagnostic(pin,item,clean,out,evaluator,vis):
    """Auxiliary tail comparison; never part of whole-clip or method gates."""
    import numpy as np
    import soundfile as sf
    import tempfile
    from metric_runtime import sha
    from align import estimate_lag,compensate
    from segments import local_pair
    hits=[p for p in Path('/kaggle/input').rglob(pin['path']) if p.is_file() and sha(p)==pin['sha256']]
    assert len(hits)==1
    wave,rate=sf.read(hits[0],dtype='float64',always_2d=True)
    assert rate==44100 and wave.shape==(441000,2)
    reference=clean[20*rate:1320960]
    candidate=wave[:len(reference)]
    lag=estimate_lag(candidate,reference,4410,'xcorr',rate)
    gcc=estimate_lag(candidate,reference,4410,'gcc_phat',rate)
    for aligned in [False,True]:
        if aligned and lag['lag_samples'] is None:
            write_line(out/'missing.jsonl',dict(source_id=item['source_id'],arm='chunk2',
                region='tail',aligned=True,reason='undefined_auxiliary_tail_lag'))
            continue
        if aligned:
            a,b,support=compensate(candidate,reference,lag['lag_samples'],gain_match=False)
        else:
            a,b=candidate,reference
            support=dict(common_frames=len(a),lag_samples=0,candidate_trim=0,reference_trim=0)
        scalar=evaluator.ns['scalar'](a,b,[])
        with tempfile.TemporaryDirectory(prefix='chunk2-score-') as td:
            path=Path(td)/'candidate.wav'
            sf.write(path,a,rate,subtype='FLOAT')
            pq=float(evaluator.pq.forward([dict(path=str(path))])[0]['PQ'])
        row=dict(source_id=item['source_id'],item_id=item['item_id'],arm='chunk2',
            domain=item['domain'],group=item['group'],input_group=item['input_group'],
            aligned=aligned,region='tail',kind='target',start=20*rate,stop=1320960,
            support=support,support_rule='auxiliary pair-only tail alignment; not in gates',
            lag_xcorr=lag['lag_samples'],lag_gcc=gcc['lag_samples'],pq=pq,
            visqol=vis(a,b,rate),mel_ssim=float(scalar['ssim']),
            kl_x1000=float(scalar['kl_x1000']),kl=float(scalar['kl_x1000'])/1000,
            **local_pair(a,b))
        assert all(np.isfinite(row[k]) for k in ['pq','visqol','mel_ssim','kl'])
        write_line(out/'rows'/f'{item["source_id"]}-chunk2.jsonl',row)

def main(spec):
    assert Path('/kaggle/input').exists(),'All audio/scientific computation stays on Kaggle'
    import importlib.metadata as md
    import numpy as np
    import soundfile as sf
    import torch
    from metric_runtime import Metrics,sha
    from ablation_metrics import Extras
    from segments import WindowVisqol,local_pair
    from align import estimate_lag
    from k4_contract import N,SR,windows,crop,common_limits,native_status
    N=int(spec.get('support_frames',N))
    assert N in [1320960,1323000]
    support_id=spec.get('support_id','common')
    assert support_id==('full' if N==1323000 else 'common')
    ARMS=tuple(spec['arms'])
    from runlog import FIELDS
    import subprocess,sys,tempfile
    torch.set_num_threads(2)
    started=time.perf_counter();out=Path(spec.get('output_root','paired-score'));out.mkdir(parents=True,exist_ok=False)
    profile=spec.get('scoring_profile','position')
    assert profile in ['position','decision']
    assert len(spec['entries'])==(1 if spec.get('decision_parity') else 4)
    if spec.get('decision_parity'):assert profile=='decision'
    assert {r['source_id'] for r in spec['entries']}==set(spec['source_ids'])
    for r in spec['entries']:
        assert r['official_split']=='train' and set(r['arms'])==set(ARMS)
        assert r['domain'] in ['vocal','no_vocal']
        assert all(p['source_id']==r['source_id'] and p['frames']==1323000 for p in r['arms'].values())
    with (out/'unit-tests.log').open('w') as log:
        subprocess.run([sys.executable,'-m','unittest','test_k4','-v'],stdout=log,stderr=log,check=True)
    evaluator=Metrics(spec,learned=True);extra=Extras(evaluator,spec);vis=WindowVisqol(extra.binary,extra.model)
    import audiobox_aesthetics.infer as pq_module
    pq_source=inspect.getsource(pq_module);assert md.version('audiobox-aesthetics')=='0.0.4'
    (out/'audiobox-infer-source.txt').write_text(pq_source)
    (out/'runtime.json').write_text(json.dumps(dict(binding=evaluator.binding,pq_version=md.version('audiobox-aesthetics'),pq_source_sha256=sha(out/'audiobox-infer-source.txt'),device='cpu',dtype='float32',source_hashes=spec['source_hashes']),indent=2)+'\n')
    regions=windows(N)
    if profile=='decision':
        regions=[r for r in regions if r['region'] in ['head','tail','whole']]
    else:
        regions.append(dict(region='first10',kind='target',start=0,stop=10*SR))
    if spec['item']=='k3':regions.append(dict(region='last3',kind='target',start=27*SR,stop=N))
    (out/'windows.json').write_text(json.dumps(regions,indent=2)+'\n')
    index={}
    for pin in [p for row in spec['entries'] for p in row['arms'].values()]:
        key=(pin['path'],pin['sha256'])
        if key in index:continue
        hits=[p for p in Path('/kaggle/input').rglob(pin['path']) if p.is_file() and sha(p)==pin['sha256']]
        assert len(hits)==1,'Pinned archived waveform not uniquely mounted'
        index[key]=hits[0]
    all_counts={};registry=[];completed=[]
    for item in spec['entries']:
        sid=item['source_id'];waves={};audio_pins={}
        for arm,pin in item['arms'].items():
            path=index[pin['path'],pin['sha256']];wave,rate=sf.read(path,dtype='float64',always_2d=True)
            assert rate==SR and wave.shape==(pin['frames'],2) and np.isfinite(wave).all()
            waves[arm]=wave[:N];audio_pins[arm]=dict(ref=pin['source_ref'],path=pin['path'],sha256=pin['sha256'],original_frames=pin['frames'],common_frames=N)
        clean=waves['C'];lag_rows={}
        for arm in ARMS:
            lag_rows[arm]={m:estimate_lag(waves[arm],clean,4410,m,SR) for m in ['xcorr','gcc_phat']}
        lags={a:r['xcorr']['lag_samples'] for a,r in lag_rows.items()};limits=common_limits(list(lags.values()),N)
        write_line(out/'alignment.jsonl',dict(source_id=sid,item_id=item['item_id'],global_lags=lag_rows,aligned_common_limits=limits,base_trim_frames=1323000-N,support_id=support_id,audio=audio_pins))
        for arm in ARMS:
            begin=time.perf_counter();counts=0;cache={}
            if spec['item']=='k2' and arm not in ['C','X']:
                from artifact_features import basic_compare
                features=basic_compare(waves[arm],clean,SR,codes=['E3','E5'])
                write_line(out/'diagnostics'/'e3-e5.jsonl',dict(source_id=sid,arm=arm,
                    support_id=support_id,support_frames=N,aligned=False,features=features,
                    feature_code_sha256=spec['source_hashes']['artifact_features.py'],
                    interpretation='Descriptive unvalidated continuous features; E3 envelope decorrelation, E5 derivative/flatness composite'))
            for aligned in [False,True]:
                if aligned and limits is None:
                    write_line(out/'missing.jsonl',dict(source_id=sid,arm=arm,aligned=True,reason='one_or_more_undefined_global_lags'));continue
                lag=lags[arm] if aligned else 0;lim=limits if aligned else (0,N)
                # Preserve the reference clock when folding errors modulo the VAE hop.
                if profile=='position':
                    aa,bb,ss=crop(waves[arm],clean,dict(start=0,stop=N),lag,lim)
                    phase=np.arange(ss['reference_start'],ss['reference_stop'])%2048
                    count=np.bincount(phase,minlength=2048)
                    mse=np.mean((aa-bb)**2,axis=1)
                    phase_mse=np.bincount(phase,weights=mse,minlength=2048)/count
                    write_line(out/'phase'/f'{sid}-{arm}.jsonl',dict(source_id=sid,arm=arm,aligned=aligned,support=ss,phase_mse=phase_mse.tolist(),phase_counts=count.tolist(),period_samples=2048))
                for region in regions:
                    a,b,support=crop(waves[arm],clean,region,lag,lim)
                    identity=dict(source_id=sid,item_id=item['item_id'],domain=item['domain'],group=item['group'],input_group=item['input_group'],arm=arm,aligned=aligned,**region,support=support,support_id=support_id)
                    if a is None:
                        write_line(out/'missing.jsonl',identity);continue
                    # All arms share reference support on aligned rows. No local gain or lag fitting.
                    key=(support['candidate_start'],support['candidate_stop'],support['reference_start'],support['reference_stop'],region['kind']=='block2048',region['kind']=='whole')
                    if key in cache:values,embed=cache[key]
                    else:
                        n=len(a);values=dict(mse=float(np.mean((a-b)**2)),rms=float(np.sqrt(np.mean(a*a))),reference_rms=float(np.sqrt(np.mean(b*b))))
                        stereo=evaluator.ns['stereo_energy_ratio'];values['stereo_ratio']=float(stereo(a));values['reference_stereo_ratio']=float(stereo(b));values['stereo_abs_error']=abs(values['stereo_ratio']-values['reference_stereo_ratio'])
                        values['low_reference_energy']=values['reference_rms']<1e-8
                        if n>=2048:
                            ma,mb=evaluator.ns['logmel'](a),evaluator.ns['logmel'](b)
                            bins=min(ma.shape[1],mb.shape[1]);values['kl']=float(evaluator.ns['compute_kl'](ma,mb));values['kl_x1000']=values['kl']*1000
                            values['mel_ssim']=float(evaluator.ns['compute_ssim'](ma,mb)) if bins>=7 else None
                            values.update(local_pair(a,b))
                        else:bins=0;values.update(kl=None,kl_x1000=None,mel_ssim=None,si_sdr_local=None,lsd_local=None)
                        values['metric_status']=native_status(region['kind'],n,bins)
                        values.update(pq=None,visqol=None);embed=None
                        if region['kind']!='block2048':
                            with tempfile.TemporaryDirectory(prefix='k4-window-') as td:
                                p=Path(td)/'candidate.wav';sf.write(p,a,SR,subtype='FLOAT')
                                values['pq']=float(evaluator.pq.forward([dict(path=str(p))])[0]['PQ'])
                            if n>=3*SR:
                                if region['kind']=='whole':
                                    scores=[vis(x,y,SR) for x,y in zip(np.array_split(a,3),np.array_split(b,3))];values['visqol']=float(np.mean(scores));values['visqol_crops']=scores
                                else:values['visqol']=vis(a,b,SR)
                            embed=evaluator.clap(a)
                        for k,v in values.items():
                            if isinstance(v,float):assert np.isfinite(v),k
                        cache[key]=(values,embed)
                    record=dict(identity,**values)
                    if region['kind']=='native1s':
                        record['local_lag_xcorr']=estimate_lag(a,b,min(4410,len(a)-1),'xcorr',SR)['lag_samples']
                    if region['kind']=='block2048':
                        k=support['reference_start'];q=support['candidate_start']
                        record['boundary_jump_abs']=float(np.abs(waves[arm][q]-waves[arm][q-1]).mean()) if q>0 else None
                        record['reference_boundary_jump_abs']=float(np.abs(clean[k]-clean[k-1]).mean()) if k>0 else None
                    write_line(out/'rows'/f'{sid}-{arm}.jsonl',record);counts+=1
                    if embed is not None:
                        write_line(out/'embeddings'/f'{sid}-{arm}.jsonl',dict(identity,embedding=embed,metric_status=values['metric_status']['clap']))
                print('K4_ARM_ALIGNMENT',sid,arm,aligned,counts,flush=True)
            seconds=time.perf_counter()-begin
            row={k:'' for k in FIELDS};row.update(run_id=uuid.uuid4().hex,date_utc=datetime.now(timezone.utc).isoformat(),job=spec['job'],account=spec['account'],code_commit=spec['code_commit'],engine_mode='FRESH_TRAIN_PAIRED_SCORE',split='train',n_items=1,item_list_sha256=hashlib.sha256(item['item_id'].encode()).hexdigest(),seed=20261117,other_params_json=json.dumps(dict(operation='fresh_paired_position_scoring',source_id=sid,arm=arm,rows=counts,cohort_sha256=spec['cohort_sha256'],evaluator_binding=evaluator.binding,support_id=support_id,support_frames=N)),outputs_ref=spec['kernel_ref']+'/'+str(out)+'/rows/'+sid+'-'+arm+'.jsonl',metrics_ref=spec['kernel_ref']+'/'+str(out)+'/rows/'+sid+'-'+arm+'.jsonl',wall_s=seconds,s_per_item=seconds,gpu_h=0,backfilled=0)
            registry.append(row);all_counts[sid+'-'+arm]=counts
        if item.get('chunk2') and profile=='position':
            chunk2_diagnostic(item['chunk2'],item,clean,out,evaluator,vis)
        completed.append(sid)
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(registry)
    pins=[dict(path=str(p.relative_to(out)),sha256=sha(p),bytes=p.stat().st_size) for p in sorted(out.rglob('*')) if p.is_file()]
    result=dict(status='COMPLETE_FRESH_PAIRED_SCORE_PART',part=spec['part'],source_ids=completed,n_sources=len(completed),counts=all_counts,cohort_sha256=spec['cohort_sha256'],evaluator_binding=evaluator.binding,wall_s=time.perf_counter()-started,gpu_h=0,official_split='train',fresh_test_accessed=False,new_inference_calls=0,item=spec['item'],arms=list(ARMS),files=pins,source_bootstrap='separate aggregate after16/16 collected',limitations=['Pilot only; no scale WIN verdict','Native1s PQ/CLAP exploratory; block PQ/ViSQOL/CLAP NA','Aligned uses intersection across all arms; raw retained'])
    result.update(support_id=support_id,support_frames=N,baseline_decode_missing_frames=2040 if spec['item']=='k3' else None)
    result.update(scoring_profile=profile,source_hashes=spec['source_hashes'])
    if profile=='decision':
        result['limitations']=['Decision regions only; position and chunk2 diagnostics omitted by v28a',
                              'Aligned uses intersection across all arms; raw retained',
                              'K3 retains preregistered last3 target; no change to gate or estimator']
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ['files','counts']}),flush=True)
