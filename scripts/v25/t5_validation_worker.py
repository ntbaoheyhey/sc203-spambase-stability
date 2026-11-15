"""Paired-source synthetic injection validation. All numerical work is Kaggle-only."""
import csv
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import time


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists()
    import numpy as np
    import soundfile as sf
    from artifact_features import basic_compare,pitch_profile,pitch_compare
    from injections import inject,world_variants,STRENGTHS,fit
    from detectors import comb_features,drift_features
    from runlog import append_run,FIELDS
    out=Path('t5-validation');out.mkdir();started=time.perf_counter()
    roots=[p for p in Path('/kaggle/input').rglob('t5-assets/result.json') if sha(p)==spec['assets_sha256']]
    assert len(roots)==1
    assets=json.loads(roots[0].read_text());root=roots[0].parent
    assert assets['status']=='COMPLETE_T5_C_CV_STEMS' and assets['n_sources']==40 and assets['cohort_sha256']==spec['cohort_sha256']
    @dataclass
    class Config:
        mode:str='DIAGNOSTIC_CPU';persistent:bool=True;two_gpu:bool=False;vae_fp16:bool=False;amp:bool=False
        skip_redundant:bool=True;steps:int=0;solver:str='none';guidance:float=1.;seed:int=20261115
        vae_mode:str='mode';prompt_mode:str='given';input_gain:str='none';clamp:bool=False;stitch:str='official'
    records=[];cross=[];baselines=[];controls=[]
    def write(name,row):
        with (out/name).open('a') as f:f.write(json.dumps(row,allow_nan=False)+'\n')
    def score(code,x,c):
        n=min(len(x),len(c));x,c=x[:n],c[:n]
        if code in ['E2','E3','E4','E5','E6','E7','E8']:return basic_compare(x,c,44100,[code])[code]
        if code=='E9':
            r=comb_features(x,c);return dict(available=bool(r['valid_windows']),score=r['summary']['target_excess'],details=r['summary'],valid_windows=r['valid_windows'])
        if code=='E10':
            r=drift_features(x,c)['summary']['xcorr'];return dict(available=r['available'],score=r.get('absolute_slope_ms_per_s'),details=r)
        raise ValueError(code)
    for item in sorted(assets['rows'],key=lambda r:r['source_id']):
        sid=item['source_id'];begin=time.perf_counter()
        audio={};stems={}
        for substrate in ['C','Cv']:
            path=root/item[substrate+'_file'];assert sha(path)==item[substrate+'_sha256']
            wave,sr=sf.read(path,dtype='float64',always_2d=True);assert sr==44100 and wave.shape==(1323000,2)
            audio[substrate]=wave[:1320960]
            path=root/item[substrate+'_stems_file'];assert sha(path)==item[substrate+'_stems_sha256']
            with np.load(path,allow_pickle=False) as data:stems[substrate]={key:data[key].T[:1320960].astype(np.float64) for key in ['vocals','drums']}
        if spec['family']=='pitch':
            clean_profile=pitch_profile(stems['C']['vocals'])
            for substrate in ['C','Cv']:
                raw_profile=pitch_profile(stems[substrate]['vocals']) if substrate=='Cv' else clean_profile
                baseline=dict(source_id=sid,substrate=substrate,code='E1',features=pitch_compare(raw_profile,clean_profile));baselines.append(baseline);write('baseline.jsonl',baseline)
                sham,variants,world=world_variants(stems[substrate]['vocals'])
                sham_profile=pitch_profile(sham);negative=pitch_compare(sham_profile,clean_profile)
                for level in range(3):
                    positive=pitch_compare(pitch_profile(variants[level]),clean_profile) if len(variants)==3 else dict(available=False,score=None,reason='WORLD_voicing_coverage')
                    row=dict(source_id=sid,substrate=substrate,code='E1',level=level,strength=STRENGTHS['E1'][level],negative=negative,positive=positive,world=world,
                        negative_control='original_F0_WORLD_sham',reference='C_vocals',clean_sha256=item['C_sha256'])
                    records.append(row);write('per_injection.jsonl',row)
                    # Injection definition explicitly remixes the known altered vocal into the mixture.
                    if len(variants)==3:
                        remixed=audio[substrate]+variants[level]-stems[substrate]['vocals']
                        write('remix_checks.jsonl',dict(source_id=sid,substrate=substrate,level=level,frames=len(remixed),finite=bool(np.isfinite(remixed).all()),
                            peak=float(np.max(np.abs(remixed))),float_wave_sha256=hashlib.sha256(remixed.astype('<f4').tobytes()).hexdigest()))
        else:
            for substrate in ['C','Cv']:
                base=audio[substrate];reference=audio['C']
                for code in spec['codes']:
                    original=stems[substrate]['drums'] if code=='E2' else base
                    ref=stems['C']['drums'] if code=='E2' else reference
                    baseline=dict(source_id=sid,substrate=substrate,code=code,features=score(code,original,ref));baselines.append(baseline);write('baseline.jsonl',baseline)
                    negative_wave=np.round(np.clip(original*10**(-.1/20),-1,1)*32767)/32767
                    negative=score(code,negative_wave,ref)
                    control=dict(source_id=sid,substrate=substrate,code=code,control='gain_minus3dB',features=score(code,original*10**(-3/20),ref));controls.append(control);write('controls.jsonl',control)
                    for level in range(3):
                        injected=inject(original,code,level,seed=20261115+int(sid)%100000)
                        positive=score(code,injected,ref)
                        row=dict(source_id=sid,substrate=substrate,code=code,level=level,strength=STRENGTHS[code][level],negative=negative,positive=positive,
                                 negative_control='minus0.1dB_PCM16_roundtrip',reference='C_drums' if code=='E2' else 'C_mixture',clean_sha256=item['C_sha256'])
                        records.append(row);write('per_injection.jsonl',row)
                        if level==1:
                            remixed=base+injected-original if code=='E2' else injected
                            for detector in ['E3','E4','E5','E6','E7','E8','E9','E10']:
                                diagnostic=positive if detector==code else score(detector,remixed,reference)
                                cr=dict(source_id=sid,substrate=substrate,injection=code,detector=detector,features=diagnostic)
                                cross.append(cr);write('cross_artifacts.jsonl',cr)
        elapsed=time.perf_counter()-begin
        append_run(out/'RUN_REGISTRY.csv',spec,Config(),dict(id=sid,source_id=sid,official_split='train'),elapsed,
            dict(operation='synthetic_detector_validation',family=spec['family'],references='C',scoring_gpu_h=0,cohort_sha256=spec['cohort_sha256']))
        print('T5_VALIDATED_SOURCE',spec['family'],sid,len({r['source_id'] for r in records}),flush=True)
    def finite(row,key):
        r=row[key];return r.get('available',False) and r.get('score') is not None and np.isfinite(r['score'])
    table=[];thresholds={}
    for code in spec['codes']:
        for substrate in ['C','Cv']:
            for level in range(3):
                group=[r for r in records if r['code']==code and r['substrate']==substrate and r['level']==level]
                valid=[r for r in group if finite(r,'negative') and finite(r,'positive')]
                values=dict(code=code,substrate=substrate,level=level,n_expected=40,n_pairs=len(valid),n_missing=40-len(valid),auc=None,ci95=None,pass_medium=False)
                if len(valid)>1:
                    pos=np.array([r['positive']['score'] for r in valid]);neg=np.array([r['negative']['score'] for r in valid])
                    matrix=(pos[:,None]>neg[None,:]).astype(float)+.5*(pos[:,None]==neg[None,:])
                    rng=np.random.default_rng(20261115);indices=rng.integers(0,len(pos),size=(2000,len(pos)))
                    samples=matrix[indices[:,:,None],indices[:,None,:]].mean(axis=(1,2))
                    values.update(auc=float(matrix.mean()),ci95=np.quantile(samples,[.025,.975]).tolist(),
                                  pass_medium=bool(level==1 and len(valid)==40 and matrix.mean()>=.85),
                                  coverage_gate='40/40 paired valid sources required; no replacements')
                    if level==1:thresholds[code+':'+substrate]=dict(threshold=float(np.quantile(neg,.95)),n=len(neg),fit_split='train_synthetic_negative',generalization='unverified')
                table.append(values)
    with (out/'auc.csv').open('w',newline='') as f:
        fields=sorted(set().union(*(r.keys() for r in table)));w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(table)
    result=dict(status='COMPLETE_T5_SYNTHETIC_VALIDATION',family=spec['family'],n_sources=40,rows=table,thresholds=thresholds,
        accepted_detectors=[code for code in spec['codes'] if all(next(r for r in table if r['code']==code and r['substrate']==s and r['level']==1)['pass_medium'] for s in ['C','Cv'])],
        bootstrap=dict(unit='source',paired=True,n=2000,seed=20261115),wall_s=time.perf_counter()-started,gpu_h=0,
        cohort_sha256=spec['cohort_sha256'],assets_sha256=spec['assets_sha256'],limitations=['vocal sources only','synthetic sensitivity is not human validity','E5 clicks only','E8 level only','E1/E2 use known perturbed stems'],training_steps=0)
    # CPU scoring consumes no GPU hours; fix the generic inherited inference field.
    with (out/'RUN_REGISTRY.csv').open() as f:registry=list(csv.DictReader(f))
    for row in registry:row['gpu_h']='0';row['metrics_ref']=spec['kernel_ref']+'/t5-validation/auc.csv'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(registry)
    result['registry_sha256']=sha(out/'RUN_REGISTRY.csv')
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:result[k] for k in ['status','family','accepted_detectors','wall_s']}),flush=True)
