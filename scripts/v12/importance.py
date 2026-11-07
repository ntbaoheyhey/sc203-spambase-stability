"""CPU importance on completed pilot trials and existing SonicMaster sweep."""
import itertools,math,time,warnings
import numpy as np
import optuna
from optuna.importance import FanovaImportanceEvaluator,PedAnovaImportanceEvaluator
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import KFold,cross_val_score
from sklearn.preprocessing import OneHotEncoder
from scipy.stats import spearmanr
from data import *
from common import record as v12record
check_stop=stop
def record(ctx,rid,kind,parameters,artifacts=(),metrics=(),parent=None):
 return v12record(ctx,rid,parameters,artifacts,metrics,kind=kind,parent='v12_pilot_hpo_summary')

def study_of(rows,metric,levels):
 study=optuna.create_study(direction='maximize' if metric in ('mel_ssim','si_sdr','pq') else 'minimize')
 ds={k:optuna.distributions.CategoricalDistribution(v) for k,v in levels.items()};values=np.array([r['metrics'][metric] for r in rows]);span=np.ptp(values);scaled=(values-values.min())/span if span else values
 for r,v in zip(rows,scaled):study.add_trial(optuna.trial.create_trial(params=r['config'],distributions=ds,value=float(v)))
 return study

def fan(rows,metric,levels):
 if np.ptp([r['metrics'][metric] for r in rows])==0:return {k:0. for k in levels},None
 e=FanovaImportanceEvaluator(n_trees=128,max_depth=16,seed=SEED)
 d=optuna.importance.get_param_importances(study_of(rows,metric,levels),evaluator=e)
 return {k:d.get(k,0.) for k in levels},e

def analyze(ctx,label,rows,metrics,thresholds):
 keys=sorted(rows[0]['config']);levels={k:sorted(set(r['config'][k] for r in rows),key=lambda x:str(x)) for k in keys}
 encoder=OneHotEncoder(categories=[levels[k] for k in keys],sparse_output=False);raw=np.array([[r['config'][k] for k in keys] for r in rows],dtype=object);x=encoder.fit_transform(raw)
 reports=[]
 for mi,metric in enumerate(metrics):
  check_stop();st=time.monotonic();values=np.array([r['metrics'][metric] for r in rows]);f,e=fan(rows,metric,levels)
  p=optuna.importance.get_param_importances(study_of(rows,metric,levels),evaluator=PedAnovaImportanceEvaluator(baseline_quantile=.25)) if np.ptp(values)>0 else {}
  ped={k:p.get(k,0.) for k in keys};rep=[];path=OUT/f'importance-{label}-{metric}-bootstrap.jsonl'
  with path.open('x') as stream:
   for b in range(200):
    check_stop();ix=np.random.default_rng(SEED+mi*1000+b).integers(len(rows),size=len(rows));sample=[rows[i] for i in ix];imp,_=fan(sample,metric,levels);rep.append(imp);stream.write(json.dumps({'index':b,'indices':ix.tolist(),'fanova':imp})+'\n')
    if (b+1)%50==0:stream.flush();print(label,metric,b+1,'/200',flush=True)
  model=RandomForestRegressor(n_estimators=128,max_depth=16,random_state=SEED,n_jobs=1);scaled=(values-values.min())/np.ptp(values) if np.ptp(values)>0 else values
  scores=cross_val_score(model,x,scaled,cv=KFold(5,shuffle=True,random_state=SEED),scoring='r2',n_jobs=1);model.fit(x,scaled)
  interactions=[]
  if e is not None:
   active=[k for k in keys if len(levels[k])>1];engine=e._evaluator
   for a,b in itertools.combinations(range(len(active)),2):
    cols=np.r_[engine._column_to_encoded_columns[a],engine._column_to_encoded_columns[b]];contrib=[]
    for ti,tree in enumerate(engine._trees):
     if tree.variance>0:contrib.append(max(0.,tree.get_marginal_variance(cols)-engine._variances[a][ti]-engine._variances[b][ti])/tree.variance)
    interactions.append({'pair':[active[a],active[b]],'mean_fraction':float(np.mean(contrib)) if contrib else 0.})
  top=sorted(keys,key=lambda k:(-f[k],k))[:2];marginal=[]
  for key in top:
   j=keys.index(key)
   for level in levels[key]:
    alt=raw.copy();alt[:,j]=level;v=model.predict(encoder.transform(alt))*np.ptp(values)+values.min();marginal.append({'parameter':key,'level':level,'mean':float(v.mean())})
  rho=spearmanr([f[k] for k in keys],[ped[k] for k in keys]).statistic
  report={'metric':metric,'scope':label,'n':len(rows),'range':float(np.ptp(values)),'min':float(values.min()),'max':float(values.max()),'threshold':thresholds.get(metric),'range_exceeds_practical':None if thresholds.get(metric) is None else bool(np.ptp(values)>thresholds[metric]),'fanova':f,'ped_anova':ped,'rank_spearman':float(rho) if np.isfinite(rho) else None,'fanova_ci95':{k:np.percentile([r[k] for r in rep],[2.5,97.5]).tolist() for k in keys},'bootstrap':200,'surrogate_cv_r2':scores.tolist(),'surrogate_cv_r2_mean':float(scores.mean()),'top3_interactions':sorted(interactions,key=lambda r:-r['mean_fraction'])[:3],'marginal_top2':marginal,'conditional_caveat':'ARM G has inactive family/features params; mixed conditional trial design, not causal importance','wall_s':time.monotonic()-st}
  reports.append(report);out=OUT/f'importance-{label}-{metric}.json';put(out,report);record(ctx,f'importance_{label}_{metric}','stat',{'trees':128,'depth':16,'bootstrap':200,'seed':SEED,'levels':levels,'ped_quantile':.25,'versions':versions()},[path,out],parent='pilot_hpo_summary')
 return reports


if __name__=='__main__':
 ctx=launch('M3_importance','scripts/v12/importance.py',7200)
 import fcntl
 lock=(OUT/'.cpu-worker.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 optuna.logging.set_verbosity(optuna.logging.ERROR);warnings.filterwarnings('ignore',category=optuna.exceptions.ExperimentalWarning)
 h=read(OUT/'pilot-hpo.json');assert h['n_trials']==150
 rows=[{'config':r['search'],'metrics':dict(r['metrics'],objective=r['objective'])} for r in h['trials']]
 old=read(V11/'importance-summary.json');oldsm=[r for r in old['results'] if r['scope']=='SonicMaster']
 th={'mel_ssim':.02,'mr_stft':.05,'lsd':.5,'si_sdr':1,'pq':.1,'fad_clap':max(.01,.1*float(h['best']['metrics']['fad_clap']))}
 # FAD practical threshold is frozen v5 baseline threshold, not selected M3.
 th['fad_clap']=read(V5/'b2/analysis/summary.json')['selection']['practical_thresholds']['fad_clap']
 results=analyze(ctx,'M3',rows,list(th)+['objective'],th)
 put(OUT/'importance-summary.json',{'results':results,'reused_sonicmaster':oldsm,'reused_source':artifact(V11/'importance-summary.json'),'new_sonicmaster_inference':False,'wall_s':time.monotonic()-ctx['start'],'cpu_s':time.process_time()-ctx['cpu_start'],'t4_hours':0})
 v12record(ctx,'importance_summary',{'bootstrap':200,'trees':128,'metrics':list(th)+['objective'],'no_new_inference':True},[OUT/'importance-summary.json'],parent='v12_pilot_hpo_summary')
 print('IMPORTANCE COMPLETE',flush=True)
