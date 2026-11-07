"""Generate v11 figures/tables and a local blinded listening pack from hashed registry data."""
import sys,csv,math,collections,itertools,time
sys.path.insert(0,'scripts/v11')
from common import *
import numpy as np
import soundfile as sf
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import spearmanr
from scipy.signal import welch
from sonic_panel.v7b_analysis import GramFrechet
from sonic_panel.metrics import frechet_distance
METRICS=['mel_ssim','mr_stft','lsd','si_sdr','pq','fad_clap'];D={'mel_ssim':1,'mr_stft':-1,'lsd':-1,'si_sdr':1,'pq':1,'fad_clap':-1}
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
FIG=OUT/'figures'
def loadcsv(p):return list(csv.DictReader(P(p).open()))
def checked(p,known):
 assert str(p) in known and sha(p)==known[str(p)],str(p)
 return p

def main():
 ctx=launch('figures','tools/make_figures_v11.py',3600);FIG.mkdir(exist_ok=True)
 known={a['path']:a['sha256'] for line in REG.read_text().splitlines() for a in read_line(line)['artifacts']+read_line(line)['metrics']}
 def j(p):return read(checked(p,known))
 curves=loadcsv(checked(OUT/'pilot-curves.csv',known));per=loadcsv(checked(OUT/'pilot-per-source.csv',known));hpo=j(OUT/'pilot-hpo.json');best=hpo['best'];pred=loadcsv(checked(P(best['prediction']['path']),known));inputs=j(OUT/'pilot-inputs.json');known.update(inputs['files'])
 rows=read(V7/'blend-a1/spec.json')['rows'];ids=[r['source_id'] for r in rows];by={r['source_id']:r for r in rows};prediction={r['source_id']:r for r in pred};baseline={r['source_id']:r for r in per if r['method']=='alpha_1.0'};copy={r['source_id']:r for r in per if r['method']=='alpha_0.0'}
 manifest=[]
 def savefig(name,fig,data):
  data_path=FIG/(name+'.csv');csvfile(data_path,data);path=FIG/(name+'.png');fig.savefig(path,dpi=150,bbox_inches='tight');plt.close(fig);manifest.append({'name':name,'image':artifact(path),'source':artifact(data_path)})
 fig,axes=plt.subplots(2,3,figsize=(12,6),constrained_layout=True)
 alpha_curves=[r for r in curves if r['method'].startswith('alpha_')]
 for ax,m in zip(axes.flat,METRICS):
  rr=sorted((r for r in alpha_curves if r['metric']==m),key=lambda r:float(r['method'][6:]));a=[float(r['method'][6:]) for r in rr];v=[float(r['mean']) for r in rr];ax.plot(a,v,'o-',color='#166777');ax.fill_between(a,[float(r['ci_low']) for r in rr],[float(r['ci_high']) for r in rr],alpha=.16);ax.set_title(m+(' ↑' if D[m]>0 else ' ↓'));ax.set_xlabel('alpha');ax.grid(alpha=.2)
 fig.suptitle('F1 · Pilot validation, 64 sources · 95% source bootstrap CI');savefig('F1_blend',fig,alpha_curves)
 data=[]
 for m in METRICS:
  for method,source in [('Copy','alpha_0.0'),('SonicMaster','alpha_1.0'),('Oracle (target-dependent)','joint_oracle')]:
   rr=next(r for r in curves if r['metric']==m and r['method']==source);data.append({'method':method,'metric':m,'mean':float(rr['mean'])})
  data.append({'method':'ARM selected OOF','metric':m,'mean':best['metrics'][m]})
 fig,axes=plt.subplots(2,3,figsize=(12,7),constrained_layout=True)
 for ax,m in zip(axes.flat,METRICS):
  rr=[r for r in data if r['metric']==m];ax.bar(range(4),[r['mean'] for r in rr],color=['#8b8b8b','#406a99','#c99c4c','#418675']);ax.set_xticks(range(4),['Copy','Model','Oracle','ARM'],rotation=20);ax.set_title(m+(' ↑' if D[m]>0 else ' ↓'))
 fig.suptitle('F2 · Validation pilot only; ARM equals copy-input · No held-out claim');savefig('F2_comparison',fig,data)
 table=FIG/'T2_pilot.csv';csvfile(table,data)
 alphadata=[]
 for r in rows:
  alphadata.append({'source_id':r['source_id'],'group':r['group'],'alpha':float(prediction[r['source_id']]['alpha']),'delta_mel_vs_model':float(prediction[r['source_id']]['mel_ssim'])-float(baseline[r['source_id']]['mel_ssim'])})
 fig,ax=plt.subplots(figsize=(8,3.5),constrained_layout=True)
 for group in sorted({r['group'] for r in rows}):
  rr=[r for r in alphadata if r['group']==group];ax.hist([r['alpha'] for r in rr],bins=np.arange(-.125,1.5,.25),alpha=.55,label=group)
 ax.set_xlabel('alpha dự đoán');ax.set_ylabel('Số nguồn');ax.legend();ax.set_title('F3 · Phân bố alpha OOF được chọn');savefig('F3_alpha',fig,alphadata)
 importance=[]
 for p in sorted(OUT.glob('importance-*.json')):
  if str(p) in known:
   r=j(p)
   if 'metric' in r:importance.append(r)
 impdata=[]
 for r in importance:
  for key,v in r['fanova'].items():impdata.append({'scope':r['scope'],'metric':r['metric'],'parameter':key,'fanova':v,'ci_low':r['fanova_ci95'][key][0],'ci_high':r['fanova_ci95'][key][1],'ped_anova':r['ped_anova'][key],'range':r['range'],'threshold':r['threshold'],'rho':r['rank_spearman'],'cv_r2':r['surrogate_cv_r2_mean']})
 if impdata:
  fig,axes=plt.subplots(2,2,figsize=(13,8),constrained_layout=True)
  for ax,(scope,metric) in zip(axes.flat,itertools.product(['ARM','SonicMaster'],['mel_ssim','pq'])):
   rr=sorted([r for r in impdata if r['scope']==scope and r['metric']==metric],key=lambda r:r['fanova']);yy=np.arange(len(rr));ax.barh(yy,[r['fanova'] for r in rr],color='#406a99',label='fANOVA');ax.scatter([r['ped_anova'] for r in rr],yy,marker='D',color='#bf853a',label='PED-ANOVA')
   for i,r in enumerate(rr):ax.plot([r['ci_low'],r['ci_high']],[i,i],color='black',lw=.8)
   ax.set_yticks(yy,[r['parameter'] for r in rr]);ax.set_xlim(0,1);ax.set_title(scope+' · '+metric);ax.legend(fontsize=8)
  fig.suptitle('F4 · Importance + 200 bootstrap CI; conditional parameters are confounded');savefig('F4_importance',fig,impdata);csvfile(FIG/'T4_importance.csv',impdata)
  rangedata=[{'scope':r['scope'],'metric':r['metric'],'range':r['range'],'threshold':r['threshold'],'range_over_threshold':r['range']/r['threshold']} for r in importance if r['threshold'] is not None]
  fig,axes=plt.subplots(1,2,figsize=(11,4),constrained_layout=True)
  for ax,scope in zip(axes,['ARM','SonicMaster']):
   rr=[r for r in rangedata if r['scope']==scope];ax.barh([r['metric'] for r in rr],[r['range_over_threshold'] for r in rr],color='#406a99');ax.axvline(1,color='#bf853a',ls='--');ax.set_title(scope);ax.set_xlabel('Trial range / practical threshold')
  fig.suptitle('F4b · Variation across trials; not a test of improvement');savefig('F4b_ranges',fig,rangedata)
  marginaldata=[{'scope':r['scope'],'metric':r['metric'],**m} for r in importance for m in r['marginal_top2']]
  fig,axes=plt.subplots(2,2,figsize=(12,7),constrained_layout=True)
  for row,scope in enumerate(['ARM','SonicMaster']):
   metric='objective' if scope=='ARM' else 'mel_ssim';rr=[r for r in marginaldata if r['scope']==scope and r['metric']==metric];keys=list(dict.fromkeys(r['parameter'] for r in rr))
   for ax,key in zip(axes[row],keys):
    values=[r for r in rr if r['parameter']==key];ax.plot(range(len(values)),[r['mean'] for r in values],'o-',color='#166777');ax.set_xticks(range(len(values)),[str(r['level']) for r in values],rotation=20);ax.set_title(scope+' · '+metric+' · '+key);ax.set_ylabel('Surrogate marginal prediction')
  fig.suptitle('F4c · Top two parameters; descriptive surrogate dependence');savefig('F4c_marginals',fig,marginaldata)
 mat=np.full((6,6),np.nan);vv=np.array([[float(baseline[k][m]) for m in METRICS[:5]] for k in ids]);mat[:5,:5]=spearmanr(vv).statistic
 corr=[{'metric':a,**{b:float(mat[i,k]) if np.isfinite(mat[i,k]) else '' for k,b in enumerate(METRICS)}} for i,a in enumerate(METRICS)]
 fig,ax=plt.subplots(figsize=(7,6),constrained_layout=True);im=ax.imshow(np.ma.masked_invalid(mat),vmin=-1,vmax=1,cmap='RdBu_r');ax.set_xticks(range(6),METRICS,rotation=35,ha='right');ax.set_yticks(range(6),METRICS)
 for i in range(6):
  for k in range(6):ax.text(k,i,f'{mat[i,k]:.2f}' if np.isfinite(mat[i,k]) else 'NA',ha='center',va='center',fontsize=9)
 fig.colorbar(im,ax=ax);ax.set_title('F5 · Spearman raw scores, validation model\nFAD has no per-source definition');savefig('F5_correlations',fig,corr)
 ordered=sorted(alphadata,key=lambda r:(r['group'],r['delta_mel_vs_model'],r['source_id']));chosen=[ordered[0],ordered[len(ordered)//2],ordered[-1]];spectra=[]
 fig,axes=plt.subplots(1,3,figsize=(13,3.8),constrained_layout=True)
 for ax,item in zip(axes,chosen):
  r=by[item['source_id']];key=r['id'];ip=checked(B1/'audio'/key/'input.flac',known);bp=checked(B1/'baseline'/key/'audio.npy',known);inp=sf.read(ip,dtype='float32',always_2d=True)[0].mean(1)[:1320960];base=np.load(bp,allow_pickle=False).mean(0);arm=inp+np.float32(item['alpha'])*(base-inp)
  for name,a in [('Copy',inp),('Model',base),('ARM',arm)]:
   f,p=welch(a,44100,nperseg=2048);db=10*np.log10(p+1e-12);ax.semilogx(f[1:],db[1:],label=name,lw=1);spectra.extend({'source_id':item['source_id'],'method':name,'hz':float(freq),'db':float(v)} for freq,v in zip(f,db))
  ax.set_title(r['group']+' · '+key);ax.set_xlabel('Hz');ax.set_ylim(-120,-20);ax.legend(fontsize=8)
 axes[0].set_ylabel('PSD dB/Hz');fig.suptitle('F6 · Validation examples, fixed group/delta strata');savefig('F6_spectra',fig,spectra)
 for name,rr in [('T1_reproduction',[{'table':x,'status':'NA','reason':'R2 account gate closed'} for x in ['EQ','attributes','listening','fidelity']]),('T2_heldout',[{'status':'NA','reason':'P-pilot route, no held-out scoring'}]),('T3_ablation',[{'ablation':i,'status':'NA','reason':'P3 not in offline pilot route'} for i in range(1,10)])]:csvfile(FIG/(name+'.csv'),rr)
 cost=[]
 for p in [OUT/'pilot-complete.json',OUT/'importance-summary.json']:
  if p.exists():r=j(p);cost.append({'phase':p.stem,'wall_s':r['wall_s'],'cpu_s':r['cpu_s'],'t4_hours':r['t4_hours'],'rtf':'NA: no inference'})
 csvfile(FIG/'T5_cost.csv',cost)
 # 24 blinded validation pairs; local only. Label key is kept separate from scoring sheet.
 listening=OUT/'listening';audio=listening/'audio';audio.mkdir(parents=True,exist_ok=True);chosen=[]
 for group in sorted({r['group'] for r in rows}):
  ranked=sorted((r for r in alphadata if r['group']==group),key=lambda r:(r['delta_mel_vs_model'],r['source_id']));chosen+=ranked[:6]+ranked[-6:]
 assert len(chosen)==24 and len({r['source_id'] for r in chosen})==24
 keyrows=[];sheet=[]
 for i,item in enumerate(chosen):
  check_stop();r=by[item['source_id']];inp=sf.read(checked(B1/'audio'/r['id']/'input.flac',known),dtype='float32',always_2d=True)[0].T[:,:1320960];base=np.load(checked(B1/'baseline'/r['id']/'audio.npy',known),allow_pickle=False);arm=inp+np.float32(item['alpha'])*(base-inp);coin=int(hashlib.sha256((r['source_id']+'v11-listening').encode()).hexdigest(),16)%2
  pair=[('ARM',arm),('Model',base)][::1 if coin else -1]
  for letter,(name,wave) in zip('AB',pair):
   path=audio/f'pair_{i+1:02}_{letter}.wav';sf.write(path,wave.T,44100,subtype='FLOAT');keyrows.append({'pair':i+1,'label':letter,'method':name,'source_id':r['source_id'],'path':str(path),'sha256':sha(path)})
  sheet.append({'pair':i+1,'quality_A':'','quality_B':'','preference':'','artifacts':'','notes':''})
 csvfile(listening/'private_key.csv',keyrows);csvfile(listening/'blank_scores.csv',sheet)
 put(listening/'manifest.json',{'n_pairs':24,'n_audio':48,'selection':'6 lowest and 6 highest validation mel delta in each EQ/Dynamics; descriptive extremes, no inference','waveform':'float32 WAV, no normalization, no clipping; caution levels not calibrated for a listening protocol','audio':[{'path':r['path'],'sha256':r['sha256']} for r in keyrows],'sent':False,'human_scores_collected':False})
 put(OUT/'figures-manifest.json',{'figures':manifest,'tables':[artifact(p) for p in sorted(FIG.glob('T*.csv'))],'registry_input_sha256':sha(REG),'scope':'validation pilot only','listening':artifact(listening/'manifest.json')})
 assets=[OUT/'figures-manifest.json',listening/'manifest.json',listening/'private_key.csv',listening/'blank_scores.csv']+[FIG/(r['name']+'.png') for r in manifest]+[p for p in FIG.glob('*.csv')]
 record(ctx,'figures_v11','figure',{'input_registry_sha256':sha(REG),'sources_validated':True,'no_manual_numbers':True},assets,parent='pilot_hpo_summary')
 put(OUT/'figures-complete.json',{'utc':now(),'wall_s':time.monotonic()-ctx['start'],'cpu_s':time.process_time()-ctx['cpu_start'],'figures':len(manifest),'t4_hours':0});status('P6_complete','idle','P7 and Z')
def read_line(s):return json.loads(s)
if __name__=='__main__':main()
