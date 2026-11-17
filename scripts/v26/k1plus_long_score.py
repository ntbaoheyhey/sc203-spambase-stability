"""Kaggle-only geometry of a locked same-interval proxy, with source CIs."""
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import time
import uuid


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,r):Path(p).write_text(json.dumps(r,indent=2,allow_nan=False)+'\n')
def eligible(w):return all(w['end_s']<=t-1 or w['start_s']>=t+1 for t in [30,60])


def main(spec):
    assert Path('/kaggle/input').exists()
    import numpy as np
    import soundfile as sf
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from threadpoolctl import threadpool_limits
    from detectors import drift_features
    from pilot_contract import interval
    from runlog import FIELDS
    threadpool_limits(limits=2)
    started=time.perf_counter();out=Path('long-score');out.mkdir();(out/'sources').mkdir()
    hits=[p for p in Path('/kaggle/input').rglob('k1plus-long/result.json') if sha(p)==spec['inference_sha256']]
    assert len(hits)==1
    generated=json.loads(hits[0].read_text());base=hits[0].parent
    assert generated['status']=='COMPLETE_K1PLUS_LONG_PROXY' and generated['n_sources']==16
    assert generated['cohort_sha256']==spec['cohort_sha256'] and not generated['natural_contiguous_90s']
    assert set(generated['source_ids'])==set(spec['source_ids'])
    pairs=[('S_off','S_fix'),('S_corrected','S_fix'),('S_off','C'),('S_fix','C'),('S_corrected','C')]
    records=[];registry=[];window_records=[];runtimes=[]
    for item in generated['rows']:
        sid=item['source_id'];waves={}
        files={p['path']:p for p in item['files']}
        for arm in ['C','S_off','S_fix','S_corrected']:
            rel=f'audio/{sid}/{arm}.wav';pin=files[rel];path=base/rel
            assert sha(path)==pin['sha256']
            wave,sr=sf.read(path,dtype='float64',always_2d=True)
            assert wave.shape==(3969000,2) and sr==44100 and np.isfinite(wave).all()
            waves[arm]=wave[:3966960]
        per_source=[]
        for left,right in pairs:
            begin=time.perf_counter()
            drift=drift_features(waves[left],waves[right],max_lag_s=.30)
            summary={};seams=[]
            for w in drift['windows']:
                w['included_after_splice_exclusion']=eligible(w)
                window_records.append(dict(source_id=sid,contrast=left+'-'+right,**w))
            for method in ['xcorr','gcc_phat']:
                valid=[w for w in drift['windows'] if eligible(w) and w[method]['lag_samples'] is not None]
                if len(valid)<3:
                    summary[method]=dict(available=False,n_valid=len(valid));continue
                times=np.array([(w['start_s']+w['end_s'])/2 for w in valid])
                values=np.array([w[method]['lag_samples'] for w in valid],dtype=float)
                slope,offset=np.polyfit(times,values,1)
                summary[method]=dict(available=True,n_valid=len(valid),lag_span_samples=float(np.ptp(values)),
                    slope_samples_per_s=float(slope),offset_samples=float(offset),
                    bound_hits=int((np.abs(values)>=13230).sum()),
                    residual_rms_samples=float(np.sqrt(np.mean((values-(offset+slope*times))**2))))
                for seam in [20,40,80]:
                    before=[w[method]['lag_samples'] for w in valid if seam-2<=w['start_s'] and w['end_s']<=seam]
                    after=[w[method]['lag_samples'] for w in valid if seam<=w['start_s'] and w['end_s']<=seam+2]
                    seams.append(dict(seam_s=seam,method=method,before_n=len(before),after_n=len(after),
                        delta_after_minus_before_samples=float(np.median(after)-np.median(before)) if before and after else None,
                        scope='Local crossfade-window lag change; not assumed to be a clock step'))
            record=dict(source_id=sid,contrast=left+'-'+right,summary=summary,seams=seams,
                        common_frames=3966960,trim_frames=2040,excluded_intervals_s=[[29,31],[59,61]],
                        natural_contiguous_90s=False,alignment_applied=False,features_only=True)
            records.append(record);per_source.append(dict(**record,all_windows=drift))
            seconds=time.perf_counter()-begin
            row={k:'' for k in FIELDS};row.update(run_id=uuid.uuid4().hex,date_utc=datetime.now(timezone.utc).isoformat(),
                job=spec['job'],account=spec['account'],code_commit=spec['code_commit'],engine_mode='TRAIN_LONG_PROXY_DIAGNOSTICS',
                split='train',n_items=1,item_list_sha256=hashlib.sha256(sid.encode()).hexdigest(),seed=20261117,
                other_params_json=json.dumps(dict(operation='K1plus_long_proxy',source_id=sid,contrast=left+'-'+right,
                    natural_contiguous_90s=False,cohort_sha256=spec['cohort_sha256'])),
                outputs_ref=spec['kernel_ref']+'/long-score/sources/'+sid+'.json',metrics_ref=spec['kernel_ref']+'/long-score/result.json',
                wall_s=seconds,s_per_item=seconds,gpu_h=0,backfilled=0)
            registry.append(row)
        dump(out/'sources'/(sid+'.json'),per_source)
        for arm,pin in item['arms'].items():
            r=pin['record'];runtimes.append(dict(source_id=sid,arm=arm,
                engine_wall_s=r.get('wall_s'),pipeline_s=r.get('pipeline_s',r.get('wall_s')),
                restitch_io_s=r.get('restitch_io_s'),timings=r.get('timings'),n_chunks=r.get('n_chunks')))
        print('K1PLUS_LONG_SCORED',sid,flush=True)
    source_cis=[];seam_cis=[]
    for left,right in pairs:
        contrast=left+'-'+right;group=[r for r in records if r['contrast']==contrast]
        for method in ['xcorr','gcc_phat']:
            for metric in ['lag_span_samples','slope_samples_per_s','residual_rms_samples']:
                valid=[r['summary'][method][metric] for r in group if r['summary'][method]['available']]
                source_cis.append(dict(contrast=contrast,method=method,metric=metric,**interval(valid)))
            for seam in [20,40,80]:
                valid=[s['delta_after_minus_before_samples'] for r in group for s in r['seams']
                       if s['method']==method and s['seam_s']==seam and s['delta_after_minus_before_samples'] is not None]
                seam_cis.append(dict(contrast=contrast,method=method,seam_s=seam,**interval(valid)))
    dump(out/'source-ci.json',source_cis);dump(out/'seam-ci.json',seam_cis);dump(out/'runtime.json',runtimes)
    with (out/'all-windows.jsonl').open('w') as stream:
        for r in window_records:stream.write(json.dumps(r,allow_nan=False)+'\n')
    fig,axes=plt.subplots(2,1,figsize=(12,7),sharex=True)
    for method,ax in zip(['xcorr','gcc_phat'],axes):
        for left,right in pairs[:2]:
            selected=[r for r in window_records if r['contrast']==left+'-'+right and r['included_after_splice_exclusion']]
            points=[]
            for start in sorted({r['start_s'] for r in selected}):
                values=[r[method]['lag_samples'] for r in selected if r['start_s']==start and r[method]['lag_samples'] is not None]
                ci=interval(values)
                if ci['ci95'] is not None:points.append((start+.5,ci['mean'],*ci['ci95']))
            if points:
                a=np.asarray(points);ax.plot(a[:,0],a[:,1],label=left+'-'+right);ax.fill_between(a[:,0],a[:,2],a[:,3],alpha=.15)
        for seam in [20,40,60,80]:ax.axvline(seam,color='grey',alpha=.3)
        for lo,hi in [[29,31],[59,61]]:ax.axvspan(lo,hi,color='grey',alpha=.15)
        ax.set_ylabel(method+' lag (samples)');ax.legend()
    axes[-1].set_xlabel('Proxy time (seconds)');fig.suptitle('Same-interval 90 s proxy; raw lags, pointwise source CI95')
    fig.tight_layout();fig.savefig(out/'lag-profile.png',dpi=150);plt.close(fig)
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=FIELDS);writer.writeheader();writer.writerows(registry)
    dump(out/'result.json',dict(status='COMPLETE_K1PLUS_LONG_PROXY_DIAGNOSTICS',n_sources=16,n_comparisons=len(records),
        source_ids=spec['source_ids'],cohort_sha256=spec['cohort_sha256'],rows=records,source_cis=source_cis,seam_cis=seam_cis,
        runtime=runtimes,wall_s=time.perf_counter()-started,gpu_h=0,source_bootstrap_draws=10000,seed=20261117,
        natural_contiguous_90s=False,verdict='INCONCLUSIVE_FULLSONG_GENERALITY',labels_produced=0,
        limitation='Geometry on repeated intervals; slope summarizes crossfade lag, not a physical sample-clock rate.',
        files=[dict(path=str(p.relative_to(out)),sha256=sha(p),bytes=p.stat().st_size) for p in sorted(out.rglob('*')) if p.is_file()]))
