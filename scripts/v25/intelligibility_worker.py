"""Locked TRAIN pilot/full ASR and quality-family validation on Kaggle."""
import csv
import hashlib
import json
from pathlib import Path
import time
from types import SimpleNamespace


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists()
    import numpy as np
    from intelligibility import WhisperEar, transcript_scores, mask_vocal
    from injections import inject
    from ear_transport import HeadroomVisqol, pcm16_control, transport_fixtures
    from ear_validation import validate_ear
    from runlog import append_run,FIELDS
    from asr_resume import key as measurement_key,reference_key,load_resume
    began=time.perf_counter();out=Path('intelligibility');out.mkdir()
    assets=[p for p in Path('/kaggle/input').rglob('t5-assets/result.json') if sha(p)==spec['assets_sha256']]
    models=[p for p in Path('/kaggle/input').rglob('machine-assets/result.json') if sha(p)==spec['models_sha256']]
    assert len(assets)==len(models)==1
    source=json.loads(assets[0].read_text());model_source=json.loads(models[0].read_text())
    assert source['cohort_sha256']==spec['cohort_sha256'] and source['n_sources']==40
    for name,digest in spec['source_hashes'].items():assert sha(name)==digest
    for pin in model_source['files']:
        if pin['role']=='whisper':assert sha(models[0].parent/pin['path'])==pin['sha256']
    ear=WhisperEar(models[0].parent/'models/whisper',spec['device'])
    quality=HeadroomVisqol(spec['visqol'],out)
    (out/'transport-fixtures.json').write_text(json.dumps(transport_fixtures(),indent=2)+'\n')
    cfg=SimpleNamespace(mode='ASR_FP32_'+spec['device'],persistent=True,two_gpu=False,
        vae_fp16=False,amp=False,skip_redundant=True,steps=0,solver='none',guidance=1.,seed=20261115,
        vae_mode='none',prompt_mode='transcribe_no_prompt',input_gain='none',clamp=False,stitch='none')
    records,reused,timings,saved_references,languages=load_resume(spec,out)
    references={};language=None;new_pairs=0
    def save(name,row):
        with (out/name).open('a') as f:f.write(json.dumps(row,allow_nan=False)+'\n')
    def pair(sid,substrate,case,candidate,reference,injection_code=None,level=None,construction=None):
        nonlocal new_pairs
        key=f'{sid}:{substrate}:{case}:{injection_code}:{level}'
        order=['A','B']
        if int(hashlib.sha256(('20261115:ASR:'+key).encode()).hexdigest(),16)%2:order.reverse()
        for swapped,slot in enumerate(order):
            start=time.perf_counter();n=min(len(candidate),len(reference))
            identity=dict(source_id=sid,substrate=substrate,case=case,injection_code=injection_code,
                level=level,view='whole',swapped=bool(swapped),common_frames=n)
            old=reused.get(measurement_key(identity))
            if old is not None:
                assert old['candidate_slot']==slot and old['common_frames']==n and old['construction']==construction
                continue
            a,b=candidate[:n],reference[:n]
            refkey=(swapped,hashlib.sha256(np.ascontiguousarray(b).tobytes()).hexdigest())
            if refkey not in references:
                previous=saved_references.get(reference_key(identity))
                references[refkey]=previous if previous is not None else ear.transcribe(b,language)
            ref=references[refkey];hyp=ear.transcribe(a,language)
            scores=transcript_scores(ref['text'],hyp['text'])
            if ref['truncated'] or hyp['truncated']:
                scores.update(cer=None,wer=None,reason='generation_token_cap')
            q=quality.compare(a,b)
            row=dict(source_id=sid,substrate=substrate,case=case,injection_code=injection_code,level=level,
                view='whole',swapped=bool(swapped),candidate_slot=slot,
                scores=dict(cer=scores['cer'],quality=q['score']),asr=scores,
                reference=ref,candidate=hyp,quality=q,construction=construction,common_frames=n,
                wall_s=time.perf_counter()-start)
            records.append(row);save('records.jsonl',row);new_pairs+=1
            append_run(out/'RUN_REGISTRY.csv',spec,cfg,dict(id=key+':'+str(swapped),source_id=sid,official_split='train'),
                row['wall_s'],dict(operation='ASR_quality_validation',substrate=substrate,case=case,
                    injection=injection_code,level=level,swapped=bool(swapped),language=language,
                    model_revision=spec['model_revision'],protocol_sha256=spec['protocol_sha256']))
    items=[r for r in source['rows'] if r['source_id'] in spec['source_ids']]
    assert len(items)==len(spec['source_ids'])
    completed={row['source_id'] for row in timings}
    for item in items:
        if item['source_id'] in completed:continue
        references.clear();start=time.perf_counter();sid=item['source_id'];waves={}
        for substrate in ['C','Cv']:
            path=assets[0].parent/item[substrate+'_stems_file'];assert sha(path)==item[substrate+'_stems_sha256']
            with np.load(path,allow_pickle=False) as data:waves[substrate]=data['vocals'].T[:1320960].astype(np.float64)
            assert waves[substrate].shape==(1320960,2) and np.isfinite(waves[substrate]).all()
        language=languages.get(sid)
        if language is None:language=ear.language(waves['C'])
        for substrate,base in waves.items():
            clean=waves['C'];pair(sid,substrate,'identical',base,base)
            if substrate=='Cv':pair(sid,substrate,'baseline',base,clean)
            pcm,detail=pcm16_control(base)
            controls=[('gain_plus0.5',base*10**(.5/20)),('gain_minus0.5',base*10**(-.5/20)),
                ('shift_plus1',np.pad(base,((1,0),(0,0)))[:-1]),('shift_minus1',base[1:]),('PCM16',pcm)]
            for case,wave in controls:pair(sid,substrate,case,wave,base,construction=detail if case=='PCM16' else None)
            for level in range(3):
                wave,construction=mask_vocal(base,level,20261115+int(sid)%100000)
                pair(sid,substrate,'injected',wave,clean,'EINT',level,construction)
            for code in ['E2','E4','E5']:
                pair(sid,substrate,'cross_artifact',inject(base,code,1,seed=20261115+int(sid)%100000),clean,code,1)
        timings.append(dict(source_id=sid,wall_s=time.perf_counter()-start,language=language))
        (out/'checkpoint.json').write_text(json.dumps(dict(n_sources=len(timings),n_records=len(records),
            source_timing=timings,wall_s=time.perf_counter()-began),indent=2)+'\n')
        print('ASR_SOURCE',sid,len(timings),len(items),flush=True)
    assert len(records)==len(items)*50 and len({measurement_key(r) for r in records})==len(records)
    validation={}
    for name,key in [('Whisper_CER','cer'),('ViSQOL_shared_headroom','quality')]:
        v=validate_ear(records,{'EINT':key},name,expected_sources=40,phase=spec['phase'])
        threshold=v['calibration']['EINT']['threshold']
        v['cross_artifact_confusion']=[]
        for substrate in ['C','Cv']:
            for code in ['E2','E4','E5']:
                values=[r['scores'][key] for r in records if r['substrate']==substrate and not r['swapped']
                    and r['case']=='cross_artifact' and r['injection_code']==code and r['scores'][key] is not None]
                v['cross_artifact_confusion'].append(dict(substrate=substrate,code=code,n_valid=len(values),
                    firing_rate=float(np.mean(np.array(values)>threshold)) if values and threshold is not None else None))
        validation[name]=v
    (out/'validation.json').write_text(json.dumps(validation,indent=2,allow_nan=False)+'\n')
    registry=out/'RUN_REGISTRY.csv'
    with registry.open() as f:rows=list(csv.DictReader(f))
    for row in rows:
        row['metrics_ref']=spec['kernel_ref']+'/intelligibility/validation.json'
        row['gpu_h']='0' if spec['device']=='cpu' else str(2*float(row['wall_s'])/3600)
    with registry.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=FIELDS);writer.writeheader();writer.writerows(rows)
    wall=time.perf_counter()-began
    result=dict(status='COMPLETE_INTELLIGIBILITY_'+spec['phase'].upper(),n_sources=len(items),n_pairs=len(records),
        wall_s=wall,gpu_h=wall*2/3600 if spec['device']!='cpu' else 0,device=spec['device'],
        source_timing=timings,cohort_sha256=spec['cohort_sha256'],model_revision=spec['model_revision'],
        protocol_sha256=spec['protocol_sha256'],records_sha256=sha(out/'records.jsonl'),
        validation_sha256=sha(out/'validation.json'),adopted_ears=[],fresh_test_accessed=False,
        retained_pairs=len(reused),new_pairs=new_pairs,
        resume_origin=spec.get('resume',{}).get('origin_job'),
        limitations=['ASR transcript instability is not human intelligibility','C pseudo-reference can hallucinate',
            'short C transcript and generation cap are NA','known vocal stems; generated-stem coverage unvalidated'])
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps(result),flush=True)
