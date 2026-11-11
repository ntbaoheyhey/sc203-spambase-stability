"""Train-only G1/G2 worker. Fits never access clean; score caches are reused."""
import ast
import hashlib
import json
import math
from pathlib import Path
import shutil
import time
import numpy as np
import soundfile as sf
import librosa
from metric_runtime import Metrics,FRAMES,sha,write
from m1 import fit_apply,route
from b1_transfer import transfer
from b1_selection_transform import SelectionConfig,smooth_ratio
from b1_transfer import LOCK,validate
from s2_lite import paired

BRANCHES=('input','vae','sonicmaster','B1-0','B1-C','Cstar','blend_0p5','vrg_residual_1','M1')

def frozen_kernel():
    nodes=[n for n in ast.parse(Path('b1_selected_transfer.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='_arithmetic']
    assert len(nodes)==1
    ns=dict(np=np,librosa=librosa,LOCK=LOCK,validate=validate,smooth_ratio=smooth_ratio)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),'unchanged-frozen-arithmetic','exec'),ns)
    return ns['_arithmetic']

def imported_cache():
    target=Path('metrics');target.mkdir(exist_ok=True)
    imported=0
    for p in Path('/kaggle/input').rglob('metrics/*/result.json'):
        seal=p.with_name('complete.json');assert seal.exists()
        assert sha(p)==json.loads(seal.read_text())['result_sha256']
        dest=target/p.parent.name;dest.mkdir(exist_ok=True)
        for name in ('intent.json','result.json','complete.json'):
            src=p.parent/name;out=dest/name
            if out.exists(): assert sha(out)==sha(src)
            else: shutil.copyfile(src,out)
        imported+=1
    return imported

def power(records):
    eligible=[r for r in records if r['fit']['fitted']]
    results={}
    for metric,delta in (('ssim',.02),('pq',.10)):
        grouped={}
        for r in eligible:
            grouped.setdefault(r['source_id'],[]).append(r['scores']['M1'][metric]-r['scores']['sonicmaster'][metric])
        values=np.array([np.mean(v) for k,v in sorted(grouped.items())])
        assert len(values)>1
        sd=float(values.std(ddof=1));n=max(2,math.ceil((1.959964+.841621)**2*sd*sd/(delta*delta)))
        results[metric]=dict(source_sd=sd,pilot_sources=len(values),delta=delta,power=.8,
            required_sources=n,available_dev1_sources=24,underpowered=n>24,approximation='normal paired source means')
    return results

def main(spec):
    start=time.monotonic();out=Path('dev-results');out.mkdir(exist_ok=False)
    assert spec['phase'] in ('G1','G2')
    assert all(r['official_split']=='train' and r['role']=='dev-1' for r in spec['rows'])
    assert len({r['id'] for r in spec['rows']})==len(spec['rows'])
    source_audio={};generated={};prior={}
    for p in Path('/kaggle/input').rglob('prepared-audio/result.json'):
        summary=json.loads(p.read_text());assert summary['status']=='COMPLETE'
        for r in summary['rows']:
            if r['role']=='dev-1':source_audio[r['id']]=(p.parent/r['id'],r)
    for p in Path('/kaggle/input').rglob('generated/*/receipt.json'):
        r=json.loads(p.read_text())
        if r['role']=='dev-1':generated[r['id']]=(p.parent,r)
    for p in Path('/kaggle/input').rglob('dev-results/*/result.json'):
        r=json.loads(p.read_text());assert r['sample_id'] not in prior
        prior[r['sample_id']]=(p.parent,r)
    imported=imported_cache()
    engine=Metrics(spec)
    cstar=frozen_kernel();records=[]
    config=SelectionConfig(**spec['cstar_config'])
    for row in spec['rows']:
        sid=row['id'];folder=out/sid;folder.mkdir()
        previous=None
        if sid in prior:
            parent,record=prior[sid]
            assert record['source_id']==row['source_id'] and record['attributes']==row['specifics']
            for p in parent.iterdir():
                if p.is_file():shutil.copyfile(p,folder/p.name)
            for b,h in record['audio_hashes'].items(): assert sha(folder/(b+'.wav'))==h
            previous=record
        parent,original=source_audio[sid];gen,generated_record=generated[sid]
        assert original['source_id']==generated_record['source_id']==row['source_id']
        waves={};paths={}
        for branch,p,pin in [('input',parent/'X.wav',original['hashes']['X']['wav_sha256']),
            ('clean',parent/'C.wav',original['hashes']['C']['wav_sha256']),
            ('vae',gen/'V.wav',generated_record['hashes']['V']),
            ('sonicmaster',gen/'S.wav',generated_record['hashes']['S'])]:
            assert sha(p)==pin
            wave,sr=sf.read(p,always_2d=True)
            assert sr==44100 and len(wave)>=FRAMES
            waves[branch]=wave[:FRAMES]
        x,v,s=(waves[b] for b in ('input','vae','sonicmaster'))
        # No clean argument crosses this fit boundary.
        if previous:
            waves['M1'],sr=sf.read(folder/'M1.wav',always_2d=True)
            assert sr==44100
            fit=previous['fit']
        else:
            waves['M1'],fit=fit_apply(x,v,s,row['specifics'],**spec['m1_config'])
        if spec['phase']=='G1':
            branches=('input','sonicmaster','M1')
        else:
            branches=BRANCHES
            for b in ('B1-0','B1-C'): waves[b],_=transfer(x,v,s,b)
            waves['Cstar']=cstar(x,v,s,config,config.transfer)
            waves['blend_0p5']=.5*x+.5*s;waves['vrg_residual_1']=s+x-v
        for b in (*branches,'clean'):
            paths[b]=folder/(b+'.wav')
            if not paths[b].exists():sf.write(paths[b],np.clip(waves[b],-1,1),44100,subtype='PCM_16')
        scores={}
        for b in branches: scores[b]=engine.score(paths[b],paths['clean'],row['specifics'],'cheap')
        # Pilot PQ is required for the prospective power estimate.
        if spec['phase']=='G1':
            for b in ('sonicmaster','M1'):scores[b]['pq']=engine.score(paths[b],None,[],'pq')
        record=dict(sample_id=sid,source_id=row['source_id'],attributes=row['specifics'],
            fit=fit,scores=scores,audio_hashes={b:sha(p) for b,p in paths.items()},official_split='train')
        if previous:
            # Preserve the old per-sample receipt with a distinct name.
            (folder/'result.json').rename(folder/'prior-G1-result.json')
        write(folder/'result.json',record);records.append(record)
        print(json.dumps(dict(completed=len(records),expected=len(spec['rows']),phase=spec['phase'])),flush=True)
    if spec['phase']=='G1':
        fits=[r['fit'] for r in records if r['fit']['fitted']]
        convergence=float(np.mean([r['converged'] for r in fits]))
        maximum=max(r['seconds'] for r in fits)
        result=dict(status='PASS' if convergence>=.9 and maximum<=60 else 'FAIL_G1',
            sources=len({r['source_id'] for r in records}),samples=len(records),invertible=len(fits),
            convergence_fraction=convergence,max_seconds_per_clip=maximum,
            power=power(records),efficacy_claim=False)
    else:
        # G2 assembly is a separate stored-result step after all required branches.
        result=dict(status='CHEAP_COMPLETE',samples=len(records))
    result.update(wall_s=time.monotonic()-start,imported_metric_results=imported,rows=records)
    write(out/'result.json',result)
