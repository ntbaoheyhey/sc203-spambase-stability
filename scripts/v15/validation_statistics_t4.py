"""Prospectively locked descriptive analyses; preserves every input artifact."""
from common import *
import csv
import sys
import numpy as np
from scipy.stats import wilcoxon
from threadpoolctl import threadpool_limits
sys.path.insert(0, str(Path('src').resolve()))
from sonic_panel.v7b_analysis import GramFrechet

METRICS = ['mel_ssim', 'mr_stft', 'lsd', 'si_sdr', 'pq']
DIR = np.array([1, -1, -1, 1, 1])
TH = np.array([.02, .05, .5, 1, .10])


def csvwrite(path, rows):
    with path.open('x', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


def ci(values):
    return np.percentile(values, [2.5, 97.5]).tolist()


def verified(pin):
    assert sha(pin['path']) == pin['sha256'], pin['path']
    return pin['path']


def holm(p):
    result = np.zeros(len(p)); current = 0.
    for rank, i in enumerate(np.argsort(p)):
        current = max(current, min(1., p[i]*(len(p)-rank))); result[i] = current
    return result


def main():
    mode = 'second'
    scope = 't4-complete'
    model_names = ['Loudness_DSP', 'Apollo_T4']
    model_dirs = {'Loudness_DSP': OUT/'second-model/results', 'Apollo_T4': OUT/'second-model/apollo-t4-results'}
    phase = 'statistics-second-' + scope
    ctx = launch(phase, 'scripts/v15/validation_statistics_t4.py', parameters={'mode':mode,'scope':scope,'models':model_names,'bootstrap':10000,'seed':15007,'inherited_analysis':artifact('scripts/v15/validation_statistics.py'),'no_threshold_or_selection_change':True})
    guard = mutex('metric-statistics'); slot = mutex('heavy-cpu-slot-1')
    limits = threadpool_limits(limits=1)
    dest = OUT/phase; dest.mkdir()
    core = np.load(verified(read(OUT/'clap-v2/core-result.json')['embedding']), allow_pickle=False)
    ids = core['source_ids'].astype(str).tolist(); names = core['methods'].tolist()
    indices = np.load(OUT/'clap-v2/statistics/indices.npy', allow_pickle=False)
    assert np.array_equal(indices, np.random.default_rng(15007).integers(64,size=(10000,64)))
    manifest = read(V12/'pilot-cache-manifest.json')
    cache = np.load(verified(manifest['cache']), allow_pickle=False)
    rows = read(verified(manifest['rows'])); order = [next(i for i,r in enumerate(rows) if str(r['source_id'])==s) for s in ids]
    y = cache['y'][order]; rows = [rows[i] for i in order]
    summary = []
    if mode == 'f1':
        record0 = read(OUT/'clap-v2/f1/result.json')
        arrays = np.load(verified(record0['embeddings']), allow_pickle=False)
        assert arrays['source_ids'].astype(str).tolist() == ids
        root = Path('outputs/v5_panel_20261106T025157Z/b2')
        active = read(root/'active-run.json'); carry = read(Path(active['evidence'])/'b2-carry.json')
        mapping = {(r['run_id'],r['id']):r for r in carry['records']}
        for run, emb in zip(arrays['runs'], arrays['embeddings']):
            stop(); evaluator = GramFrechet(emb, core['embeddings'][:,-1])
            boot = np.array([evaluator(ix) for ix in indices]); low, high = ci(boot)
            old_emb = np.array([mapping[(str(run),r['id'])]['embedding'] for r in rows])
            old = GramFrechet(old_emb,cache['target'][order])(np.arange(64))
            summary.append({'method':str(run),'cpu_v2_fad':evaluator(np.arange(64)),'ci_low':low,'ci_high':high,'t4_v1_fad_flagged':old,'sources':64,'bootstrap':10000})
            with (dest/(str(run)+'-bootstrap.npy')).open('xb') as f: np.save(f,boot,allow_pickle=False)
            print('F1 statistics',len(summary),'/48',flush=True)
        cpu_rank = [r['method'] for r in sorted(summary,key=lambda r:r['cpu_v2_fad'])]
        t4_rank = [r['method'] for r in sorted(summary,key=lambda r:r['t4_v1_fad_flagged'])]
        details = {'cpu_rank':cpu_rank,'t4_flagged_rank':t4_rank,'ranking_changed':cpu_rank!=t4_rank,'configurations':len(summary),'selection_changed':False,'embedding_cpu_seconds':record0['cpu_s']}
    elif mode == 'band':
        assert read(OUT/'band-oracle/result.json')['sources'] == 64
        per_source = []
        for label in ['scalar_metric_oracle', 'K4', 'K8', 'K16']:
            if label == 'scalar_metric_oracle':
                values = np.max(y*DIR,axis=1)*DIR
            else:
                values = np.array([[read(OUT/'band-oracle'/(r['id']+'-'+label+'.json'))['metrics'][m] for m in METRICS] for r in rows])
            for i,s in enumerate(ids):
                per_source.append({'method':label,'source_id':s,**{m:float(values[i,j]) for j,m in enumerate(METRICS)}})
            for j,m in enumerate(METRICS):
                v = DIR[j]*values[:,j]; a = DIR[j]*y[:,0,j]; b = DIR[j]*y[:,4,j]
                for baseline in ['best_system_mean', 'per_source_best']:
                    if baseline == 'best_system_mean':
                        delta = v.mean()-max(a.mean(),b.mean())
                        boot = v[indices].mean(1)-np.maximum(a[indices].mean(1),b[indices].mean(1))
                    else:
                        d = v-np.maximum(a,b); delta = d.mean(); boot = d[indices].mean(1)
                    low,high = ci(boot)
                    summary.append({'method':label,'metric':m,'mean':float(values[:,j].mean()),'baseline':baseline,'favorable_headroom':float(delta),'ci_low':low,'ci_high':high,'sources':64,'label':'exploratory selection-biased validation; target-dependent oracle'})
        csvwrite(dest/'per-source.csv',per_source)
        details = {'K':[4,8,16],'P1_full':'unavailable_without_R2','scalar_oracle':'different target-dependent alpha per metric; not one joint method','test_scored':False}
    else:
        for model_name in model_names:
            assert read(model_dirs[model_name]/(model_name+'-complete.json'))['sources'] == 64
        systems = {name:y[:,j] for j,name in enumerate(names[:6])}
        selected = {r['source_id']:r for r in csv.DictReader((V12/'m4-per-source.csv').open()) if r['method']=='M3_selected_OOF'}
        systems['M3_selected_OOF'] = np.array([[float(selected[s][m]) for m in METRICS] for s in ids])
        fad = {r['method']:float(r['cpu_v2_fad']) for r in csv.DictReader((OUT/'clap-v2/statistics/summary.csv').open())}
        independent_checks = []
        for name in model_names:
            ep = np.load(verified(read(model_dirs[name]/(name+'-complete.json'))['embedding']),allow_pickle=False)
            assert ep['source_ids'].astype(str).tolist() == ids
            systems[name] = np.array([[read(model_dirs[name]/(name+'-'+r['id']+'.json'))['metrics'][m] for m in METRICS] for r in rows])
            evaluator = GramFrechet(ep['embeddings'],core['embeddings'][:,-1]); boot = np.array([evaluator(ix) for ix in indices])
            fad[name] = evaluator(np.arange(64)); low,high = ci(boot)
            summary.append({'method':name,'metric':'fad_clap_v2','mean':fad[name],'ci_low':low,'ci_high':high,'sources':64})
            subset = [ids.index(str(s)) for s in ep['independent_source_ids']]
            a = GramFrechet(ep['embeddings'][subset],core['embeddings'][subset,-1])(np.arange(len(subset)))
            b = GramFrechet(ep['independent'],core['embeddings'][subset,-1])(np.arange(len(subset)))
            independent_checks.append({'method':name,'sources':len(subset),'fad_difference':abs(a-b),'tolerance':1e-4,'pass':abs(a-b)<=1e-4})
            assert abs(a-b)<=1e-4
        for name,values in systems.items():
            for j,m in enumerate(METRICS):
                low,high = ci(values[indices,j].mean(1))
                summary.append({'method':name,'metric':m,'mean':float(values[:,j].mean()),'ci_low':low,'ci_high':high,'sources':64})
        tests,noop,front = [],[],[]
        for name in model_names:
            local_tests=[]
            for ref in ['Copy','SonicMaster']:
                delta = (systems[name]-systems[ref])*DIR
                for j,m in enumerate(METRICS):
                    d=delta[:,j]; low,high=ci(d[indices].mean(1)); p=float(wilcoxon(d,method='auto').pvalue) if np.any(d) else 1.
                    local_tests.append({'method':name,'reference':ref,'metric':m,'favorable_delta':float(d.mean()),'ci_low':low,'ci_high':high,'wilcoxon_p':p,'threshold':float(TH[j])})
            for r,p in zip(local_tests,holm([r['wilcoxon_p'] for r in local_tests])):
                r.update(holm_p=float(p),significant_practical=bool(r['favorable_delta']>r['threshold'] and r['ci_low']>0 and p<.05),holm_family='10 within model; descriptive validation')
            tests.extend(local_tests)
        for name in ['SonicMaster', *model_names, 'M3_selected_OOF']:
            for j,m in enumerate(METRICS):
                delta=DIR[j]*(systems['Copy'][:,j]-systems[name][:,j]); lo,hi=ci(delta[indices].mean(1))
                noop.append({'method':name,'metric':m,'copy_wins':int((delta>0).sum()),'model_wins':int((delta<0).sum()),'ties':int((delta==0).sum()),'copy_favorable_delta':float(delta.mean()),'ci_low':lo,'ci_high':hi,'sources':64})
        for j,m in enumerate(METRICS[:4]+['fad_clap_v2']):
            value={name:(DIR[j]*x[:,j].mean() if j<4 else -fad[name]) for name,x in systems.items()}
            for name in systems:
                pq=systems[name][:,4].mean()
                dom=[other for other in systems if value[other]>=value[name] and systems[other][:,4].mean()>=pq and (value[other]>value[name] or systems[other][:,4].mean()>pq)]
                front.append({'method':name,'metric':m,'reference_mean':float(value[name]/DIR[j] if j<4 else -value[name]),'pq_mean':float(pq),'nondominated':not dom,'dominated_by':'|'.join(dom),'scope':'raw observed mean frontier; not improvement claim'})
        csvwrite(dest/'comparisons.csv',tests);csvwrite(dest/'noop.csv',noop);csvwrite(dest/'pareto.csv',front)
        gates={}
        for name in model_names:
            gates[name]={}
            for ref in ['Copy','SonicMaster']:
                rr=[r for r in tests if r['method']==name and r['reference']==ref]
                gates[name][ref]=bool(all(r['favorable_delta']>=-r['threshold'] for r in rr) and any(r['significant_practical'] for r in rr if r['metric']!='pq') and next(r for r in rr if r['metric']=='pq')['significant_practical'])
        details={'models':model_names,'pending_models':[],'inference_device':{'Loudness_DSP':'CPU','Apollo_T4':'T4'},'metric_device':'CPU','cpu_apollo_pilot_included':False,'independent_fad_checks':independent_checks,'locked_improvement_gate_descriptive':gates,'new_model_selection_or_tuning':False,'scope':'same reused64 validation; no independent test; Holm family10 per model as v12; cross-model inferences not confirmatory'}
    csvwrite(dest/'summary.csv',summary)
    result={'utc':now(),'status':'complete','mode':mode,'sources':64,'bootstrap':10000,'seed':15007,'summary':artifact(dest/'summary.csv'),'details':details,'wall_s':time.monotonic()-ctx['start'],'cpu_s':time.process_time()-ctx['cpu_start'],'test_scored':False}
    put(dest/'result.json',result);record(ctx,'v15_'+phase.replace('-','_'),[dest/'result.json'],metrics=list(dest.glob('*.csv')))


if __name__ == '__main__':main()
