"""TRAIN-only blinded Qwen pilot/validation using the existing T5 injections."""
import csv
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import time


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists()
    import numpy as np
    import soundfile as sf
    from injections import inject,world_variants,STRENGTHS
    from machine_ears import QwenEar,KEYS,CODE_KEY,canonical_scores
    from ear_validation import validate_ear
    from runlog import append_run
    start=time.perf_counter();out=Path('machine-listener');out.mkdir()
    assets=[p for p in Path('/kaggle/input').rglob('t5-assets/result.json') if sha(p)==spec['assets_sha256']]
    models=[p for p in Path('/kaggle/input').rglob('machine-assets/result.json') if sha(p)==spec['models_sha256']]
    assert len(assets)==len(models)==1
    source=json.loads(assets[0].read_text());model_source=json.loads(models[0].read_text())
    assert source['n_sources']==40 and source['cohort_sha256']==spec['cohort_sha256']
    assert model_source['status']=='COMPLETE_MACHINE_EAR_ASSETS'
    for pin in model_source['files']:
        if pin['role']=='qwen':assert sha(models[0].parent/pin['path'])==pin['sha256']
    ear=QwenEar(models[0].parent/'models/qwen',spec['prompt'])
    assert ear.prompt_sha256==spec['prompt_sha256']
    @dataclass
    class Config:
        mode:str='MACHINE_QWEN_FP16';persistent:bool=True;two_gpu:bool=True;vae_fp16:bool=False;amp:bool=True
        skip_redundant:bool=True;steps:int=0;solver:str='none';guidance:float=1.;seed:int=20261115
        vae_mode:str='none';prompt_mode:str='blinded_pair_v1';input_gain:str='none';clamp:bool=False;stitch:str='none'
    records=[]
    def run_pair(sid,substrate,case,reference,candidate,code=None,level=None,view='whole'):
        n=min(len(reference),len(candidate));reference,candidate=reference[:n],candidate[:n]
        if view=='first_5s':reference,candidate=reference[:5*44100],candidate[:5*44100]
        identity=f'{sid}:{substrate}:{case}:{code}:{level}:{view}'
        candidate_first=int(hashlib.sha256(('20261115:'+identity).encode()).hexdigest(),16)%2==0
        ordered=[(candidate,reference,'A'),(reference,candidate,'B')] if candidate_first else [(reference,candidate,'B'),(candidate,reference,'A')]
        for swap,(a,b,slot) in enumerate(ordered):
            began=time.perf_counter();result=ear.compare(a,b)
            row=dict(source_id=sid,substrate=substrate,case=case,injection_code=code,level=level,view=view,
                swapped=bool(swap),candidate_slot=slot,scores=canonical_scores(result['verdict'],slot),
                candidate_pcm_sha256=hashlib.sha256(candidate.astype('<f4').tobytes()).hexdigest(),
                reference_pcm_sha256=hashlib.sha256(reference.astype('<f4').tobytes()).hexdigest(),
                common_frames=len(candidate),**result)
            records.append(row)
            with (out/'verdicts.jsonl').open('a') as f:f.write(json.dumps(row,allow_nan=False)+'\n')
            append_run(out/'RUN_REGISTRY.csv',spec,Config(),dict(id=identity+':'+str(swap),source_id=sid,official_split='train'),time.perf_counter()-began,
                dict(operation='blinded_machine_listening',ear='Qwen2-Audio-7B-Instruct',model_dtype='float16',view=view,
                    prompt_sha256=spec['prompt_sha256'],swapped=bool(swap),injection=code,level=level,case=case))
            print('ML_PAIR',sid,substrate,case,code,level,view,swap,result['schema_valid'],round(result['wall_s'],3),flush=True)
    items=[r for r in source['rows'] if r['source_id'] in spec['source_ids']]
    assert len(items)==len(spec['source_ids'])
    for item in items:
        sid=item['source_id'];waves={};stems={}
        for substrate in ['C','Cv']:
            path=assets[0].parent/item[substrate+'_file'];assert sha(path)==item[substrate+'_sha256']
            wave,sr=sf.read(path,dtype='float64',always_2d=True)
            assert sr==44100 and wave.shape==(1323000,2) and np.isfinite(wave).all()
            waves[substrate]=wave[:1320960]
            path=assets[0].parent/item[substrate+'_stems_file'];assert sha(path)==item[substrate+'_stems_sha256']
            with np.load(path,allow_pickle=False) as data:stems[substrate]={key:data[key].T[:1320960].astype(np.float64) for key in ['vocals','drums']}
        for substrate in (['C'] if spec['phase']=='pilot' else ['C','Cv']):
            base=waves[substrate];reference=waves['C']
            run_pair(sid,substrate,'identical',base,base)
            if substrate=='Cv':run_pair(sid,substrate,'baseline',reference,base)
            controls=[('gain_plus0.5',base*10**(.5/20))]
            if spec['phase']!='pilot':
                controls.extend([('gain_minus0.5',base*10**(-.5/20)),
                    ('shift_plus1',base[1:]),('shift_minus1',np.pad(base,((1,0),(0,0)))[:-1])])
                if np.max(np.abs(base))<=1:
                    pcm=np.clip(np.floor(base*32768),-32768,32767)/32768
                    controls.append(('PCM16',pcm))
                else:
                    with (out/'missing.jsonl').open('a') as f:f.write(json.dumps(dict(source_id=sid,substrate=substrate,case='PCM16',reason='overload_not_harmless'))+'\n')
            for name,candidate in controls:run_pair(sid,substrate,name,base,candidate)
            for code in (['E1','E9'] if spec['phase']=='pilot' else list(CODE_KEY)):
                if code=='E1':
                    vocal=stems[substrate]['vocals'];sham,variants,world=world_variants(vocal)
                    run_pair(sid,substrate,'sham',reference,base+sham-vocal,code=code)
                    if not variants:
                        with (out/'missing.jsonl').open('a') as f:f.write(json.dumps(dict(source_id=sid,substrate=substrate,code=code,reason='WORLD_voicing_coverage',world=world))+'\n')
                        continue
                    candidates=[base+v-vocal for v in variants]
                elif code=='E2':
                    drums=stems[substrate]['drums'];candidates=[base+inject(drums,code,level,seed=20261115+int(sid)%100000)-drums for level in range(3)]
                else:candidates=[inject(base,code,level,seed=20261115+int(sid)%100000) for level in range(3)]
                for level,candidate in enumerate(candidates):
                    run_pair(sid,substrate,'injected',reference,candidate,code=code,level=level)
                if code=='E9':run_pair(sid,substrate,'injected',reference,candidates[1],code=code,level=1,view='first_5s')
    validation=validate_ear(records,CODE_KEY,'Qwen2-Audio-7B-Instruct',expected_sources=40,
        phase='pilot' if spec['phase']=='pilot' else 'part',categorical=True)
    (out/'validation.json').write_text(json.dumps(validation,indent=2,allow_nan=False)+'\n')
    # Pilot/part cannot adopt. Full forty-source aggregation is a separate job.
    result=dict(status='COMPLETE_MACHINE_LISTENER_PILOT' if spec['phase']=='pilot' else 'COMPLETE_MACHINE_LISTENER_PART',
        phase=spec['phase'],source_ids=spec['source_ids'],n_sources=len(items),calls=len(records),
        valid_json=sum(r['schema_valid'] for r in records),wall_s=time.perf_counter()-start,
        gpu_h=2*(time.perf_counter()-start)/3600,model_asset_sha256=spec['models_sha256'],
        t5_asset_sha256=spec['assets_sha256'],prompt_sha256=spec['prompt_sha256'],protocol_sha256=spec['protocol_sha256'],
        call_time_s=dict(median=float(np.median([r['wall_s'] for r in records])),p95=float(np.quantile([r['wall_s'] for r in records],.95))),
        peak_vram_bytes=[max(r['peak_vram_bytes'][i] for r in records) for i in range(2)],
        verdicts_sha256=sha(out/'verdicts.jsonl'),adopted_ears=[],training_steps=0,
        limitations=['pilot/part is not full forty-source validation','no human listening','Qwen audio preprocessing is mono'])
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps(result),flush=True)
