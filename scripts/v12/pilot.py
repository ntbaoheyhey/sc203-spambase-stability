"""Preregistered hard-PQ ARM pilot, append-only; five fixed validation folds."""
from common import *
from data import *
import optuna,warnings,fcntl
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler
from sonic_panel.v7b_analysis import GramFrechet

def project(pred,y,alpha_max,mask=True):
 allowed=np.broadcast_to(ALPHA<=alpha_max,y.shape[:2]).copy()
 if mask:allowed &= y[:,:,4]>=y[:,4,4,None]-.10
 assert allowed.any(1).all()
 return np.where(allowed,np.abs(ALPHA[None,:]-np.asarray(pred)[:,None]),np.inf).argmin(1)

def fit_cv(rows,y,x,folds,search,seed=SEED,ablation=None):
 ranks=composite(y,0)
 if ablation=='mel_only':ranks=(rankdata(-y[:,:,0],axis=1)-1)/5
 mask=ablation!='no_pq'
 allowed=np.broadcast_to(ALPHA<=search['alpha_max'],y.shape[:2]).copy()
 if mask:allowed &= y[:,:,4]>=y[:,4,4,None]-.10
 labels=np.where(allowed,ranks,np.inf).argmin(1)
 pred=np.zeros(len(rows),dtype=int);defaults=[];fold_receipts=[];warn=[];losses=[]
 for fold in range(5):
  stop();tr=np.flatnonzero(folds!=fold);va=np.flatnonzero(folds==fold)
  target=ALPHA[labels[tr]];xx=x[search['features']]
  if ablation=='no_clap' or ablation=='no_prompt':xx=x['spec-stats']
  if ablation=='no_diff':xx=np.c_[xx[:,:18],xx[:,27:]]
  if ablation=='input_only':xx=xx[:,:9]
  if ablation=='random_alpha':
   rng=np.random.default_rng(seed+fold);raw=rng.choice(target,size=len(va),replace=True);defaults.append({'model':'training_label_empirical_random','seed':seed+fold})
  elif search['variant']=='G':
   j=np.where(ALPHA<=search['alpha_max'],ranks[tr].mean(0),np.inf).argmin();raw=np.full(len(va),ALPHA[j]);defaults.append({'model':'training_mean_rank_constant','alpha':float(ALPHA[j])})
  else:
   if search['family']=='GBM':
    model=HistGradientBoostingRegressor(max_iter=100,max_leaf_nodes=search['leaves'],learning_rate=search['lr_gbm'],l2_regularization=search['l2'],random_state=seed);xt,xv=xx[tr],xx[va]
   else:
    model=MLPRegressor(hidden_layer_sizes=tuple(map(int,search['hidden'].split(','))),alpha=search['reg_mlp'],learning_rate_init=search['lr_mlp'],max_iter=200,early_stopping=False,batch_size=min(32,len(tr)),random_state=seed);scaler=StandardScaler();xt=scaler.fit_transform(xx[tr]);xv=scaler.transform(xx[va])
   defaults.append(model.get_params())
   with warnings.catch_warnings(record=True) as ws:
    warnings.simplefilter('always');model.fit(xt,target);warn.extend(str(w.message) for w in ws)
   raw=model.predict(xv)
   losses.append({'fold':fold,'before_constant_mean_mse':float(np.mean((target-target.mean())**2)),'after_training_mse':float(np.mean((target-model.predict(xt))**2)),'reported_loss_curve':getattr(model,'loss_curve_',None)})
   if search['family']=='MLP':assert sum(w.size for w in model.coefs_)+sum(w.size for w in model.intercepts_)<=100000
  pred[va]=project(raw,y[va],search['alpha_max'],mask)
  fold_receipts.append({'fold':fold,'train':[rows[i]['source_id'] for i in tr],'validation':[rows[i]['source_id'] for i in va]})
 return pred,{'search':search,'estimator_defaults':defaults,'folds':fold_receipts,'training_losses':losses,'warnings':warn,'seed':seed,'ablation':ablation,'mix':{'alpha_grid':ALPHA.tolist(),'bands':1,'smoothing':False,'sample_rate':44100,'samples':1320960,'channels':2,'dtype':'float32','recipe':'input+alpha*(model-input)'},'inference':{'source':'cached v7b blend outputs','steps':10,'guidance':1,'solver':'Euler','prompt':'original','no_inference_launch':True,'PQ_mask_cost':'candidate Audiobox PQ required, cached for this pilot'},'scaling':'StandardScaler training fold only for MLP','versions':versions()}

def save_prediction(path,rows,y,folds,pred):
 yy=y[np.arange(len(rows)),pred]
 csvfile(path,[dict(source_id=r['source_id'],fold=int(folds[i]),alpha=float(ALPHA[pred[i]]),**{m:float(yy[i,j]) for j,m in enumerate(METRICS)}) for i,r in enumerate(rows)])
 return yy

def metrics_for(y,emb,target,pred):
 yy=y[np.arange(len(y)),pred];metric={m:float(yy[:,j].mean()) for j,m in enumerate(METRICS)};metric['fad_clap']=GramFrechet(emb[np.arange(len(y)),pred],target)(np.arange(len(y)))
 return metric

def main():
 ctx=launch('M3_pilot','scripts/v12/pilot.py',3600);lock=(OUT/'.cpu-worker.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 assert read(OUT/'remote-H9.json')['http_status']==403
 rows,y,emb,target,tm,x,folds=load_data()
 cache=OUT/'pilot-cache.npz';np.savez_compressed(cache,y=y,emb=emb,target=target,tm=tm,folds=folds,**x)
 put(OUT/'pilot-rows.json',rows);put(OUT/'pilot-cache-manifest.json',{'cache':artifact(cache),'rows':artifact(OUT/'pilot-rows.json'),'inputs':artifact(OUT/'pilot-inputs.json'),'loader':artifact('scripts/v12/data.py'),'n_sources':64,'scope':'old validation only','heldout_read':False})
 record(ctx,'pilot_inputs',{'scope':'existing64 validation only','loader':artifact('scripts/v12/data.py')},[OUT/'pilot-cache-manifest.json',OUT/'pilot-inputs.json',cache,OUT/'pilot-rows.json'])
 optuna.logging.set_verbosity(optuna.logging.WARNING);study=optuna.create_study(direction='minimize',sampler=optuna.samplers.TPESampler(seed=SEED,n_startup_trials=10));results=[];ranks=composite(y,0)
 def objective(trial):
  stop();tc=dict(ctx,start=time.monotonic(),cpu_start=time.process_time())
  search={'variant':trial.suggest_categorical('variant',['G','C']),'family':trial.suggest_categorical('family',['GBM','MLP']),'features':trial.suggest_categorical('features',['spec-stats','+CLAP','+prompt']),'alpha_max':trial.suggest_categorical('alpha_max',[1,1.25]),'leaves':trial.suggest_categorical('leaves',[7,15,31]),'lr_gbm':trial.suggest_categorical('lr_gbm',[.01,.05,.1]),'l2':trial.suggest_categorical('l2',[0,.1,1]),'hidden':trial.suggest_categorical('hidden',['16','32','32,16']),'lr_mlp':trial.suggest_categorical('lr_mlp',[.001,.01]),'reg_mlp':trial.suggest_categorical('reg_mlp',[.0001,.01,1])}
  try:
   pred,params=fit_cv(rows,y,x,folds,search);path=OUT/f'pilot-trial-{trial.number:03}.csv';yy=save_prediction(path,rows,y,folds,pred)
   pq=float((yy[:,4]-y[:,4,4]).mean());assert pq>=-.10-1e-12
   value=float(ranks[np.arange(64),pred].mean());metric=metrics_for(y,emb,target,pred)
   row={'number':trial.number,'search':search,'objective':value,'pq_delta':pq,'metrics':metric,'prediction':artifact(path),'status':'COMPLETE'};results.append(row);put(OUT/f'pilot-trial-{trial.number:03}.json',row)
   record(tc,f'pilot_trial_{trial.number:03}',params,[OUT/f'pilot-trial-{trial.number:03}.json'],[path],kind='hpo_trial',parent='v12_pilot_inputs')
   print('trial',trial.number,'objective',round(value,6),'PQdelta',round(pq,6),flush=True);return value
  except Exception as e:
   record(tc,f'pilot_trial_{trial.number:03}_failed',{'search':search,'estimator_defaults':[],'error_type':type(e).__name__},kind='hpo_trial',status='failed',parent='v12_pilot_inputs');raise
 study.optimize(objective,n_trials=150,timeout=max(1,3600-(time.monotonic()-ctx['start'])),n_jobs=1)
 best=min(results,key=lambda r:(r['objective'],r['number']))
 ref_improves=[m for j,m in enumerate(METRICS[:4]) if DIR[j]*(best['metrics'][m]-y[:,4,j].mean())>0]
 selection={'utc':now(),'best':best,'n_trials':len(results),'prereg':artifact('docs/v12/PREREG_v12.md'),'gate_pilot':'PASS' if ref_improves and best['pq_delta']>=-.10 else 'FAIL','reference_improves':ref_improves,'selection':'pooled5foldOOF ref rank; PQ hard mask; tie lowest trial index','heldout_scored':False,'warning':'pilot selection on same OOF, not independent confirmation'}
 put(OUT/'PILOT_SELECTION.json',selection);put(OUT/'pilot-hpo.json',{'n_trials':len(results),'trials':results,'best':best,'heldout_scored':False});record(ctx,'pilot_hpo_summary',{'requested_trials':150,'actual_trials':len(results)},[OUT/'PILOT_SELECTION.json',OUT/'pilot-hpo.json'],parent='v12_pilot_inputs')
 put(OUT/'pilot-complete.json',{'utc':now(),'wall_s':time.monotonic()-ctx['start'],'cpu_s':time.process_time()-ctx['cpu_start'],'t4_hours':0,'gate_pilot':selection['gate_pilot'],'new_gpu':0});print('PILOT COMPLETE',json.dumps(selection),flush=True)
if __name__=='__main__':main()
