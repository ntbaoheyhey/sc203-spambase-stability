"""Frozen v25i residual pilots. Scientific execution is Kaggle-only."""
import json,time,csv,hashlib,tempfile
from pathlib import Path
from types import SimpleNamespace

PARAMS=dict(n_fft=2048,hop=512,alpha=.25,coherence_floor=.8,edit_scale=.5,
            residual_rms_cap=.10,ridge=.01,calibration_shrink=.25,correction_bound=.10)

def spectral(x):
    import scipy.signal as sg
    return sg.stft(x.T,fs=44100,nperseg=2048,noverlap=1536,boundary='zeros',padded=True)[2]

def invert(z,n):
    import scipy.signal as sg
    return sg.istft(z,fs=44100,nperseg=2048,noverlap=1536,boundary=True)[1].T[:n]

def render(method,x,v,s):
    import numpy as np
    from scipy.ndimage import uniform_filter1d as smooth
    assert x.shape==v.shape==s.shape and x.ndim==2 and x.shape[1]==2
    if np.array_equal(x,v):return s.copy()
    xx,vv,ss=map(spectral,(x,v,s));r=xx-vv;e=ss-vv
    if method=='M02':
        cross=smooth((xx*vv.conj()).real,9,axis=-1)+1j*smooth((xx*vv.conj()).imag,9,axis=-1)
        coh=np.abs(cross)**2/(smooth(abs(xx)**2,9,axis=-1)*smooth(abs(vv)**2,9,axis=-1)+1e-12)
        gate=np.clip((coh-.8)/.2,0,1)/(1+(abs(e)/(.5*(abs(vv)+1e-6)))**2)
        delta=invert(.25*gate*r,len(s))
    elif method=='M03':
        # Real inner product on both stereo channels, per time-frequency bin.
        dot=np.sum((r*e.conj()).real,axis=0,keepdims=True)
        proj=dot/(np.sum(abs(e)**2,axis=0,keepdims=True)+1e-12)
        delta=invert(.25*(r-proj*e),len(s))
    else:raise ValueError(method)
    cap=.1*np.sqrt(np.mean(s*s));rms=np.sqrt(np.mean(delta*delta))
    delta*=min(1.,cap/(rms+1e-12))
    return np.clip(s+delta,-1,1)

def fit_correction(pairs):
    import numpy as np
    numerator=denominator=None
    for c,cv in pairs:
        cc,vv=map(spectral,(c,cv))
        a=np.sum(cc*vv.conj(),axis=(0,2));b=np.sum(abs(vv)**2,axis=(0,2))
        numerator=a if numerator is None else numerator+a
        denominator=b if denominator is None else denominator+b
    ridge=.01*max(float(denominator.mean()),1e-12)
    h=(numerator+ridge)/(denominator+ridge)
    d=.25*(h-1);d*=np.minimum(1.,.1/(abs(d)+1e-12))
    return 1+d

def apply_correction(s,h):
    import numpy as np
    return np.clip(invert(spectral(s)*h[None,:,None],len(s)),-1,1)

def fixtures():
    import numpy as np
    from method_v25i_stats import fad,reference_fad
    rng=np.random.default_rng(13);s=rng.normal(0,.05,(8192,2));x=rng.normal(0,.05,s.shape)
    for name in ['M02','M03']:
        assert np.array_equal(render(name,x,x,s),s)
        z=render(name,x,s,s);assert z.shape==s.shape and np.isfinite(z).all()
        assert np.sqrt(np.mean((z-s)**2))<=.1*np.sqrt(np.mean(s*s))+1e-10
        assert np.array_equal(render(name,np.zeros_like(s),np.zeros_like(s),np.zeros_like(s)),np.zeros_like(s))
    h=fit_correction([(s,s)]);assert np.max(abs(h-1))<1e-10
    assert np.max(abs(apply_correction(s,h)-s))<1e-10
    parity=[]
    for n,d in [(24,32),(24,512),(8,32)]:
        a=rng.normal(size=(n,d))*.01;b=rng.normal(size=(n,d))*.01
        error=abs(fad(a,b)-reference_fad(a,b));assert error<1e-6
        parity.append(dict(n=n,d=d,error=error))
    from method_v25i_stats import necessary_gate
    rows=[dict(source_id=str(i),scores={a:dict(pq=7.,visqol=dict(value=4.),ssim=.6,kl_x1000=1.) for a in ['M02','sonicmaster']}) for i in range(24)]
    first=necessary_gate(rows,'M02');assert first==necessary_gate(rows,'M02') and first['verdict']=='KILL'
    return dict(status='PASS',zero_residual=True,identity=True,stereo_finite=True,energy_cap=True,bootstrap_determinism=True,fad_parity=parity)

def main(spec):
    assert Path('/kaggle/input').exists(),'Kaggle-only scientific computation'
    import numpy as np,soundfile as sf,torch
    from metric_runtime import Metrics,FRAMES,sha
    import ablation_metrics
    from runlog import append_run,FIELDS
    from method_v25i_stats import necessary_gate
    start=time.monotonic();out=Path('method-pilot');out.mkdir();torch.set_num_threads(2)
    def write(name,value):(out/name).write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')
    for name,digest in spec['source_hashes'].items():assert sha(name)==digest
    assert spec['params']==PARAMS
    split=spec['split'];fitids={r['source_id'] for r in split['fit']};devids={r['source_id'] for r in split['dev']}
    reserveids={r['source_id'] for r in split['reserve']}
    assert len(fitids)==16 and len(devids)==24 and len(reserveids)==10
    assert not fitids&devids and not reserveids&(fitids|devids)
    assert all(r['official_split']=='train' for role in ['fit','dev','reserve'] for r in split[role])
    write('fixtures.json',fixtures())
    records={};clean={};roots={}
    for pin in spec['baseline_pins']:
        hits=[p for p in Path('/kaggle/input').rglob('fgd-baseline-scored/result.json') if sha(p)==pin['sha256']]
        assert len(hits)==1;path=hits[0];data=json.loads(path.read_text());lock=path.parent/'run-lock.json'
        assert sha(lock)==pin['run_lock_sha256']
        assert json.loads(lock.read_text())['metric_binding']==spec['binding']
        for row in data['rows']:
            assert row['official_split']=='train' and row['manifest_sha256']==split['manifest_sha256']
            assert row['sample_id'] not in records
            records[row['sample_id']]=row;roots[row['sample_id']]=path.parent
        for row in data['clean_rows']:clean[row['source_id']]=row
    def loadrow(row,arm):
        record=records[row['id']];root=roots[row['id']]
        if arm=='clean':path=root/row['source_id']/'C.wav';digest=record['clean_sha256']
        else:path=root/row['id']/(arm+'.wav');digest=record['audio_hashes'][arm]
        assert sha(path)==digest
        w,sr=sf.read(path,dtype='float64',always_2d=True)
        assert sr==44100 and w.shape==(FRAMES,2) and np.isfinite(w).all()
        assert record['source_id']==row['source_id'] and record['attributes']==row['specifics']
        return w,path
    cfg=SimpleNamespace(mode='EXACT',persistent=True,two_gpu=False,vae_fp16=False,amp=False,skip_redundant=True,steps=10,solver='Euler',guidance=1.,seed=0,vae_mode='mode',prompt_mode='given',input_gain='none',clamp=True,stitch='official')
    def logrun(item,wall,params):
        append_run(out/'RUN_REGISTRY.csv',spec,cfg,dict(id=item,source_id=item,official_split='train'),wall,params)
    h=None
    if spec['method']=='M05':
        cvs={}
        for pin in spec['generation_pins']:
            hits=[p for p in Path('/kaggle/input').rglob('fgd-baseline-generated/result.json') if sha(p)==pin['sha256']]
            assert len(hits)==1;p=hits[0];g=json.loads(p.read_text())
            for row in g['rows']:
                assert row['official_split']=='train' and row['manifest_sha256']==split['manifest_sha256']
                cp=p.parent.parent/row['clean_receipt']['path']
                assert sha(cp)==row['clean_receipt']['sha256'];cr=json.loads(cp.read_text())
                assert cr['source_id']==row['source_id'] and cr['C_pcm16_sha256']==row['C_pcm16_sha256']
                cvs[row['source_id']]=(cp.parent/'Cv.wav',cr['hashes']['Cv.wav'],cr['C_pcm16_sha256'])
        def pairs():
            for row in split['fit']:
                c,_=loadrow(row,'clean');p,d,csha=cvs[row['source_id']];assert sha(p)==d
                assert d==clean[row['source_id']]['audio_hashes']['Cv']
                assert clean[row['source_id']]['audio_hashes']['clean']==records[row['id']]['clean_sha256']
                cv,sr=sf.read(p,dtype='float64',always_2d=True);assert sr==44100 and cv.shape==c.shape and np.isfinite(cv).all()
                yield c,cv
        begin=time.monotonic();h=fit_correction(pairs());np.save(out/'frozen_correction.npy',h)
        write('fit.json',dict(fit_sources=sorted(fitids),dev_accessed=False,coefficient_sha256=sha(out/'frozen_correction.npy'),params=PARAMS))
        logrun('M05-fit',time.monotonic()-begin,dict(operation='fit',method='M05',sources=sorted(fitids)))
        h.setflags(write=False)
    def scratch(_root,_request,calc):
        with tempfile.TemporaryDirectory(prefix='visqol-',dir=out) as d:return calc(Path(d))
    ablation_metrics.sealed=scratch
    evaluator=Metrics(spec);extra=ablation_metrics.Extras(evaluator,spec);assert evaluator.binding==spec['binding']
    rows=[]
    for row in spec['rows']:
        assert row['source_id'] in devids
        begin=time.monotonic();x,_=loadrow(row,'input');v,_=loadrow(row,'vae');s,_=loadrow(row,'sonicmaster');c,cp=loadrow(row,'clean')
        baseline=records[row['id']];cleanrec=clean[row['source_id']]
        assert cleanrec['audio_hashes']['clean']==baseline['clean_sha256']
        outputs={}
        if spec['method']=='blend':
            outputs={f'blend{a}':np.clip((1-a)*s+a*x,-1,1) for a in [.1,.25,.5,.75]}
        elif spec['method']=='M05':outputs={'M05':apply_correction(s,h)}
        else:outputs={spec['method']:render(spec['method'],x,v,s)}
        scores={k:baseline['scores'][k] for k in ['input','sonicmaster','M1']};hashes={k:baseline['audio_hashes'][k] for k in scores}
        for name,wave in outputs.items():
            dest=out/(row['id']+'-'+name+'.wav');sf.write(dest,wave,44100,subtype='PCM_16')
            scores[name]=dict(evaluator.score(dest,cp,row['specifics'],'cheap'),pq=evaluator.score(dest,None,[],'pq'),clap=evaluator.score(dest,None,[],'clap'),visqol=extra.visqol(dest,cp))
            hashes[name]=sha(dest)
            logrun(row['id']+':'+name,time.monotonic()-begin,dict(operation='render_and_score',method=name,params=PARAMS,metric_binding=evaluator.binding,baseline_reused=True,clean_used_for_render=False))
            begin=time.monotonic()
        result=dict(source_id=row['source_id'],sample_id=row['id'],scores=scores,audio_hashes=hashes,clean=cleanrec['scores']['clean'],clean_sha256=baseline['clean_sha256'],baseline_result_pins=spec['baseline_pins'])
        rows.append(result)
        with (out/'per_item.jsonl').open('a') as f:f.write(json.dumps(result,allow_nan=False)+'\n')
        print('METHOD_SCORED',spec['method'],len(rows),len(spec['rows']),flush=True)
    if spec['method']!='blend':write('necessary_gate.json',necessary_gate(rows,spec['method']))
    with (out/'RUN_REGISTRY.csv').open() as f:rr=list(csv.DictReader(f))
    for r in rr:r['gpu_h']='0';r['metrics_ref']=spec['kernel_ref']+'/method-pilot/per_item.jsonl'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(rr)
    write('result.json',dict(status='COMPLETE_METHOD_PILOT',method=spec['method'],n_sources=len(rows),wall_s=time.monotonic()-start,gpu_h=0,metric_binding=evaluator.binding,split_sha256=spec['split_sha256'],params=PARAMS,training_sources=16 if h is not None else 0,official_split='train',fresh_test_accessed=False,per_item_sha256=sha(out/'per_item.jsonl')))
