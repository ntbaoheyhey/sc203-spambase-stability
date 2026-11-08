"""Source-bootstrap P1 headroom, observed Pareto points and a separate full gate."""
from common import *
import argparse
import csv
import numpy as np
from threadpoolctl import threadpool_limits
from r2_roster import load_roster
from p1_statistics import METRICS,DIRECTION,THRESHOLD,metric_oracle,gate_candidate
from sonic_panel.metrics import frechet_distance
from sonic_v8.statistics import weighted_frechet,frechet_scipy

SOURCE=OUT/'p1-full-cpu-metrics'
BASE=OUT/'r2-alt-cpu-metrics'
DEST=OUT/'p1-full-statistics'
NAMES=['alpha_0','alpha_0.25','alpha_0.5','alpha_0.75','alpha_1','alpha_1.25','K4','K8','K16']
REPS=10000
SEED=15007


def csvwrite(path,rows):
    with path.open('x',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]))
        writer.writeheader();writer.writerows(rows)


def gather():
    rows=load_roster('p1_trainval329')
    completion=read(SOURCE/'result.json')
    assert completion['status']=='complete' and completion['completed']==329
    assert completion['test_scored'] is False and completion['consumed_scored'] is False
    pins={p['path']:p['sha256'] for p in completion['receipts']}
    assert len(pins)==329*9
    values=[];emb=[];targets=[];baseline=[];base_emb=[]
    for row in rows:
        scores=[];embeddings=[]
        for name in NAMES:
            path=SOURCE/name/(row['id']+'.json')
            assert sha(path)==pins[str(path)]
            r=read(path)
            assert r['v11_split']==row['v11_split'] and r['scope']=='p1_trainval329'
            assert sha(r['embedding']['path'])==r['embedding']['sha256']
            scores.append([r['metrics'][m] for m in METRICS])
            embeddings.append(np.load(r['embedding']['path'],allow_pickle=False))
        values.append(scores);emb.append(embeddings)
        for role,collection in [('baseline',base_emb),('target',targets)]:
            path=BASE/'metrics'/role/(row['id']+'.json');r=read(path)
            assert sha(path.with_suffix('.npy'))==r['embedding_sha256']
            assert r['v11_split'] in ('train','val')
            collection.append(np.load(path.with_suffix('.npy'),allow_pickle=False))
            if role=='baseline':baseline.append([r['metrics'][m] for m in METRICS])
    values=np.asarray(values,dtype=float);emb=np.asarray(emb,dtype=float)
    assert values.shape==(329,9,5) and np.isfinite(values).all()
    systems={n:values[:,j] for j,n in enumerate(NAMES)}
    embeddings={n:emb[:,j] for j,n in enumerate(NAMES)}
    systems['SonicMaster']=np.asarray(baseline);embeddings['SonicMaster']=np.asarray(base_emb)
    choices={}
    for j,metric in enumerate(METRICS):
        name='scalar_oracle_'+metric
        systems[name],embeddings[name],choice=metric_oracle(values[:,:6],emb[:,:6],j)
        choices[name]=choice.tolist()
    return rows,systems,embeddings,np.asarray(targets),choices


def fad_bootstrap(name,x,y,draws,ids):
    folder=DEST/'fad'/name;folder.mkdir(parents=True,exist_ok=True)
    identity=hashlib.sha256(json.dumps({'ids':ids,'seed':SEED,'reps':REPS,
        'x':hashlib.sha256(x.tobytes()).hexdigest(),'y':hashlib.sha256(y.tobytes()).hexdigest()},sort_keys=True).encode()).hexdigest()
    final=folder/'summary.json'
    if final.exists():
        saved=read(final);assert saved['identity']==identity
        assert sha(saved['bootstrap']['path'])==saved['bootstrap']['sha256']
        return saved,np.load(saved['bootstrap']['path'],allow_pickle=False)
    # Direct covariance and weighted sample-space calculations must agree.
    checks=[]
    for ix in [np.arange(len(x)),*draws[:3]]:
        a=weighted_frechet(x,y,np.bincount(ix,minlength=len(x)))
        b=frechet_distance(x[ix],y[ix])
        error=abs(a-b);assert error<=1e-7
        checks.append(error)
    # A different sqrtm route on the prospectively defined leading draw subset.
    subset=np.array(sorted(range(len(ids)),key=lambda i:hashlib.sha256(
        (str(ids[i].split('_')[0])+'v15-full-independent').encode()).hexdigest())[:17])
    error=abs(frechet_scipy(x[subset],y[subset])-frechet_distance(x[subset],y[subset]))
    assert error<=1e-7;checks.append(error)
    chunks=[]
    for start in range(0,REPS,100):
        stop();assert now()<'2026-11-09T00:00:00'
        path=folder/('block-'+str(start).zfill(5)+'.npz')
        if path.exists():
            with np.load(path,allow_pickle=False) as old:
                assert str(old['identity'])==identity
                block=old['values']
        else:
            block=np.array([weighted_frechet(x,y,np.bincount(ix,minlength=len(x))) for ix in draws[start:start+100]])
            with path.open('xb') as stream:np.savez(stream,identity=identity,values=block)
        assert block.shape==(100,) and np.isfinite(block).all()
        chunks.append(block)
        if start%1000==0:print('P1 FAD',name,start+100,'/',REPS,flush=True)
    values=np.concatenate(chunks);path=folder/'bootstrap.npy'
    with path.open('xb') as stream:np.save(stream,values,allow_pickle=False)
    result={'utc':now(),'identity':identity,'n':len(x),'mean':frechet_distance(x,y),
            'ci95':np.percentile(values,[2.5,97.5]).tolist(),'bootstrap':artifact(path),
            'max_independent_error':max(checks),'tolerance':1e-7,'seed':SEED,'resamples':REPS}
    put(final,result)
    return result,values


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--slot',type=int,choices=[1,2],default=1);args=parser.parse_args()
    stamp=dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    ctx=launch('p1-full-statistics-'+stamp,'scripts/v15/analyze_p1_full.py',parameters={'bootstrap':REPS,'seed':SEED,'test_scored':False})
    locks=[mutex('p1-full-statistics'),mutex('heavy-cpu-slot-'+str(args.slot))]
    limits=threadpool_limits(limits=1)
    DEST.mkdir(exist_ok=True)
    rows,systems,embeddings,target,choices=gather()
    plan={'rows':rows,'source':artifact(SOURCE/'result.json'),'choices':choices,'seed':SEED,
          'scope':'train+validation329; target-dependent exploratory oracles; DEVICE DEVIATION','test_scored':False}
    if (DEST/'plan.json').exists():assert read(DEST/'plan.json')==plan
    else:put(DEST/'plan.json',plan)
    summaries=[];headrooms=[];frontiers=[];gates={};noop=[]
    for group in ['trainval','train','val']:
        ix=np.arange(329) if group=='trainval' else np.array([i for i,r in enumerate(rows) if r['v11_split']==group])
        ids=[rows[i]['id'] for i in ix];n=len(ix)
        draws=np.random.default_rng(SEED).integers(n,size=(REPS,n))
        stats={};fads={};boots={}
        for name,all_values in systems.items():
            stop();values=all_values[ix];stats[name]=values.mean(0)
            for j,m in enumerate(METRICS):
                boot=values[draws,j].mean(1);lo,hi=np.percentile(boot,[2.5,97.5])
                summaries.append({'split':group,'method':name,'metric':m,'mean':float(stats[name][j]),'ci_low':float(lo),'ci_high':float(hi),'sources':n})
                a=systems['alpha_0'][ix,j]*DIRECTION[j];b=systems['SonicMaster'][ix,j]*DIRECTION[j]
                v=values[:,j]*DIRECTION[j]
                for ref in ['Copy','SonicMaster','best_system_mean','per_source_best']:
                    if ref=='best_system_mean':
                        delta=v.mean()-max(a.mean(),b.mean())
                        samples=v[draws].mean(1)-np.maximum(a[draws].mean(1),b[draws].mean(1))
                    else:
                        reference={'Copy':a,'SonicMaster':b,'per_source_best':np.maximum(a,b)}[ref]
                        difference=v-reference;delta=difference.mean();samples=difference[draws].mean(1)
                    low,high=np.percentile(samples,[2.5,97.5])
                    headrooms.append({'split':group,'method':name,'metric':m,'reference':ref,
                        'favorable_delta':float(delta),'ci_low':float(low),'ci_high':float(high),'sources':n})
            saved,boot=fad_bootstrap(group+'-'+name,embeddings[name][ix],target[ix],draws,ids)
            fads[name]=saved['mean'];boots[name]=boot
            summaries.append({'split':group,'method':name,'metric':'fad_clap_v2','mean':saved['mean'],
                'ci_low':saved['ci95'][0],'ci_high':saved['ci95'][1],'sources':n})
        for name in systems:
            for ref,baseline_name in [('Copy','alpha_0'),('SonicMaster','SonicMaster')]:
                low,high=np.percentile(boots[baseline_name]-boots[name],[2.5,97.5])
                headrooms.append({'split':group,'method':name,'metric':'fad_clap_v2','reference':ref,
                    'favorable_delta':fads[baseline_name]-fads[name],'ci_low':float(low),'ci_high':float(high),'sources':n})
            for j,metric in enumerate(METRICS[:4]+['fad_clap_v2']):
                point={k:(DIRECTION[j]*v[j] if j<4 else -fads[k]) for k,v in stats.items()}
                dom=[k for k in stats if point[k]>=point[name] and stats[k][4]>=stats[name][4] and (point[k]>point[name] or stats[k][4]>stats[name][4])]
                frontiers.append({'split':group,'method':name,'metric':metric,'reference_mean':float(stats[name][j] if j<4 else fads[name]),
                                  'pq_mean':float(stats[name][4]),'nondominated':not dom,'dominated_by':'|'.join(dom),'sources':n})
        for j,m in enumerate(METRICS):
            difference=DIRECTION[j]*(systems['alpha_0'][ix,j]-systems['SonicMaster'][ix,j])
            lo,hi=np.percentile(difference[draws].mean(1),[2.5,97.5])
            noop.append({'split':group,'metric':m,'copy_wins':int((difference>0).sum()),'model_wins':int((difference<0).sum()),
                         'ties':int((difference==0).sum()),'copy_favorable_delta':float(difference.mean()),'ci_low':float(lo),'ci_high':float(hi),'sources':n})
        gates[group]={name:gate_candidate(stats[name],stats['alpha_0'],stats['SonicMaster'],fads[name],fads['alpha_0'],fads['SonicMaster'])
                      for name in systems if name not in ['alpha_0','SonicMaster']}
        print('P1 group complete',group,n,flush=True)
    passed=[name for name,value in gates['trainval'].items() if value['pass']]
    for name,data in [('summary.csv',summaries),('headroom.csv',headrooms),('pareto.csv',frontiers),('noop.csv',noop)]:
        csvwrite(DEST/name,data)
    result={'utc':now(),'status':'complete','scope':'P1-full329 train+val; DEVICE DEVIATION','sources':329,
            'split_counts':{'train':247,'val':82},'bootstrap':REPS,'seed':SEED,'gates':gates,
            'gate_P1_full':'PASS' if passed else 'FAIL','passed_candidates':passed,'test_scored':False,
            'new_method_confirmed':False,'FROZEN_SELECTION_created':False,
            'scalar_oracle':'Each reference metric selects a target-dependent alpha; PQ and other metrics use that same waveform',
            'gate_is_not_final_method_success':True,'final_method_criterion':'Unchanged PREREG_v12: reference AND PQ practical/significant vs both baselines',
            'wall_s':time.monotonic()-ctx['start'],'cpu_s':time.process_time()-ctx['cpu_start']}
    put(DEST/'result.json',result)
    record(ctx,'v15_p1_full_statistics_'+stamp,[DEST/'result.json',DEST/'plan.json'],metrics=list(DEST.glob('*.csv')))
    print(json.dumps({'gate':result['gate_P1_full'],'passed_candidates':passed,'sources':329}),flush=True)


if __name__=='__main__':main()
