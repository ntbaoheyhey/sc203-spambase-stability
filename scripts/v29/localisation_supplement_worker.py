"""PQ and fixed vocal features; source/region/support match the core scorer."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import urllib.request
from localisation_metric_helpers import N,SR,VERSIONS,CONTRASTS,REGIONS
from localisation_metric_helpers import sha,mounted,read,aligned_versions,crop_versions,write_json


def main(spec):
    assert Path('/kaggle/input').exists()
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(spec['offline_bootstrap'])
    from stage_metric_cache import main as stage_metrics
    stage_metrics(spec)
    import soundfile as sf
    import torch
    from metric_runtime import Metrics,load_pq,checkpoint
    start=time.perf_counter();torch.set_num_threads(2)
    for name,digest in spec['source_hashes'].items():assert sha(name)==digest
    engine=Metrics(spec,learned=False)
    engine.pq=load_pq(checkpoint(next(p for p in spec['metric_pins'] if 'audiobox' in p['repo'])))
    feature_root=Path('/kaggle/temp/v29-librosa0102');feature_root.mkdir(exist_ok=False)
    pin=spec['feature_wheel'];wheel=feature_root/pin['filename']
    with urllib.request.urlopen(pin['url'],timeout=60) as response,wheel.open('wb') as f:
        import shutil
        shutil.copyfileobj(response,f)
    assert wheel.stat().st_size==pin['bytes'] and sha(wheel)==pin['sha256']
    subprocess.run([sys.executable,'-m','pip','install','--no-deps','--no-index','--target',str(feature_root),str(wheel)],check=True)
    env=dict(os.environ,PYTHONPATH=str(feature_root),NUMBA_NUM_THREADS='2')
    out=Path('v29-localisation-supplement');out.mkdir(exist_ok=False)
    roots={};records={}
    for model,pin in spec['separations'].items():
        p=mounted('v29-test-separation/result.json',pin['sha256']);r=json.loads(p.read_text())
        assert r['cohort_sha256']==spec['cohort_sha256'] and r['selection_sha256']==spec['selection_sha256']
        roots[model]=p.parent;records[model]={x['source_id']:x for x in r['rows']}
    stage_path=mounted('v29-test-stage/result.json',spec['stage_sha256'])
    stage=json.loads(stage_path.read_text());items={r['source_id']:r for r in stage['rows']}
    rows=[];missing=[]
    for sid in spec['source_ids']:
        item=items[sid];source_rows=[];pq_cache={};feature_cache={}
        for model,stem in [(m,t) for m in roots for t in ['vocal','accompaniment']]+[('mixture','mixture')]:
            waves={v:read(stage_path.parent,item['arms'][v],'file') for v in VERSIONS} if model=='mixture' else {
                v:read(roots[model],records[model][sid]['outputs'][v][stem]) for v in VERSIONS}
            lags,limits=aligned_versions(waves)
            for aligned in [False,True]:
                for region in REGIONS:
                    cropped,support=crop_versions(waves,lags if aligned else {v:0 for v in VERSIONS},
                        limits if aligned else (0,N),region)
                    if cropped is None:
                        missing.append(dict(source_id=sid,separator=model,stem=stem,aligned=aligned,region=region,**support))
                        continue
                    with tempfile.TemporaryDirectory(prefix='v29-supp-') as td:
                        td=Path(td);pins={};pq={}
                        for v,w in cropped.items():
                            path=td/(v+'.wav');sf.write(path,w,SR,subtype='FLOAT');key=sha(path)
                            pins[v]=dict(path=str(path),sha256=key)
                            if key not in pq_cache:pq_cache[key]=float(engine.pq.forward([dict(path=str(path))])[0]['PQ'])
                            pq[v]=pq_cache[key]
                        features={}
                        if stem=='vocal':
                            key=tuple(pins[v]['sha256'] for v in VERSIONS)
                            if key not in feature_cache:
                                write_json(td/'request.json',dict(waves=pins,contrasts=CONTRASTS))
                                command=[sys.executable,'localisation_features.py',str(td/'request.json'),str(td/'features.json')]
                                with (out/'features-subprocess.log').open('a') as log:
                                    subprocess.run(command,env=env,stdout=log,stderr=log,check=True)
                                feature_cache[key]=json.loads((td/'features.json').read_text())
                            features={r['contrast']:r for r in feature_cache[key]['rows']}
                        for contrast,(candidate,reference) in CONTRASTS.items():
                            source_rows.append(dict(source_id=sid,item_id=item['item_id'],group=item['group'],vocal_class=item['vocal_class'],
                                separator=model,stem=stem,aligned=aligned,region=region,contrast=contrast,support=support,
                                pq_candidate=pq[candidate],pq_reference=pq[reference],delta_pq=pq[candidate]-pq[reference],
                                vocal_features=features.get(contrast),feature_librosa='0.10.2' if features else None))
                    print('V29_SUPPLEMENT',sid,model,stem,aligned,region,flush=True)
        rows.extend(source_rows);write_json(out/(sid+'.json'),dict(source_id=sid,rows=source_rows))
    write_json(out/'result.json',dict(status='COMPLETE_V29_LOCALISATION_SUPPLEMENT',source_ids=spec['source_ids'],
        n_sources=len(spec['source_ids']),rows=rows,missing=missing,cohort_sha256=spec['cohort_sha256'],
        selection_sha256=spec['selection_sha256'],prereg_sha256=spec['prereg_sha256'],source_hashes=spec['source_hashes'],
        evaluator_binding=engine.binding,feature_wheel=spec['feature_wheel'],clap_fad='OPTIONAL_NOT_RUN',
        test_outside_subset_accessed=False,model_calls=0,wall_s=time.perf_counter()-start))


if __name__=='__main__':raise RuntimeError('Use committed package')
