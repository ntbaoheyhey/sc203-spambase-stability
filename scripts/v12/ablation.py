"""Seed stability and applicable preregistered ablations on the pilot cache."""
from pilot import *

def load_cache():
 m=read(OUT/'pilot-cache-manifest.json')
 for k in ['cache','rows','inputs']:assert sha(m[k]['path'])==m[k]['sha256']
 z=np.load(m['cache']['path'],allow_pickle=False)
 return read(m['rows']['path']),z['y'],z['emb'],z['target'],z['tm'],{k:z[k] for k in ['spec-stats','+CLAP','+prompt']},z['folds']

def main():
 ctx=launch('M3_ablation','scripts/v12/ablation.py',1800);lock=(OUT/'.cpu-worker.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 rows,y,emb,target,tm,x,folds=load_cache();selection=read(OUT/'PILOT_SELECTION.json');best=selection['best']['search'];allruns=[];na=[]
 is_c=best['variant']=='C'
 specs=[('final',True,10),('no_clap',is_c and best['features']=='+CLAP',5),('no_prompt',is_c and best['features']=='+prompt',5),('no_diff',is_c,5),('K1',False,5),('no_pq',True,5),('no_smoothing',False,5),('mel_only',True,5),('input_only',is_c,5),('random_alpha',True,5)]
 for label,active,n in specs:
  if not active:na.append({'ablation':label,'status':'NA','reason':'factor inactive in locked scalar pilot selected configuration; no fabricated effect'});continue
  for seed in range(SEED,SEED+n):
   stop();tc=dict(ctx,start=time.monotonic(),cpu_start=time.process_time());pred,params=fit_cv(rows,y,x,folds,best,seed,None if label=='final' else label);path=OUT/f'ablation-{label}-{seed}.csv';save_prediction(path,rows,y,folds,pred);metric=metrics_for(y,emb,target,pred)
   row={'variant':label,'seed':seed,'metrics':metric,'prediction':artifact(path),'training_losses':params['training_losses']};allruns.append(row);rp=OUT/f'ablation-{label}-{seed}.json';put(rp,row);record(tc,f'ablation_{label}_{seed}',params,[rp],[path],kind='ablation',seed=seed,parent='v12_pilot_hpo_summary')
   print(label,seed,'complete',flush=True)
 result={'utc':now(),'runs':allruns,'not_applicable':na,'scope':'five fixed validation folds, selection bias retained; no test scoring','n_source':64,'seed_count_final':10,'seed_count_per_applicable_ablation':5,'wall_s':time.monotonic()-ctx['start'],'cpu_s':time.process_time()-ctx['cpu_start'],'t4_hours':0}
 put(OUT/'ablation-summary.json',result);record(ctx,'ablation_summary',{'final_seed_count':10,'ablation_seed_count':5},[OUT/'ablation-summary.json'],parent='v12_pilot_hpo_summary')
if __name__=='__main__':main()
