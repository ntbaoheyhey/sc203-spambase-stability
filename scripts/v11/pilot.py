"""Preregistered reduced ARM pilot. No network, inference, or held-out scoring."""
import io, math, sys, time, warnings
import numpy as np
import optuna
import soundfile as sf
from scipy.stats import rankdata, spearmanr
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler
from common import *
from sonic_panel.metrics import frechet_distance
from sonic_panel.v7b_analysis import GramFrechet
METRICS=['mel_ssim','mr_stft','lsd','si_sdr','pq']
DIR=np.array([1,-1,-1,1,1]);TH=np.array([.02,.05,.5,1,.10]);ALPHA=np.array([0,.25,.5,.75,1,1.25])
def snap(values,alpha_max):return np.abs(np.asarray(values)[:,None]-ALPHA[ALPHA<=alpha_max]).argmin(axis=1)
def composite(y,weight):
    ranks=np.mean([rankdata(-DIR[m]*y[:,:,m],axis=1,method='average')-1 for m in range(3)],axis=0)/5
    return ranks+weight*np.maximum(0,y[:,4,4,None]-y[:,:,4]-.10)/.10
def features(audio):
    x=np.asarray(audio).mean(axis=0)[::4].astype(float);rms=np.sqrt(np.mean(x*x));peak=np.max(np.abs(x));power=np.abs(np.fft.rfft(x))**2;freq=np.fft.rfftfreq(len(x),4/44100);den=power.sum()+1e-12
    return [rms,peak,peak/(rms+1e-12),np.mean(x[:-1]*x[1:]<0),float(power@freq/den),*[float(power[(freq>=lo)&(freq<hi)].sum()/den) for lo,hi in [(0,200),(200,1000),(1000,4000),(4000,5513)]]]
def load_data():
    spec=read(V7/'blend-a1/spec.json');verification=read(V7/'blend-verification.json');ev=V7/'blend-a1/download'/V7/'blend-a1/result'
    assert verification['status']=='verified' and sha(ev/'summary.json')==verification['summary_sha256']
    rows=spec['rows'];assert len(rows)==64
    foldmap={r['source_id']:r['fold'] for r in read(OUT/'split-final.json')['pilot_folds']}
    forbidden={r['source_id'] for r in read(OUT/'split-final.json')['rows'] if r['v11_split']=='quarantine_consumed'}
    assert not forbidden & {r['source_id'] for r in rows}
    y=[];emb=[];targets=[];target_metric=[];xs=[];xc=[];hashes={};wavechecks=[]
    attrs=sorted({a for r in rows for a in r['specifics']}|{r['group'] for r in rows})
    sample=set(np.random.default_rng(SEED).choice(384,size=20,replace=False).tolist())
    for i,r in enumerate(rows):
        check_stop();key=r['id'];yy=[];ee=[]
        for j,a in enumerate(ALPHA):
            role='alpha_'+str(int(a) if a in (0,1) else a)
            # Historical role names preserve Python integer endpoints.
            path=ev/role/(key+'.json');ep=ev/role/(key+'.npy')
            rel=str(path.relative_to(ev));assert sha(path)==verification['files'][rel]
            receipt=read(path);assert sha(ep)==receipt['embedding_sha256']
            yy.append([receipt['metrics'][m] for m in METRICS]);ee.append(np.load(ep,allow_pickle=False));hashes[str(path)]=sha(path);hashes[str(ep)]=sha(ep)
        y.append(yy);emb.append(ee)
        inp_path=B1/'audio'/key/'input.flac';base_path=B1/'baseline'/key/'audio.npy'
        inp=sf.read(inp_path,dtype='float32',always_2d=True)[0].T[:,:1320960];base=np.load(base_path,allow_pickle=False)
        a=features(inp);b=features(base);xs.append(a+b+(np.array(b)-a).tolist());xc.append(np.load(B1/'metrics/input'/(key+'.npy'),allow_pickle=False))
        hashes[str(inp_path)]=sha(inp_path);hashes[str(base_path)]=sha(base_path)
        tr=B1/'metrics/target'/(key+'.json');tp=B1/'metrics/target'/(key+'.npy');tm=read(tr)['metrics'];target_metric.append([100 if tm[m] is None or not np.isfinite(tm[m]) else tm[m] for m in METRICS]);targets.append(np.load(tp,allow_pickle=False));hashes[str(tr)]=sha(tr);hashes[str(tp)]=sha(tp)
        for j in range(6):
            if i*6+j in sample:
                # Independent linear form, float32 expression must preserve the locked recipe.
                wave=inp+np.float32(ALPHA[j])*(base-inp);buf=io.BytesIO();np.save(buf,wave,allow_pickle=False)
                expected=read(ev/('alpha_'+str(int(ALPHA[j]) if ALPHA[j] in (0,1) else ALPHA[j]))/(key+'.json'))['audio_npy_sha256']
                actual=hashlib.sha256(buf.getvalue()).hexdigest();wavechecks.append({'id':key,'alpha':float(ALPHA[j]),'sha256':actual,'matches':actual==expected});assert actual==expected
    put(OUT/'pilot-inputs.json',{'files':hashes,'verification':artifact(V7/'blend-verification.json'),'n_sources':64,'waveform_checks':wavechecks,'fraction':20/384,'folds':{r['source_id']:foldmap[r['source_id']] for r in rows},'feature_definitions':'9 stats for input, output, output-input; mono downsample4; FFT full prefix; raw 512 CLAP input; group/specifics onehot','prompt_vocabulary':attrs,'versions':versions(),'test_read':False})
    prompt=np.array([[float(a in r['specifics'] or a==r['group']) for a in attrs] for r in rows])
    return rows,np.array(y),np.array(emb),np.array(targets),np.array(target_metric),{'spec-stats':np.array(xs),'+CLAP':np.c_[xs,xc],'+prompt':np.c_[xs,prompt]},np.array([foldmap[r['source_id']] for r in rows])
def p1(ctx,rows,y,emb,target,tm):
    rng=np.random.default_rng(SEED);ix=rng.integers(64,size=(10000,64));records=[];means=[]
    oracle=composite(y,1).argmin(axis=1)
    roles=[('alpha_'+str(a),np.full(64,j)) for j,a in enumerate(ALPHA)]+[('joint_oracle',oracle)]
    for name,choice in roles:
        check_stop();values=y[np.arange(64),choice];e=emb[np.arange(64),choice];fad=GramFrechet(e,target);point=fad(np.arange(64));boot=np.array([fad(k) for k in ix]);err=abs(point-frechet_distance(e,target));assert err<=1e-7
        for m,metric in enumerate(METRICS):
            v=values[:,m];ci=np.percentile(v[ix].mean(1),[2.5,97.5]);means.append(dict(method=name,metric=metric,mean=float(v.mean()),ci_low=float(ci[0]),ci_high=float(ci[1])))
        means.append(dict(method=name,metric='fad_clap',mean=point,ci_low=float(np.percentile(boot,2.5)),ci_high=float(np.percentile(boot,97.5))))
        for i,r in enumerate(rows):records.append(dict(source_id=r['source_id'],id=r['id'],method=name,alpha=float(ALPHA[choice[i]]),**{m:float(values[i,j]) for j,m in enumerate(METRICS)}))
        print('P1',name,'complete',flush=True)
    head=[];wins=[]
    for m,metric in enumerate(METRICS):
        best=max(float(DIR[m]*y[:,0,m].mean()),float(DIR[m]*y[:,4,m].mean()));delta=DIR[m]*y[np.arange(64),oracle,m].mean()-best
        boot=DIR[m]*y[np.arange(64),oracle,m][ix].mean(1)-np.maximum(DIR[m]*y[:,0,m][ix].mean(1),DIR[m]*y[:,4,m][ix].mean(1));ci=np.percentile(boot,[2.5,97.5]);worst=min(float(DIR[m]*y[:,j,m].mean()) for j in range(6));den=DIR[m]*tm[:,m].mean()-worst;gap=(DIR[m]*(tm[:,m].mean()-y[:,4,m].mean())/den) if abs(den)>1e-12 else None
        own=np.max(DIR[m]*y[:,:,m],axis=1).mean()-best
        row=dict(metric=metric,headroom=float(delta),ci_low=float(ci[0]),ci_high=float(ci[1]),own_metric_oracle_headroom=float(own),gap_to_target=float(gap) if gap is not None else None,threshold=float(TH[m]),pass_practical=bool(delta>TH[m] and ci[0]>0));head.append(row)
        if m<3 and row['pass_practical']:wins.append(metric)
    pq_delta=float((y[np.arange(64),oracle,4]-y[:,4,4]).mean());gate=len(wins)>=2 and pq_delta>=-.10
    independent=[]
    for row in means[::5]:
        if row['metric']=='fad_clap':continue
        vals=[r[row['metric']] for r in records if r['method']==row['method']];scalar=math.fsum(vals)/len(vals);error=abs(row['mean']-scalar);assert error<=1e-10;independent.append({'method':row['method'],'metric':row['metric'],'error':error})
    csvfile(OUT/'pilot-per-source.csv',records);csvfile(OUT/'pilot-curves.csv',means);csvfile(OUT/'pilot-headroom.csv',head)
    put(OUT/'pilot-p1.json',{'gate_pilot':'PASS' if gate else 'FAIL','full_gate':'NA: R2 not run','direction':'ARM' if gate else 'P-B','wins':wins,'oracle_pq_delta':pq_delta,'n_sources':64,'bootstrap':10000,'seed':SEED,'independent_mean_checks':independent,'paired_count':35,'scope':'exploratory validation pilot, six cached alpha levels; no band oracle','fad_per_source':'NA by definition','headroom':head})
    record(ctx,'pilot_p1','stat',{'bootstrap':10000,'seed':SEED,'alphas':ALPHA.tolist(),'cache_only':True,'versions':versions()},[OUT/'pilot-inputs.json',OUT/'pilot-p1.json'],[OUT/'pilot-per-source.csv',OUT/'pilot-curves.csv',OUT/'pilot-headroom.csv'])
def p2(ctx,rows,y,emb,target,x,folds):
    optuna.logging.set_verbosity(optuna.logging.WARNING);study=optuna.create_study(direction='minimize',sampler=optuna.samplers.TPESampler(seed=SEED,n_startup_trials=10));results=[]
    ranks=composite(y,0)
    def objective(trial):
        check_stop();start=time.monotonic();cpu=time.process_time()
        search={'variant':trial.suggest_categorical('variant',['G','C']),'family':trial.suggest_categorical('family',['GBM','MLP']),'features':trial.suggest_categorical('features',['spec-stats','+CLAP','+prompt']),'lambda':trial.suggest_categorical('lambda',[0,.5,1,2]),'alpha_max':trial.suggest_categorical('alpha_max',[1,1.25]),'leaves':trial.suggest_categorical('leaves',[7,15,31]),'lr_gbm':trial.suggest_categorical('lr_gbm',[.01,.05,.1]),'l2':trial.suggest_categorical('l2',[0,.1,1]),'hidden':trial.suggest_categorical('hidden',['16','32','32,16']),'lr_mlp':trial.suggest_categorical('lr_mlp',[.001,.01]),'reg_mlp':trial.suggest_categorical('reg_mlp',[.0001,.01,1])}
        predictions=np.zeros(64,dtype=int);loss=composite(y,search['lambda']);allowed=ALPHA<=search['alpha_max'];defaults=[];warn=[];fold_receipts=[]
        for fold in range(5):
            train=np.flatnonzero(folds!=fold);val=np.flatnonzero(folds==fold);assert not set(train)&set(val)
            oracle=np.where(allowed,loss,np.inf).argmin(1)
            if search['variant']=='G':predictions[val]=np.argmin(np.where(allowed,loss[train].mean(0),np.inf));defaults.append({'model':'constant','fit':'training composite mean argmin'})
            else:
                xx=x[search['features']]
                if search['family']=='GBM':
                    model=HistGradientBoostingRegressor(max_iter=100,max_leaf_nodes=search['leaves'],learning_rate=search['lr_gbm'],l2_regularization=search['l2'],random_state=SEED);xt,xv=xx[train],xx[val]
                else:
                    model=MLPRegressor(hidden_layer_sizes=tuple(map(int,search['hidden'].split(','))),alpha=search['reg_mlp'],learning_rate_init=search['lr_mlp'],max_iter=200,early_stopping=False,batch_size=min(32,len(train)),random_state=SEED);scaler=StandardScaler();xt=scaler.fit_transform(xx[train]);xv=scaler.transform(xx[val])
                defaults.append(model.get_params())
                with warnings.catch_warnings(record=True) as ws:
                    warnings.simplefilter('always');model.fit(xt,ALPHA[oracle[train]]);warn.extend(str(w.message) for w in ws)
                predictions[val]=snap(model.predict(xv),search['alpha_max'])
                if search['family']=='MLP':assert sum(w.size for w in model.coefs_)+sum(w.size for w in model.intercepts_)<=100000
            fold_receipts.append({'fold':fold,'train':[rows[i]['source_id'] for i in train],'validation':[rows[i]['source_id'] for i in val]})
        yy=y[np.arange(64),predictions];pq=float(yy[:,4].mean()-y[:,4,4].mean());value=float(ranks[np.arange(64),predictions].mean()+max(0,-pq-.1)/.1)
        metric={m:float(yy[:,j].mean()) for j,m in enumerate(METRICS)};metric['fad_clap']=GramFrechet(emb[np.arange(64),predictions],target)(np.arange(64))
        path=OUT/f'pilot-trial-{trial.number:03}.csv';csvfile(path,[dict(source_id=r['source_id'],fold=int(folds[i]),alpha=float(ALPHA[predictions[i]]),**{m:float(yy[i,j]) for j,m in enumerate(METRICS)}) for i,r in enumerate(rows)])
        params={'search':search,'estimator_defaults':defaults,'folds':fold_receipts,'seed':SEED,'versions':versions(),'metric_recipe':artifact('docs/v5/PREREG_v5.md'),'inference':{'segment_seconds':30,'overlap':None,'padding':None,'steps':10,'guidance':1,'solver':'Euler','prompt':'original','note':'cached frozen outputs; no inference launch'},'mix':{'domain':'waveform scalar equivalent linear STFT','alphas':ALPHA.tolist(),'bands':1,'smoothing':False},'warnings':warn}
        row={'number':trial.number,'search':search,'objective':value,'pq_delta':pq,'metrics':metric,'prediction':artifact(path),'status':'COMPLETE'};results.append(row);put(OUT/f'pilot-trial-{trial.number:03}.json',row)
        record(ctx,f'pilot_trial_{trial.number:03}','hpo_trial',params,[OUT/f'pilot-trial-{trial.number:03}.json'],[path],parent='pilot_p1',wall_s=time.monotonic()-start,cpu_s=time.process_time()-cpu)
        print('P2 trial',trial.number,'objective',round(value,6),'PQ delta',round(pq,6),flush=True);return value
    study.optimize(objective,n_trials=40,timeout=4*3600,n_jobs=1)
    feasible=[r for r in results if r['pq_delta']>=-.10];best=min(feasible,key=lambda r:(r['objective'],r['number'])) if feasible else None
    put(OUT/'pilot-hpo.json',{'n_trials':len(results),'best':best,'trials':results,'heldout_scored':False,'warning':'selected on pooled validation OOF; not independent evidence of improvement','prereg':artifact('docs/v11/PREREG_v11.md')})
    record(ctx,'pilot_hpo_summary','stat',{'requested_trials':40,'actual_trials':len(results),'selection':'validation OOF only'},[OUT/'pilot-hpo.json'],parent='pilot_p1')
if __name__=='__main__':
    ctx=launch('pilot',P(__file__).relative_to(P.cwd()) if P(__file__).is_absolute() else P(__file__),7200);catalog(ctx)
    try:
        rows,y,emb,target,tm,x,folds=load_data();p1(ctx,rows,y,emb,target,tm);p2(ctx,rows,y,emb,target,x,folds)
        put(OUT/'pilot-complete.json',{'utc':now(),'wall_s':time.monotonic()-ctx['start'],'cpu_s':time.process_time()-ctx['cpu_start'],'t4_hours':0,'script':artifact('scripts/v11/pilot.py')});status('pilot_complete','idle','P4 importance')
    except Exception as exc:
        put(OUT/'pilot-blocker.json',{'utc':now(),'exception':type(exc).__name__,'reason':str(exc).replace(str(P.cwd()),'[worktree]'),'retry':False});status('pilot_blocked','idle','inspect blocker; do not replay');raise
