"""Kaggle-only staging and locked K0 waveform comparison; no quality selection."""
import csv
import hashlib
import json
import multiprocessing as mp
import os
from pathlib import Path
import shutil
import time


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(8*1024*1024),b''):h.update(block)
    return h.hexdigest()


def save(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')


def fetch(url,path,expected,size):
    import requests
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists() and path.stat().st_size==size and sha(path)==expected:return
    for attempt in range(5):
        try:
            with requests.get(url,stream=True,timeout=(30,120)) as response:
                response.raise_for_status()
                with path.with_suffix('.part').open('wb') as out:
                    for block in response.iter_content(8*1024*1024):out.write(block)
            tmp=path.with_suffix('.part')
            assert tmp.stat().st_size==size and sha(tmp)==expected,'Downloaded asset hash mismatch'
            tmp.replace(path);return
        except requests.RequestException as error:
            status=getattr(getattr(error,'response',None),'status_code',None)
            if status is not None and status not in [408,429,500,502,503,504]:raise
            if attempt==4:raise
            time.sleep(min(160,10*2**attempt))


def stage(spec):
    assert Path('/kaggle/input').exists()
    start=time.perf_counter();out=Path('k0-stage');out.mkdir()
    index={}
    for p in Path('/kaggle/input').rglob('*'):
        if p.is_file():index.setdefault(p.stat().st_size,[]).append(p)
    assets=[]
    for pin in spec['assets']['files']:
        if pin['path'].endswith('.md'):continue
        dest=out/'runtime'/pin['role']/pin['path'];dest.parent.mkdir(parents=True,exist_ok=True)
        matches=[p for p in index.get(pin['bytes'],[]) if sha(p)==pin['sha256']]
        if matches:shutil.copyfile(matches[0],dest)
        else:
            assert pin['role']!='vae','VAE must come from the authorized private mount'
            model=spec['assets']['models'][pin['role']]
            fetch('https://huggingface.co/'+model['repo']+'/resolve/'+model['revision']+'/'+pin['path'],dest,pin['sha256'],pin['bytes'])
        assets.append(dict(path=str(dest.relative_to(out)),sha256=sha(dest),bytes=dest.stat().st_size))
        print('STAGED_MODEL',pin['role'],pin['path'],flush=True)
    for wheel in spec['wheels']['files']:
        dest=out/'wheels'/wheel['filename']
        matches=[p for p in index.get(wheel['size'],[]) if sha(p)==wheel['sha256']]
        if spec.get('offline_wheel_root'):
            matches.extend(p for p in Path(spec['offline_wheel_root']).rglob(wheel['filename']) if p.stat().st_size==wheel['size'] and sha(p)==wheel['sha256'])
        if matches:
            dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(matches[0],dest)
        else:
            assert not spec.get('require_offline_wheels'), 'Owner-local pinned wheel missing; network wheel fallback forbidden'
            fetch(wheel['url'],dest,wheel['sha256'],wheel['size'])
    rows=[]
    for item in spec['items']:
        pin=spec['provenance'][item['kernel_ref']]
        stages=[p for p in Path('/kaggle/input').rglob('stage_manifest.json') if sha(p)==pin['stage_manifest_sha256']]
        assert len(stages)==1
        parent=stages[0].parent;manifest=json.loads(stages[0].read_text())
        assert sha(parent/'cases.json')==pin['cases_sha256']
        assert manifest['dataset_revision']==pin['config']['dataset']['revision']
        case=next(c for c in pin['selected_cases'] if c['id']==item['item_id'])
        asset=next(a for a in pin['selected_assets'] if a['sample_id']==item['item_id'] and a['branch']=='input')
        x=parent/asset['file'];assert sha(x)==asset['sha256'] and x.stat().st_size==asset['bytes']
        matches=[p for p in index.get(int(item['bytes']),[]) if p.name==Path(item['path']).name and sha(p)==item['sha256']]
        assert len(matches)>=1,'Original output is missing'
        row=dict(id=item['item_id'],source_id=item['source_id'],official_split='test',prompt=case['prompt'],alt_prompt=case['alt_prompt'],kernel_ref=item['kernel_ref'])
        for role,src in [('X',x),('original',matches[0])]:
            dest=out/'audio'/item['item_id']/(role+'.wav');dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dest)
            row[role+'_file']=str(dest.relative_to(out));row[role+'_sha256']=sha(dest)
        rows.append(row)
    result=dict(status='COMPLETE_K0_STAGING',items=rows,assets=assets,n_items=len(rows),
        cohort_sha256=spec['cohort_sha256'],wall_s=time.perf_counter()-start,gpu_h=0)
    save(out/'result.json',result)
    print(json.dumps({k:v for k,v in result.items() if k not in ['items','assets']}),flush=True)


def worker(rank,spec,stage_root,rows):
    os.environ['CUDA_VISIBLE_DEVICES']=str(rank)
    import numpy as np
    import soundfile as sf
    import torch
    from core import Engine,Config
    torch.set_num_threads(2)
    out=Path('k0-regeneration')
    engine=Engine(Path(stage_root)/'runtime','configs/tangoflux_config.yaml',str(out/'RUN_REGISTRY.csv'),
        {k:spec[k] for k in ['job','account','code_commit']})
    engine.load();records=[]
    for item in rows[rank::2]:
        x,sr=sf.read(Path(stage_root)/item['X_file'],always_2d=True,dtype='float32')
        original,osr=sf.read(Path(stage_root)/item['original_file'],always_2d=True,dtype='float32')
        assert sr==osr==44100 and x.shape==(1323000,2) and original.shape==(1320960,2)
        for mode in ['EXACT','OFFICIAL']:
            y,record=engine.infer(torch.from_numpy(x.T.copy()),item,Config.preset(mode))
            a=y[0].T.numpy();common=min(len(original),len(a),record['common_frames'])
            for name,begin,end in [('0-20',0,882000),('20-30',882000,1323000)]:
                end=min(end,common);u=a[begin:end].astype('float64').ravel();v=original[begin:end].astype('float64').ravel()
                correlation=float(np.corrcoef(u,v)[0,1])
                assert np.isfinite(correlation)
                records.append(dict(item_id=item['id'],source_id=item['source_id'],engine_mode=mode,region=name,
                    correlation=correlation,max_abs=float(np.max(np.abs(u-v))),frames=end-begin,
                    common_frames=common,trim_frames=1323000-common,original_sha256=item['original_sha256'],
                    input_sha256=item['X_sha256'],match=correlation>.999))
            save(out/'records'/f'{item["id"]}-{mode}.json',record)
            print('K0_DONE',item['id'],mode,records[-1]['correlation'],flush=True)
    save(out/f'worker{rank}.json',dict(status='COMPLETE',rows=records))


def regenerate(spec):
    assert Path('/kaggle/input').exists()
    start=time.perf_counter();out=Path('k0-regeneration');out.mkdir()
    candidates=[p for p in Path('/kaggle/input').rglob('k0-stage/result.json') if sha(p)==spec['stage_sha256']]
    assert len(candidates)==1
    result=json.loads(candidates[0].read_text());root=candidates[0].parent
    assert result['status']=='COMPLETE_K0_STAGING' and result['cohort_sha256']==spec['cohort_sha256']
    for pin in result['assets']:
        assert (root/pin['path']).stat().st_size==pin['bytes'] and sha(root/pin['path'])==pin['sha256']
    for row in result['items']:
        for role in ['X','original']:assert sha(root/row[role+'_file'])==row[role+'_sha256']
    ctx=mp.get_context('spawn');ps=[ctx.Process(target=worker,args=(r,spec,str(root),result['items'])) for r in range(2)]
    for p in ps:p.start()
    for p in ps:p.join()
    assert all(p.exitcode==0 for p in ps),'K0 worker failed; inspect kernel log'
    rows=[r for rank in range(2) for r in json.loads((out/f'worker{rank}.json').read_text())['rows']]
    with (out/'correlations.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    summary={m:dict(n_regions=sum(r['engine_mode']==m for r in rows),
        min_correlation=min(r['correlation'] for r in rows if r['engine_mode']==m),
        matching_regions=sum(r['match'] for r in rows if r['engine_mode']==m)) for m in ['EXACT','OFFICIAL']}
    save(out/'result.json',dict(status='COMPLETE_K0_REGENERATION',n_items=len(result['items']),summary=summary,
        wall_s=time.perf_counter()-start,gpu_h=2*(time.perf_counter()-start)/3600,
        correlations_sha256=sha(out/'correlations.csv'),registry_sha256=sha(out/'RUN_REGISTRY.csv')))
