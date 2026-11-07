"""CPU importance on completed pilot trials and existing SonicMaster sweep."""
import itertools,math,time,warnings
import numpy as np
import optuna
from optuna.importance import FanovaImportanceEvaluator,PedAnovaImportanceEvaluator
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import KFold,cross_val_score
from sklearn.preprocessing import OneHotEncoder
from scipy.stats import spearmanr
from common import *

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
 ctx=launch('importance','scripts/v11/importance.py',7200);optuna.logging.set_verbosity(optuna.logging.ERROR);warnings.filterwarnings('ignore',category=optuna.exceptions.ExperimentalWarning)
 try:
  h=read(OUT/'pilot-hpo.json');assert h['n_trials']==40
  pilot=[{'config':r['search'],'metrics':dict(r['metrics'],objective=r['objective'])} for r in h['trials']]
  old=read(V5/'b2/analysis/run-metrics.json');summary=read(V5/'b2/analysis/summary.json');spec=read(V5/'b2/sweep-spec.json');sm=[{'config':r['config'],'metrics':summary['selection']['baseline_repeat_mean'] if r['config']==spec['baseline_config'] else r['metrics']} for r in old if not r['repeat']];assert len(sm)==48
  inputs=OUT/'importance-inputs.json';put(inputs,{'pilot':artifact(OUT/'pilot-hpo.json'),'old_table':artifact(V5/'b2/analysis/run-metrics.json'),'old_summary':artifact(V5/'b2/analysis/summary.json'),'new_inference':False})
  th={'mel_ssim':.02,'mr_stft':.05,'lsd':.5,'si_sdr':1,'pq':.1,'fad_clap':summary['selection']['practical_thresholds']['fad_clap']}
  results=analyze(ctx,'ARM',pilot,list(th)+['objective'],th)+analyze(ctx,'SonicMaster',sm,list(th),th)
  put(OUT/'importance-summary.json',{'results':results,'inputs':artifact(inputs),'wall_s':time.monotonic()-ctx['start'],'cpu_s':time.process_time()-ctx['cpu_start'],'t4_hours':0});status('P4_complete','idle','P6 figures and independent audit')
 except Exception as e:
  put(OUT/'importance-blocker.json',{'utc':now(),'exception':type(e).__name__,'reason':str(e).replace(str(P.cwd()),'[worktree]'),'retry':False});status('P4_blocked','idle','record blocker, independent P6/P7');raise
