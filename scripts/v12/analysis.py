"""Locked pilot Pareto, source bootstrap, seed/ablation statistics and no-op analysis."""
from ablation import *
from scipy.stats import spearmanr,wilcoxon,rankdata
D=dict(zip(METRICS,DIR));THRESH=dict(zip(METRICS,TH));N=10000

def arr(path):
 rr=list(csv.DictReader(P(path).open()));return np.array([[float(r[m]) for m in METRICS] for r in rr])
def ci(a):return np.percentile(a,[2.5,97.5],axis=0)
def nested_boot(values,ix,seed):
 # values: seed x source x metric; bootstrap both axes, bounded memory.
 rng=np.random.default_rng(seed);bs=[]
 for start in range(0,N,100):
  ii=ix[start:start+100];si=rng.integers(len(values),size=(len(ii),len(values)))
  bs.append(values[si[:,:,None],ii[:,None,:]].mean((1,2)))
 return np.concatenate(bs)
def rbc(v):
 nz=v[v!=0]
 if not len(nz):return 0.
 r=rankdata(abs(nz));return float((r[nz>0].sum()-r[nz<0].sum())/r.sum())
def holm(p):
 order=np.argsort(p);out=np.zeros(len(p));last=0.
 for i,j in enumerate(order):last=max(last,min(1.,p[j]*(len(p)-i)));out[j]=last
 return out

def main():
 ctx=launch('M4_analysis','scripts/v12/analysis.py',3600);lock=(OUT/'.cpu-worker.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 rows,y,emb,target,tm,x,folds=load_cache();ab=read(OUT/'ablation-summary.json');best=read(OUT/'PILOT_SELECTION.json')['best'];ranks=composite(y,0);feasible=y[:,:,4]>=y[:,4,4,None]-.1;oracle=np.where(feasible,ranks,np.inf).argmin(1)
 selected=np.array([np.flatnonzero(ALPHA==float(r['alpha']))[0] for r in csv.DictReader(P(best['prediction']['path']).open())])
 systems=[('Copy',np.zeros(64,dtype=int)),('alpha_0.25',np.ones(64,dtype=int)),('alpha_0.5',np.full(64,2)),('alpha_0.75',np.full(64,3)),('SonicMaster',np.full(64,4)),('alpha_1.25',np.full(64,5)),('PQ_feasible_oracle',oracle),('M3_selected_OOF',selected)]
 ix=np.random.default_rng(SEED).integers(64,size=(N,64));means=[];per=[];fad_means={};fad_boots={}
 for name,pred in systems:
  stop();val=y[np.arange(64),pred];boot=val[ix].mean(1);bounds=ci(boot)
  for j,m in enumerate(METRICS):means.append({'method':name,'metric':m,'mean':float(val[:,j].mean()),'ci_low':float(bounds[0,j]),'ci_high':float(bounds[1,j])})
  g=GramFrechet(emb[np.arange(64),pred],target);point=g(np.arange(64));fb=np.array([g(k) for k in ix]);bounds=ci(fb);means.append({'method':name,'metric':'fad_clap','mean':point,'ci_low':float(bounds[0]),'ci_high':float(bounds[1])});fad_means[name]=point;fad_boots[name]=fb
  per += [dict(method=name,source_id=r['source_id'],group=r['group'],alpha=float(ALPHA[pred[i]]),**{m:float(val[i,j]) for j,m in enumerate(METRICS)}) for i,r in enumerate(rows)]
  print('M4 system',name,'complete',flush=True)
 csvfile(OUT/'m4-means.csv',means);csvfile(OUT/'m4-per-source.csv',per)
 mapping={name:{r['metric']:r['mean'] for r in means if r['method']==name} for name,_ in systems}
 frontier=[]
 for m,d in list(D.items())[:4]+[('fad_clap',-1)]:
  for name,v in mapping.items():
   dominated=[other for other,w in mapping.items() if d*w[m]>=d*v[m] and w['pq']>=v['pq'] and (d*w[m]>d*v[m] or w['pq']>v['pq'])]
   frontier.append({'reference_metric':m,'method':name,'reference_mean':v[m],'pq_mean':v['pq'],'nondominated':not dominated,'dominated_by':'|'.join(dominated),'scope':'raw observed pilot means, not significance or theoretical frontier'})
 csvfile(OUT/'pareto-frontiers.csv',frontier)
 noops=[]
 for j,m in enumerate(METRICS):
  delta=DIR[j]*(y[:,0,j]-y[:,4,j]);boot=delta[ix].mean(1);b=ci(boot);noops.append({'metric':m,'copy_minus_model_favorable':float(delta.mean()),'ci_low':float(b[0]),'ci_high':float(b[1]),'copy_win_count':int((delta>0).sum()),'n':64,'fraction_copy_better':float((delta>0).mean()),'practical_threshold':float(TH[j])})
 csvfile(OUT/'no-op.csv',noops)
 corr=[]
 for name,pred in systems:
  a=y[np.arange(64),pred];r=spearmanr(a).statistic
  for j,m in enumerate(METRICS):
   for k,m2 in enumerate(METRICS):corr.append({'method':name,'metric1':m,'metric2':m2,'spearman_raw':float(r[j,k])})
 csvfile(OUT/'metric-correlations.csv',corr)
 head=[];ov=y[np.arange(64),oracle];oboot=ov[ix].mean(1)
 for j,m in enumerate(METRICS):
  delta=DIR[j]*ov[:,j].mean()-max(DIR[j]*y[:,0,j].mean(),DIR[j]*y[:,4,j].mean());bs=DIR[j]*oboot[:,j]-np.maximum(DIR[j]*y[:,0,j][ix].mean(1),DIR[j]*y[:,4,j][ix].mean(1));b=ci(bs)
  worst=np.min(DIR[j]*y[:,:,j].mean(0));den=DIR[j]*tm[:,j].mean()-worst
  gap=None if m=='si_sdr' or abs(den)<1e-12 else float(DIR[j]*(tm[:,j].mean()-y[:,4,j].mean())/den)
  head.append({'metric':m,'headroom':float(delta),'ci_low':float(b[0]),'ci_high':float(b[1]),'threshold':float(TH[j]),'gap_to_target':gap,'practical_positive':bool(delta>TH[j] and b[0]>0),'target_note':'SI-SDR target self is infinite; no capped100 treated as exact'})
 fth=max(.01,.1*fad_means['SonicMaster']);fgap=fad_means['SonicMaster']/max(fad_means.values());fh=min(fad_means['Copy'],fad_means['SonicMaster'])-fad_means['PQ_feasible_oracle']
 fci=ci(np.minimum(fad_boots['Copy'],fad_boots['SonicMaster'])-fad_boots['PQ_feasible_oracle'])
 head.append({'metric':'fad_clap','headroom':fh,'ci_low':float(fci[0]),'ci_high':float(fci[1]),'threshold':fth,'gap_to_target':fgap,'practical_positive':bool(fh>fth and fci[0]>0),'target_note':'set-level paired source bootstrap, target self FAD zero'})
 csvfile(OUT/'pilot-headroom.csv',head)
 final=[r for r in ab['runs'] if r['variant']=='final'];a=np.stack([arr(r['prediction']['path']) for r in final]);source_mean=a.mean(0);final_boot=nested_boot(a,ix,SEED);stats=[]
 for name,jj in [('Copy',0),('SonicMaster',4)]:
  baseline=y[:,jj];delta=(source_mean-baseline)*DIR;boot=(final_boot-baseline[ix].mean(1))*DIR;bounds=ci(boot)
  for j,m in enumerate(METRICS):
   dv=delta[:,j];p=float(wilcoxon(dv,method='auto').pvalue) if np.any(dv) else 1.;rb=np.array([rbc(dv[k]) for k in ix]);rci=ci(rb)
   stats.append({'comparison':'M3_seed_mean_vs_'+name,'metric':m,'favorable_delta':float(dv.mean()),'ci_low':float(bounds[0,j]),'ci_high':float(bounds[1,j]),'wilcoxon_p':p,'rank_biserial':rbc(dv),'effect_ci_low':float(rci[0]),'effect_ci_high':float(rci[1]),'threshold':float(TH[j]),'n_sources':64,'n_seeds':10})
 for r,p in zip(stats,holm([r['wilcoxon_p'] for r in stats])):r['holm_p']=float(p);r['significant_practical']=bool(r['favorable_delta']>r['threshold'] and r['ci_low']>0 and p<.05)
 csvfile(OUT/'pilot-statistics.csv',stats)
 abstats=[]
 for label in sorted({r['variant'] for r in ab['runs']} - {'final'}):
  entries=[r for r in ab['runs'] if r['variant']==label];aa=np.stack([arr(r['prediction']['path']) for r in entries]);ref=a[:len(aa)];dd=(aa-ref)*DIR;bs=nested_boot(dd,ix,SEED);bounds=ci(bs)
  for j,m in enumerate(METRICS):
   v=float(dd[:,:,j].mean());abstats.append({'ablation':label,'metric':m,'favorable_delta_vs_final':v,'ci_low':float(bounds[0,j]),'ci_high':float(bounds[1,j]),'threshold':float(TH[j]),'seed_sd_delta':float(dd[:,:,j].mean(1).std(ddof=1)),'information':'above_practical_and_CI_excludes_zero' if abs(v)>TH[j] and bounds[0,j]*bounds[1,j]>0 else 'within_noise_or_practical_threshold'})
 csvfile(OUT/'ablation-effects.csv',abstats)
 point_success=all(all(r['favorable_delta']>=-r['threshold'] for r in stats if r['comparison']==c) and any(r['significant_practical'] and r['metric']!='pq' for r in stats if r['comparison']==c) and any(r['significant_practical'] and r['metric']=='pq' for r in stats if r['comparison']==c) for c in ['M3_seed_mean_vs_Copy','M3_seed_mean_vs_SonicMaster'])
 summary={'utc':now(),'scope':'PILOT ONLY, validation selection bias; not held-out','bootstrap_sources':N,'seed':SEED,'final_seeds':10,'sources':64,'statistics_family_size':10,'pareto_success_pilot_criterion':point_success,'heldout_success':'NA: R2 blocked, no test read or FROZEN_SELECTION','gate_P1_full':'NA: R2 blocked; band PQ absent','headroom':head,'final_seed_metric_sd':{m:float(a.mean(1)[:,j].std(ddof=1)) for j,m in enumerate(METRICS)},'unrun':['R2','R3','R4','P1-full329','band oracle4/8/16withPQ','heldout83'],'interpretation':'COHORT_DIAGNOSTIC is descriptive, not a causal explanation. PQ predictor is not human listening.','wall_s':time.monotonic()-ctx['start'],'cpu_s':time.process_time()-ctx['cpu_start'],'t4_hours':0}
 put(OUT/'analysis-summary.json',summary);files=[OUT/p for p in ['m4-means.csv','m4-per-source.csv','pareto-frontiers.csv','no-op.csv','metric-correlations.csv','pilot-headroom.csv','pilot-statistics.csv','ablation-effects.csv','analysis-summary.json']];record(ctx,'m4_analysis',{'bootstrap':N,'seed':SEED,'holm_family':10,'no_test':True},files,parent='v12_ablation_summary');print('M4 COMPLETE',json.dumps(summary),flush=True)
if __name__=='__main__':main()
