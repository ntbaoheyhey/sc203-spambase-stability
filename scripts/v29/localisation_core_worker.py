"""All primary and reference metrics, unchanged evaluator, no test selection."""
import json
from pathlib import Path
import time
from localisation_metric_helpers import N,SR,VERSIONS,CONTRASTS,REGIONS
from localisation_metric_helpers import sha,mounted,read,distance,aligned_versions,crop_versions,sisdr,write_json


def main(spec):
    assert Path('/kaggle/input').exists()
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(spec['offline_bootstrap'])
    import numpy as np
    import torch
    from metric_runtime import Metrics
    from ablation_metrics import Extras
    from segments import WindowVisqol
    torch.set_num_threads(2)
    start=time.perf_counter()
    for name,digest in spec['source_hashes'].items():assert sha(name)==digest
    Path('/kaggle/temp').mkdir(parents=True,exist_ok=True)
    engine=Metrics(spec,learned=False);extra=Extras(engine,spec);vis=WindowVisqol(extra.binary,extra.model)
    out=Path('v29-localisation-core');out.mkdir(exist_ok=False)
    roots={};records={}
    for model,pin in spec['separations'].items():
        p=mounted('v29-test-separation/result.json',pin['sha256']);r=json.loads(p.read_text())
        assert r['separator']==model and r['residual_mode']
        assert r['cohort_sha256']==spec['cohort_sha256'] and r['selection_sha256']==spec['selection_sha256']
        roots[model]=p.parent;records[model]={x['source_id']:x for x in r['rows']}
    stage_path=mounted('v29-test-stage/result.json',spec['stage_sha256'])
    stage=json.loads(stage_path.read_text());stage_rows={r['source_id']:r for r in stage['rows']}
    all_rows=[];missing=[];leakage=[]
    def quality(a,b,ma,mb,region):
        values=dict(mel_ssim=float(engine.ns['compute_ssim'](ma,mb)),
            kl=float(engine.ns['compute_kl'](ma,mb)),visqol=None)
        if len(a)<3*SR:values['visqol_status']='NA_BELOW_3_SECONDS'
        else:
            try:
                if region=='whole':
                    crops=[vis(x,y,SR) for x,y in zip(np.array_split(a,3),np.array_split(b,3))]
                    values['visqol']=float(np.mean(crops));values['visqol_crops']=crops
                else:values['visqol']=vis(a,b,SR)
                values['visqol_status']='FINITE'
            except Exception as error:
                values['visqol_status']='NA_'+type(error).__name__
        for k,v in list(values.items()):
            if isinstance(v,float) and not np.isfinite(v):values[k]=None;values[k+'_status']='NA_NONFINITE'
        return values
    for sid in spec['source_ids']:
        item=stage_rows[sid];source_rows=[]
        mixture={v:read(stage_path.parent,item['arms'][v],'file') for v in VERSIONS}
        clean={stem:{m:read(roots[m],records[m][sid]['outputs']['C'][stem]) for m in roots}
            for stem in ['vocal','accompaniment']}
        floors={};cross={}
        for stem,models in clean.items():
            cross[stem]={m:{r:distance(w,other) for r,other in models.items() if r!=m} for m,w in models.items()}
            floors[stem]={m:max([spec['calibration'][m],*values.values()])
                if all(v is not None for v in values.values()) else None for m,values in cross[stem].items()}
        tasks=[(m,stem) for m in roots for stem in ['vocal','accompaniment']]+[('mixture','mixture')]
        for model,stem in tasks:
            if model=='mixture':waves=mixture
            else:waves={v:read(roots[model],records[model][sid]['outputs'][v][stem]) for v in VERSIONS}
            if stem=='vocal':
                for version in VERSIONS:
                    energy=float(np.mean(waves[version]**2));mix_energy=float(np.mean(mixture[version]**2))
                    leakage.append(dict(source_id=sid,separator=model,version=version,
                        group=item['group'],vocal_class=item['vocal_class'],frames=N,
                        vocal_energy=energy,mixture_energy=mix_energy,
                        leakage_db=float(10*np.log10((energy+1e-12)/(mix_energy+1e-12))),
                        support='raw_whole_fixed_prefix'))
            lags,limits=aligned_versions(waves)
            for aligned in [False,True]:
                for region in REGIONS:
                    cropped,support=crop_versions(waves,lags if aligned else {v:0 for v in VERSIONS},
                        limits if aligned else (0,N),region)
                    if cropped is None:
                        missing.append(dict(source_id=sid,separator=model,stem=stem,aligned=aligned,region=region,**support))
                        continue
                    mels={v:engine.ns['logmel'](w) for v,w in cropped.items()}
                    self_quality={v:quality(cropped[v],cropped[v],mels[v],mels[v],region) for v in ['C','Cv','X']}
                    for contrast,(candidate,reference) in CONTRASTS.items():
                        a,b=cropped[candidate],cropped[reference]
                        q=quality(a,b,mels[candidate],mels[reference],region);selfq=self_quality[reference]
                        row=dict(source_id=sid,item_id=item['item_id'],group=item['group'],vocal_class=item['vocal_class'],
                            separator=model,stem=stem,aligned=aligned,region=region,contrast=contrast,
                            candidate=candidate,reference=reference,support=support,distance=distance(a,b),
                            floor=floors[stem][model] if model!='mixture' else None,
                            cross_separator_c=cross[stem][model] if model!='mixture' else None,
                            calibration_f_s=spec['calibration'][model] if model!='mixture' else None,
                            quality=q,self_quality=selfq,
                            loss={k:selfq[k]-q[k] if selfq.get(k) is not None and q.get(k) is not None else None
                                for k in ['mel_ssim','visqol']},
                            si_sdr=sisdr(a,b),candidate_rms=float(np.sqrt(np.mean(a*a))),reference_rms=float(np.sqrt(np.mean(b*b))))
                        source_rows.append(row)
            print('V29_CORE_SOURCE_MODEL_STEM',sid,model,stem,len(source_rows),flush=True)
        write_json(out/(sid+'.json'),dict(source_id=sid,rows=source_rows))
        all_rows.extend(source_rows)
    result=dict(status='COMPLETE_V29_LOCALISATION_CORE',source_ids=spec['source_ids'],n_sources=len(spec['source_ids']),
        rows=all_rows,missing=missing,leakage=leakage,cohort_sha256=spec['cohort_sha256'],
        selection_sha256=spec['selection_sha256'],prereg_sha256=spec['prereg_sha256'],
        source_hashes=spec['source_hashes'],evaluator_binding=engine.binding,calibration=spec['calibration'],
        residual_mode=True,test_outside_subset_accessed=False,model_calls=0,wall_s=time.perf_counter()-start)
    write_json(out/'result.json',result)


if __name__=='__main__':raise RuntimeError('Use committed package')
