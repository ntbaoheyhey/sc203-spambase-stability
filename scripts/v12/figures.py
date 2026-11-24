"""Regenerate pilot figures/tables from registry-backed CSVs; local listening pack."""
from ablation import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.signal import welch
FIG=OUT/'figures';plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
def csvread(p):return list(csv.DictReader(P(p).open()))
def main():
 ctx=launch('P6_figures','scripts/v12/figures.py',900);lock=(OUT/'.cpu-worker.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 FIG.mkdir();known={a['path']:a['sha256'] for line in REG.read_text().splitlines() for a in json.loads(line)['artifacts']+json.loads(line)['metrics']}
 sources=['m4-means.csv','m4-per-source.csv','pareto-frontiers.csv','no-op.csv','metric-correlations.csv','pilot-headroom.csv','pilot-statistics.csv','ablation-effects.csv','importance-summary.json']
 for f in sources:assert sha(OUT/f)==known[str(OUT/f)]
 curves=csvread(OUT/'m4-means.csv');front=csvread(OUT/'pareto-frontiers.csv');per=csvread(OUT/'m4-per-source.csv');manifest=[]
 def save(name,fig,data):
  p=FIG/(name+'.csv');csvfile(p,data);png=FIG/(name+'.png');fig.savefig(png,dpi=160,bbox_inches='tight');plt.close(fig);manifest.append({'name':name,'image':artifact(png),'source':artifact(p)})
 methods=['Copy','alpha_0.25','alpha_0.5','alpha_0.75','SonicMaster','alpha_1.25'];mm=METRICS+['fad_clap'];dirs=list(DIR)+[-1]
 fig,axes=plt.subplots(2,3,figsize=(12,6.5),constrained_layout=True)
 for ax,m,d in zip(axes.flat,mm,dirs):
  rr=[next(r for r in curves if r['method']==name and r['metric']==m) for name in methods];ax.plot(ALPHA,[float(r['mean']) for r in rr],'o-',color='#286b7c');ax.fill_between(ALPHA,[float(r['ci_low']) for r in rr],[float(r['ci_high']) for r in rr],alpha=.16);ax.set(title=m+(' (higher better)' if d==1 else ' (lower better)'),xlabel='alpha');ax.grid(alpha=.15)
 fig.suptitle('F1 | 64-source validation pilot: source bootstrap 95% intervals');save('F1_blend',fig,[r for r in curves if r['method'] in methods])
 colors={'Copy':'#777777','SonicMaster':'#ce7c32','M3_selected_OOF':'#167553','PQ_feasible_oracle':'#7953a1'}
 fig,axes=plt.subplots(2,2,figsize=(12,8),constrained_layout=True)
 for ax,m in zip(axes.flat,METRICS[:4]):
  rr=[r for r in front if r['reference_metric']==m]
  for r in rr:
   ax.scatter(float(r['reference_mean']),float(r['pq_mean']),s=65 if r['method'] in colors else 25,color=colors.get(r['method'],'#9aafc1'),marker='D' if r['nondominated']=='True' else 'o',label=r['method'].replace('_',' '))
  ax.set(xlabel=m+(' -> better' if DIRECTION(m)>0 else ' <- better'),ylabel='PQ (higher better)',title=m+' x PQ');ax.grid(alpha=.2)
 axes[0,0].legend(fontsize=7,loc='best');fig.suptitle('F2 | Observed pilot Pareto points; diamonds = nondominated means');save('F2_pareto',fig,front)
 fig,ax=plt.subplots(figsize=(7,4),constrained_layout=True)
 for r in [r for r in front if r['reference_metric']=='fad_clap']:
  ax.scatter(float(r['reference_mean']),float(r['pq_mean']),color=colors.get(r['method'],'#9aafc1'));ax.annotate(r['method'].replace('_',' '),(float(r['reference_mean']),float(r['pq_mean'])),fontsize=7,xytext=(4,3),textcoords='offset points')
 ax.set(xlabel='FAD-CLAP (lower better)',ylabel='PQ',title='F2b | Set-level FAD; no per-source FAD');save('F2b_fad',fig,[r for r in front if r['reference_metric']=='fad_clap'])
 pred=[r for r in per if r['method']=='M3_selected_OOF'];fig,ax=plt.subplots(figsize=(7,3.5),constrained_layout=True)
 for group in sorted({r['group'] for r in pred}):ax.hist([float(r['alpha']) for r in pred if r['group']==group],bins=np.arange(-.125,1.5,.25),alpha=.6,label=group)
 ax.set(xlabel='Selected alpha after hard PQ mask',ylabel='Sources',title='F3 | Selected ARM-G; predictor family/CLAP inactive');ax.legend();save('F3_alpha',fig,pred)
 imp=read(OUT/'importance-summary.json');idata=[]
 for r in imp['results']+imp['reused_sonicmaster']:
  for k,v in r['fanova'].items():idata.append({'scope':r['scope'],'metric':r['metric'],'parameter':k,'fanova':v,'ci_low':r['fanova_ci95'][k][0],'ci_high':r['fanova_ci95'][k][1],'ped_anova':r['ped_anova'][k],'range':r['range'],'threshold':r['threshold'],'rho':r['rank_spearman'],'cv_r2':r['surrogate_cv_r2_mean']})
 fig,axes=plt.subplots(2,2,figsize=(13,8),constrained_layout=True)
 for ax,(scope,m) in zip(axes.flat,[('M3','mel_ssim'),('M3','pq'),('SonicMaster','mel_ssim'),('SonicMaster','pq')]):
  rr=sorted([r for r in idata if r['scope']==scope and r['metric']==m],key=lambda r:r['fanova']);yy=range(len(rr));ax.barh(yy,[r['fanova'] for r in rr],color='#3c7193',label='fANOVA');ax.scatter([r['ped_anova'] for r in rr],yy,color='#ce7c32',marker='D',label='PED-ANOVA')
  for j,r in enumerate(rr):ax.plot([r['ci_low'],r['ci_high']],[j,j],color='black',lw=.8)
  ax.set_yticks(list(yy),[r['parameter'] for r in rr]);ax.set_xlim(0,1);ax.set_title(scope+' / '+m);ax.legend(fontsize=8)
 fig.suptitle('F4 | 200 trial bootstrap intervals; inactive factors confound interpretation');save('F4_importance',fig,idata)
 cr=csvread(OUT/'metric-correlations.csv');rr=[r for r in cr if r['method']=='SonicMaster'];mat=np.array([[float(next(r['spearman_raw'] for r in rr if r['metric1']==a and r['metric2']==b)) for b in METRICS] for a in METRICS]);fig,ax=plt.subplots(figsize=(6,5),constrained_layout=True);im=ax.imshow(mat,vmin=-1,vmax=1,cmap='RdBu_r');ax.set_xticks(range(5),METRICS,rotation=30,ha='right');ax.set_yticks(range(5),METRICS)
 for i in range(5):
  for j in range(5):ax.text(j,i,f'{mat[i,j]:.2f}',ha='center',va='center',fontsize=9)
 fig.colorbar(im,ax=ax);ax.set_title('F5 | Pilot raw-score Spearman; FAD not defined per source');save('F5_correlations',fig,rr)
 rows,y,emb,target,tm,x,folds=load_cache();by={r['source_id']:r for r in rows};alpha={r['source_id']:float(r['alpha']) for r in pred};known.update(read(OUT/'pilot-inputs.json')['files']);oldspec=csvread(V11/'figures/F6_spectra.csv');chosen=list(dict.fromkeys(r['source_id'] for r in oldspec));spectra=[]
 def wave(sid):
  key=by[sid]['id'];ip=B1/'audio'/key/'input.flac';bp=B1/'baseline'/key/'audio.npy';assert sha(ip)==known[str(ip)] and sha(bp)==known[str(bp)];inp=sf.read(ip,dtype='float32',always_2d=True)[0].T[:,:1320960];base=np.load(bp,allow_pickle=False);return inp,base,inp+np.float32(alpha[sid])*(base-inp)
 fig,axes=plt.subplots(1,3,figsize=(13,3.5),constrained_layout=True)
 for ax,sid in zip(axes,chosen):
  for name,w in zip(['Copy','Model','M3'],wave(sid)):
   freq,power=welch(w.mean(0),44100,nperseg=2048);db=10*np.log10(power+1e-12);ax.semilogx(freq[1:],db[1:],label=name,lw=.9);spectra.extend({'source_id':sid,'method':name,'hz':float(f),'db':float(v)} for f,v in zip(freq,db))
  ax.set(title=by[sid]['group']+' / '+sid,xlabel='Hz',ylim=(-120,-20));ax.legend(fontsize=8)
 axes[0].set_ylabel('PSD dB/Hz');fig.suptitle('F6 | Same three diagnostic sources as v11; descriptive examples');save('F6_spectra',fig,spectra)
 csvfile(FIG/'T1_reproduction.csv',[{'stage':s,'status':'NA','reason':'H9 metadata403 and wholeR2 account quota gate, not a measured scientific mismatch'} for s in ['R2','F','R3','R4','heldout83']]);csvfile(FIG/'T2_pilot.csv',curves);csvfile(FIG/'T3_ablation.csv',csvread(OUT/'ablation-effects.csv'));csvfile(FIG/'T4_importance.csv',idata)
 costs=[]
 for p in ['pilot-complete.json','ablation-summary.json','importance-summary.json','analysis-summary.json']:
  r=read(OUT/p);costs.append({'phase':p,'wall_s':r['wall_s'],'cpu_s':r['cpu_s'],'t4_hours':0,'rtf':'NA: frozen inference and PQ cache reused'})
 csvfile(FIG/'T5_cost.csv',costs)
 # Same 24 source IDs as old local pilot pack; no outcome-dependent reselection.
 prior=csvread(V11/'listening/private_key.csv');ids=list(dict.fromkeys(r['source_id'] for r in prior));assert len(ids)==24
 audio=OUT/'listening/audio';audio.mkdir(parents=True);keyrows=[];blank=[]
 for i,sid in enumerate(ids):
  stop();inp,base,m3=wave(sid);pair=[('M3',m3),('Model',base)];coin=int(hashlib.sha256((sid+'v12-listening').encode()).hexdigest(),16)%2
  for letter,(name,w) in zip('AB',pair[::1 if coin else -1]):
   path=audio/f'pair_{i+1:02}_{letter}.wav';sf.write(path,w.T,44100,subtype='FLOAT');keyrows.append({'pair':i+1,'label':letter,'method':name,'source_id':sid,'path':str(path),'sha256':sha(path)})
  blank.append({'pair':i+1,'quality_A':'','quality_B':'','fidelity_A':'','fidelity_B':'','preference':'','notes':''})
 csvfile(OUT/'listening/private_key.csv',keyrows);csvfile(OUT/'listening/blank_scores.csv',blank);put(OUT/'listening/manifest.json',{'n_pairs':24,'n_audio':48,'prior_source_ids':artifact(V11/'listening/private_key.csv'),'audio':[{'path':r['path'],'sha256':r['sha256']} for r in keyrows],'selection':'same old pilot diagnostic sources; biased extremes, not confirmatory listening sample','calibration':'not calibrated; raw float audio, local QA only','sent':False,'human_scores_collected':False})
 tables=[artifact(p) for p in sorted(FIG.glob('T*.csv'))];put(OUT/'figures-manifest.json',{'figures':manifest,'tables':tables,'inputs':[artifact(OUT/f) for f in sources],'listening':artifact(OUT/'listening/manifest.json'),'scope':'pilot64 only'})
 assets=[OUT/'figures-manifest.json',OUT/'listening/manifest.json',OUT/'listening/private_key.csv',OUT/'listening/blank_scores.csv']+list(FIG.glob('*'));record(ctx,'figures',{'figures':len(manifest),'local_listening_pairs':24,'source_registry_checked':True},assets,kind='figure',parent='v12_m4_analysis');put(OUT/'figures-complete.json',{'utc':now(),'wall_s':time.monotonic()-ctx['start'],'cpu_s':time.process_time()-ctx['cpu_start'],'t4_hours':0});print('FIGURES COMPLETE',len(manifest),flush=True)
def DIRECTION(m):return DIR[METRICS.index(m)]
if __name__=='__main__':main()
