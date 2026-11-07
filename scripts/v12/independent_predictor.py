"""Independent labels, fold orchestration and explicit tree/MLP inference audit.
No imports from the pilot implementation; no selection, HPO or held-out scoring.
"""
from continuation_common import *
import numpy as np,csv,math,warnings
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler

def main():
 ctx=begin('predictor_independent','scripts/v12/independent_predictor.py',120);lock=guard()
 cache_manifest=read(OUT/'pilot-cache-manifest.json')
 for name in ['cache','rows','inputs']:
  a=cache_manifest[name];assert sha(a['path'])==a['sha256']
 cache=np.load(OUT/'pilot-cache.npz',allow_pickle=False);rows=read(OUT/'pilot-rows.json');folds=cache['folds'];y=cache['y'];alpha=np.asarray([0,.25,.5,.75,1,1.25]);h=read(OUT/'pilot-hpo.json');ab=read(OUT/'ablation-summary.json')
 # Scalar average-tie rank implementation, independently of scipy.rankdata.
 def ranks_for(ablation):
  rr=np.zeros((64,6));indices=[0] if ablation=='mel_only' else [0,1,2]
  for i in range(64):
   for m in indices:
    signed=[(-1 if m==0 else 1)*float(z) for z in y[i,:,m]]
    for j,v in enumerate(signed):rr[i,j]+=(sum(z<v for z in signed)+.5*(sum(z==v for z in signed)-1))/5/len(indices)
  return rr
 def manual_mlp(model,xx):
  z=xx
  for i,(w,b) in enumerate(zip(model.coefs_,model.intercepts_)):
   z=z@w+b
   if i<len(model.coefs_)-1:z=np.maximum(z,0)
  return z.reshape(-1)
 def manual_gbm(model,xx):
  output=np.full(len(xx),float(model._baseline_prediction[0,0]))
  for group in model._predictors:
   nodes=group[0].nodes
   for i,x in enumerate(xx):
    k=0
    while not nodes[k]['is_leaf']:
     n=nodes[k];value=x[int(n['feature_idx'])]
     left=bool(n['missing_go_to_left']) if np.isnan(value) else value<=n['num_threshold']
     k=int(n['left'] if left else n['right'])
    output[i]+=nodes[k]['value']
  return output
 rng=np.random.default_rng(11203);chosen=set(rng.choice(150,8,replace=False).tolist())
 # Add coverage without selecting by score: first two records for each active family.
 for variant,family in [('G',None),('C','GBM'),('C','MLP')]:
  chosen.update(r['number'] for r in [z for z in h['trials'] if z['search']['variant']==variant and (family is None or z['search']['family']==family)][:2])
 jobs=[{'run':'trial_'+str(i),'search':h['trials'][i]['search'],'seed':11203,'ablation':None,'expected':h['trials'][i]} for i in sorted(chosen)]
 jobs += [{'run':r['variant']+'_'+str(r['seed']),'search':h['best']['search'],'seed':r['seed'],'ablation':None if r['variant']=='final' else r['variant'],'expected':r} for r in ab['runs']]
 put(CONT/'predictor-audit-plan.json',{'utc':now(),'pilot_trial_numbers':sorted(chosen),'trial_fraction':len(chosen)/150,'ablation_runs':25,'sampling':'seed11203 random8 plus first2 per G/C-GBM/C-MLP; independent of metric values','tolerance_prediction_index':'exact','tolerance_mean':1e-10,'same_estimator_fit_library':True,'independent_parts':['rank and label creation','fold orchestration','explicit MLP matrix/activation forward','explicit GBM leaf traversal','scalar PQ mask projection'],'heldout':False})
 results=[];paramrows=[json.loads(l) for l in REG.read_text().splitlines()]
 for job in jobs:
  stop();search=job['search'];abl=job['ablation'];ranks=ranks_for(abl);mask=abl!='no_pq';labels=[]
  for i in range(64):
   choices=[j for j,a in enumerate(alpha) if a<=search['alpha_max'] and (not mask or y[i,j,4]>=y[i,4,4]-.10)]
   labels.append(min(choices,key=lambda j:(ranks[i,j],j)))
  output=np.zeros(64,dtype=int);forward_err=0;losses=[]
  for fold in range(5):
   train=[i for i in range(64) if int(folds[i])!=fold];val=[i for i in range(64) if int(folds[i])==fold];assert not set(train)&set(val)
   target=alpha[np.asarray(labels)[train]];features=cache[search['features']]
   if abl in ['no_clap','no_prompt']:features=cache['spec-stats']
   if abl=='no_diff':features=np.concatenate([features[:,:18],features[:,27:]],axis=1)
   if abl=='input_only':features=features[:,:9]
   if abl=='random_alpha':raw=np.random.default_rng(job['seed']+fold).choice(target,size=len(val),replace=True)
   elif search['variant']=='G':
    means=[math.fsum(float(ranks[i,j]) for i in train)/len(train) for j in range(6)]
    selected=min((j for j,a in enumerate(alpha) if a<=search['alpha_max']),key=lambda j:(means[j],j));raw=np.full(len(val),alpha[selected])
   else:
    xt=features[train];xv=features[val]
    if search['family']=='GBM':
     model=HistGradientBoostingRegressor(max_iter=100,max_leaf_nodes=search['leaves'],learning_rate=search['lr_gbm'],l2_regularization=search['l2'],random_state=job['seed']);fn=manual_gbm
    else:
     scaler=StandardScaler().fit(xt);xt=scaler.transform(xt);xv=scaler.transform(xv)
     model=MLPRegressor(hidden_layer_sizes=tuple(int(x) for x in search['hidden'].split(',')),alpha=search['reg_mlp'],learning_rate_init=search['lr_mlp'],max_iter=200,early_stopping=False,batch_size=min(32,len(train)),random_state=job['seed']);fn=manual_mlp
    with warnings.catch_warnings():warnings.simplefilter('ignore');model.fit(xt,target)
    raw=fn(model,xv);forward_err=max(forward_err,float(np.max(np.abs(raw-model.predict(xv)))))
    losses.append({'fold':fold,'before':float(np.mean((target-target.mean())**2)),'after':float(np.mean((target-fn(model,xt))**2))})
   for i,pred in zip(val,raw):
    choices=[j for j,a in enumerate(alpha) if a<=search['alpha_max'] and (not mask or y[i,j,4]>=y[i,4,4]-.10)]
    output[i]=min(choices,key=lambda j:(abs(float(alpha[j])-float(pred)),j))
  expected=job['expected'];p=P(expected['prediction']['path']);assert sha(p)==expected['prediction']['sha256']
  table=list(csv.DictReader(p.open()));mismatch=[i for i in range(64) if table[i]['source_id']!=rows[i]['source_id'] or float(table[i]['alpha'])!=alpha[output[i]]]
  means={m:math.fsum(float(y[i,output[i],j]) for i in range(64))/64 for j,m in enumerate(['mel_ssim','mr_stft','lsd','si_sdr','pq'])}
  errors={m:abs(v-expected['metrics'][m]) for m,v in means.items()}
  result={'run':job['run'],'expected':artifact(p),'prediction_mismatches':mismatch,'means_abs_error':errors,'explicit_forward_max_error':forward_err,'train_losses':losses}
  results.append(result);put(CONT/('predictor-check-'+job['run']+'.json'),result)
  print(job['run'],'matched',64-len(mismatch),'/64','mean_max',max(errors.values()),flush=True)
  if mismatch or max(errors.values())>1e-10 or forward_err>1e-10:
   put(CONT/'predictor-audit-blocker.json',{'utc':now(),'action':'stop independent predictor branch; do not correct original outputs','result':result});raise RuntimeError('P13 independent predictor mismatch')
 report={'utc':now(),'status':'PASS_with_estimator_fit_limit','runs':len(results),'trial_fraction':len(chosen)/150,'ablation_fraction':1,'predictions_checked':len(results)*64,'mean_values_checked':len(results)*5,'max_mean_error':max(max(r['means_abs_error'].values()) for r in results),'max_explicit_forward_error':max(r['explicit_forward_max_error'] for r in results),'results':results,'limit':'Estimator training uses the same pinned scikit-learn library, with independent orchestration and explicit inference. This is not an independently implemented training solver.','wall_s':time.monotonic()-ctx['start'],'cpu_s':time.process_time()-ctx['cpu_start']}
 put(CONT/'predictor-audit.json',report);record(ctx,'continuation_predictor_audit',{'scope':'independent labels/folds/projection and explicit inference; same sklearn fitting library','new_selection':False,'heldout':False},[CONT/'predictor-audit.json',CONT/'predictor-audit-plan.json'],parent='v12_pilot_hpo_summary');print('DONE',report['status'])
if __name__=='__main__':
 logged('predictor_independent')
 try:main()
 except Exception:traceback.print_exc();raise SystemExit(1)
