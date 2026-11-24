"""Kaggle-only source CIs, pinned set FAD and position heatmaps."""
import csv,hashlib,json,time
from collections import defaultdict
from pathlib import Path
from functools import lru_cache

METRICS=('mel_ssim','kl','kl_x1000','pq','visqol','stereo_abs_error','mse','rms','lsd_local','boundary_jump_abs')
PAIRS=(('S','Cv'),('S','C'),('V','C'),('Cv','C'),('X','C'))

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(path,value):Path(path).write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')

@lru_cache(maxsize=32)
def indices(n):
    import numpy as np
    return np.random.default_rng(20261117).integers(n,size=(10000,n))

def interval(values):
    import numpy as np
    a=np.asarray(values,dtype=np.float64)
    if len(a)<2:return dict(n=len(a),mean=float(a.mean()) if len(a) else None,ci95=None)
    ix=indices(len(a))
    return dict(n=len(a),mean=float(a.mean()),ci95=np.quantile(a[ix].mean(1),[.025,.975]).tolist())

def main(spec):
    assert Path('/kaggle/input').exists()
    import numpy as np
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from pinned_fad import frechet_distance
    from threadpoolctl import threadpool_limits
    threadpool_limits(limits=2)
    # Source resampling fixtures, executed remotely before any report statistic.
    assert interval([0.,0.,0.])['ci95']==[0.,0.]
    assert interval([1.,2.,3.])['mean']==2.
    assert interval([])['ci95'] is None
    started=time.perf_counter();out=Path('k4-aggregate');out.mkdir()
    ids=spec['cohort']['source_ids'];assert len(ids)==len(set(ids))==16
    rows={};embeddings={};profiles={};seen=set();bindings=set();regions={}
    for pin in spec['parts']:
        hits=[p for p in Path('/kaggle/input').rglob('k4/result.json') if sha(p)==pin['sha256']];assert len(hits)==1
        base=hits[0].parent;r=json.loads(hits[0].read_text());assert r['status']=='COMPLETE_K4_POSITION_PART'
        assert r['cohort_sha256']==spec['cohort_sha256'] and r['n_sources']==4
        assert not seen.intersection(r['source_ids']);seen.update(r['source_ids']);bindings.add(r['evaluator_binding'])
        for f in r['files']:assert sha(base/f['path'])==f['sha256']
        for p in sorted((base/'rows').glob('*.jsonl')):
            for line in p.read_text().splitlines():
                x=json.loads(line);key=(x['source_id'],x['arm'],x['aligned'],x['region']);assert key not in rows;rows[key]=x
                regions[x['region']]={k:x[k] for k in ['region','kind','start','stop']}
        for p in sorted((base/'embeddings').glob('*.jsonl')):
            for line in p.read_text().splitlines():
                x=json.loads(line);key=(x['source_id'],x['arm'],x['aligned'],x['region']);assert key not in embeddings;embeddings[key]=x['embedding']
        for p in sorted((base/'phase').glob('*.jsonl')):
            for line in p.read_text().splitlines():
                x=json.loads(line);key=(x['source_id'],x['arm'],x['aligned']);assert key not in profiles;profiles[key]=x['phase_mse']
    assert seen==set(ids) and len(bindings)==1
    summaries=[];interactions=[]
    for aligned in [False,True]:
        for reg in sorted(regions,key=lambda k:(regions[k]['kind'],regions[k]['start'])):
            region=regions[reg]
            for left,right in PAIRS:
                for metric in METRICS:
                    valid=[];delta=[]
                    for sid in ids:
                        a=rows.get((sid,left,aligned,reg),{}).get(metric);b=rows.get((sid,right,aligned,reg),{}).get(metric)
                        if a is not None and b is not None:valid.append(sid);delta.append(a-b)
                    summary=dict(**region,aligned=aligned,contrast=left+'-'+right,metric=metric,**interval(delta),missing_sources=sorted(set(ids)-set(valid)),bootstrap_draws=10000,unit='source',ci_scope='pointwise exploratory')
                    summaries.append(summary)
            if region['kind'] in ['native1s','block2048','context10s']:
                middle=[k for k,v in regions.items() if v['kind']==region['kind'] and ((v['start']+v['stop'])/2>=10*44100 and (v['start']+v['stop'])/2<20*44100 if region['kind']=='context10s' else v['start']>=10*44100 and v['stop']<=20*44100)]
                for metric in METRICS:
                    delta=[]
                    for sid in ids:
                        a=rows.get((sid,'S',aligned,reg),{}).get(metric);b=rows.get((sid,'Cv',aligned,reg),{}).get(metric)
                        center=[]
                        for k in middle:
                            x=rows.get((sid,'S',aligned,k),{}).get(metric);y=rows.get((sid,'Cv',aligned,k),{}).get(metric)
                            if x is not None and y is not None:center.append(x-y)
                        if a is not None and b is not None and center:delta.append(a-b-float(np.mean(center)))
                    interactions.append(dict(**region,aligned=aligned,contrast='(S-Cv)_position_minus_middle',metric=metric,**interval(delta),middle_regions=middle))
    for metric in METRICS:
        for label,data in [('contrasts',summaries),('interactions',interactions)]:
            target=out/f'{label}-{metric}.jsonl'
            with target.open('w') as f:
                for r in data:
                    if r['metric']==metric:f.write(json.dumps(r,allow_nan=False)+'\n')
    fad=[]
    for aligned in [False,True]:
        for reg in sorted({k[3] for k in embeddings}):
            point={};valid=[s for s in ids if all((s,a,aligned,reg) in embeddings for a in ['C','X','V','Cv','S'])]
            if len(valid)<2:continue
            clean=np.array([embeddings[s,'C',aligned,reg] for s in valid])
            for arm in ['X','V','Cv','S']:
                value=frechet_distance(np.array([embeddings[s,arm,aligned,reg] for s in valid]),clean);point[arm]=value
                fad.append(dict(**regions[reg],aligned=aligned,arm=arm,n_sources=len(valid),fad=value,ci95=None,reason='K4 exploratory set point estimate; not a per-source score'))
            fad.append(dict(**regions[reg],aligned=aligned,arm='S-Cv',n_sources=len(valid),fad=point['S']-point['Cv'],ci95=None,reason='Difference of cohort FAD to same clean set'))
    dump(out/'fad-points.json',fad)
    phase_summaries=[]
    fig,axes=plt.subplots(2,1,figsize=(11,7),sharex=True)
    for aligned,ax in zip([False,True],axes):
        valid=[s for s in ids if (s,'S',aligned) in profiles and (s,'Cv',aligned) in profiles]
        if len(valid)<2:continue
        d=np.array([np.asarray(profiles[s,'S',aligned])-profiles[s,'Cv',aligned] for s in valid])
        ix=np.random.default_rng(20261117).integers(len(valid),size=(10000,len(valid)))
        weights=np.array([np.bincount(row,minlength=len(valid)) for row in ix])/len(valid)
        draws=weights@d;ci=np.quantile(draws,[.025,.975],axis=0);mean=d.mean(0)
        edge=np.r_[np.arange(32),np.arange(2016,2048)];center=np.arange(992,1056)
        contrast=interval(d[:,edge].mean(1)-d[:,center].mean(1))
        phase_summaries.append(dict(aligned=aligned,n_sources=len(valid),contrast='MSE(S-Cv): boundary64-minus-middle64 phases',edge_phases=edge.tolist(),middle_phases=center.tolist(),**contrast,profile_mean=mean.tolist(),profile_ci95=ci.tolist()))
        ax.plot(mean,color='navy');ax.fill_between(np.arange(2048),ci[0],ci[1],alpha=.2);ax.axhline(0,color='grey',lw=.8);ax.set_ylabel('Delta MSE');ax.set_title(('Aligned' if aligned else 'Raw')+'; source CI95, pointwise exploratory')
        del draws
    axes[-1].set_xlabel('Reference sample index modulo 2048');fig.tight_layout();fig.savefig(out/'phase2048.png',dpi=150);plt.close(fig)
    dump(out/'phase-summary.json',phase_summaries)
    heatmaps=[('native1s',['mel_ssim','kl','pq']),('context10s',['pq','visqol','mel_ssim']),('block2048',['kl','mse','stereo_abs_error'])]
    for kind,metrics in heatmaps:
        reglist=sorted([k for k,v in regions.items() if v['kind']==kind],key=lambda k:regions[k]['start'])
        fig,axes=plt.subplots(2,len(metrics),figsize=(14,6),squeeze=False)
        for i,aligned in enumerate([False,True]):
            for j,metric in enumerate(metrics):
                arr=np.full((len(PAIRS),len(reglist)),np.nan)
                for k,(a,b) in enumerate(PAIRS):
                    lookup={r['region']:r for r in summaries if r['kind']==kind and r['aligned']==aligned and r['metric']==metric and r['contrast']==a+'-'+b}
                    for l,reg in enumerate(reglist):arr[k,l]=lookup[reg]['mean'] if lookup[reg]['mean'] is not None else np.nan
                limit=float(np.nanmax(np.abs(arr))) if np.isfinite(arr).any() else 1.;limit=max(limit,1e-12)
                centers=np.array([(regions[r]['start']+regions[r]['stop'])/(2*44100) for r in reglist])
                edges=np.r_[centers[0]-(centers[1]-centers[0])/2,(centers[:-1]+centers[1:])/2,centers[-1]+(centers[-1]-centers[-2])/2]
                im=axes[i,j].pcolormesh(edges,np.arange(len(PAIRS)+1)-.5,arr,cmap='RdBu_r',vmin=-limit,vmax=limit,shading='flat');axes[i,j].set_yticks(range(len(PAIRS)),[a+'-'+b for a,b in PAIRS]);axes[i,j].set_title(metric+' / '+('aligned' if aligned else 'raw'));axes[i,j].set_xlabel('Window center (seconds)');fig.colorbar(im,ax=axes[i,j],shrink=.8)
        fig.suptitle(kind+' — exploratory; context is not native window score');fig.tight_layout();fig.savefig(out/(kind+'.png'),dpi=150);plt.close(fig)
    candidates=[r for r in interactions if r['ci95'] and (r['ci95'][0]>0 or r['ci95'][1]<0)]
    # Preserve all candidates; no selection or multiplicity-adjusted claim.
    with (out/'position-candidates.jsonl').open('w') as f:
        for r in candidates:f.write(json.dumps(r,allow_nan=False)+'\n')
    result=dict(status='COMPLETE_K4_EXPLORATORY_AGGREGATE',verdict='INCONCLUSIVE_DISCOVERY_REQUIRES_FRESH_CONFIRMATION',n_sources=16,bootstrap_draws=10000,seed=20261117,cohort_sha256=spec['cohort_sha256'],evaluator_binding=next(iter(bindings)),n_scalar_rows=len(summaries),n_interactions=len(interactions),candidate_count=len(candidates),wall_s=time.perf_counter()-started,gpu_h=0,files=[dict(path=p.name,sha256=sha(p),bytes=p.stat().st_size) for p in sorted(out.iterdir()) if p.is_file()],fad_ci='not computed for exploratory K4; preregistered',official_split='train',fresh_test_accessed=False)
    dump(out/'result.json',result)

if __name__=='__main__':raise SystemExit('Use committed Kaggle package')
