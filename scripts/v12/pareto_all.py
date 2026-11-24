"""Descriptive frontier of every same-cohort pilot trial and ablation; no selection changes."""
from common import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ctx=launch('M4_all_systems','scripts/v12/pareto_all.py',60)
metrics=['mel_ssim','mr_stft','lsd','si_sdr','fad_clap'];directions=[1,-1,-1,1,-1];means=list(csv.DictReader((OUT/'m4-means.csv').open()));systems=[]
for name in dict.fromkeys(r['method'] for r in means):systems.append({'system':name,'type':'cache_or_selected','metrics':{r['metric']:float(r['mean']) for r in means if r['method']==name}})
for r in read(OUT/'pilot-hpo.json')['trials']:systems.append({'system':f"trial_{r['number']:03}",'type':'M3_'+r['search']['variant'],'metrics':r['metrics']})
for r in read(OUT/'ablation-summary.json')['runs']:systems.append({'system':r['variant']+'_'+str(r['seed']),'type':'ablation_'+r['variant'],'metrics':r['metrics']})
rows=[]
for m,d in zip(metrics,directions):
 for r in systems:
  x=r['metrics'][m];q=r['metrics']['pq'];dom=[s['system'] for s in systems if d*s['metrics'][m]>=d*x and s['metrics']['pq']>=q and (d*s['metrics'][m]>d*x or s['metrics']['pq']>q)]
  rows.append({'system':r['system'],'type':r['type'],'metric':m,'reference_mean':x,'pq_mean':q,'nondominated':not dom,'dominated_by':'|'.join(dom)})
csvfile(OUT/'pareto-all-systems.csv',rows);fig,axes=plt.subplots(2,3,figsize=(13,7.5),constrained_layout=True)
for ax,m,d in zip(axes.flat,metrics,directions):
 rr=[r for r in rows if r['metric']==m]
 for kind,color in [('M3_G','#53896a'),('M3_C','#6f8ead')]:
  sub=[r for r in rr if r['type']==kind];ax.scatter([r['reference_mean'] for r in sub],[r['pq_mean'] for r in sub],s=14,alpha=.45,color=color,label=kind)
 sub=[r for r in rr if r['type'].startswith('ablation_')];ax.scatter([r['reference_mean'] for r in sub],[r['pq_mean'] for r in sub],s=18,alpha=.5,color='#b696b4',label='all seed/ablation runs')
 for name,color in [('Copy','#555555'),('SonicMaster','#ce7c32'),('PQ_feasible_oracle','#7953a1'),('M3_selected_OOF','#126847')]:
  r=next(r for r in rr if r['system']==name);ax.scatter(r['reference_mean'],r['pq_mean'],s=60,marker='X',color=color,label=name)
 nd=sorted(set((r['reference_mean'],r['pq_mean']) for r in rr if r['nondominated']));ax.plot([z[0] for z in nd],[z[1] for z in nd],':',color='#333333',lw=1);ax.set(xlabel=m+(' -> better' if d>0 else ' <- better'),ylabel='PQ');ax.grid(alpha=.2)
axes[1,2].axis('off');handles,labels=axes[0,0].get_legend_handles_labels();axes[1,2].legend(handles,labels,loc='center',fontsize=9)
fig.suptitle('F7 | All 150 trials and 25 seed/ablation runs on the same 64 pilot sources\nObserved means only; no new selection, testing or inference')
path=OUT/'figures/F7_all_systems.png';fig.savefig(path,dpi=160,bbox_inches='tight');plt.close(fig)
report={'utc':now(),'systems':len(systems),'trials':150,'seed_ablation_runs':25,'source_count':64,'unique_frontier_points':{m:len(set((r['reference_mean'],r['pq_mean']) for r in rows if r['metric']==m and r['nondominated'])) for m in metrics},'source':artifact(OUT/'pareto-all-systems.csv'),'image':artifact(path),'selection_unchanged':artifact(OUT/'PILOT_SELECTION.json'),'limits':'Distinct runs are not independent samples. Historical48 inference configurations used for importance are not silently pooled without same-source alignment. No test or causal claim.'}
put(OUT/'pareto-all-systems.json',report);record(ctx,'pareto_all_systems',{'scope':'same-cohort existing outputs only','selection_changed':False},[OUT/'pareto-all-systems.json',OUT/'pareto-all-systems.csv',path],parent='v12_m4_analysis');print(json.dumps({k:report[k] for k in ['systems','unique_frontier_points']}))
