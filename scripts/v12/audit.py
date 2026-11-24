"""Independent scalar/FFT/covariance verification; honest model-level limits."""
from ablation import *
import math
from scipy.fft import rfft
from sonic_panel.metrics import frechet_distance

def percentile(v,p):
 s=sorted(v);x=(len(s)-1)*p;i=int(x);return s[i]*(1-x+i)+s[min(i+1,len(s)-1)]*(x-i)
def main():
 ctx=launch('independent_v12','scripts/v12/audit.py',1200);lock=(OUT/'.cpu-worker.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 rows,y,emb,target,tm,x,folds=load_cache();h=read(OUT/'pilot-hpo.json');ab=read(OUT/'ablation-summary.json');checks=[];fadchecks=[]
 runs=h['trials']+ab['runs']
 for i,r in enumerate(runs):
  stop();p=P(r['prediction']['path']);assert sha(p)==r['prediction']['sha256'];rr=list(csv.DictReader(p.open()))
  for m in METRICS:
   mean=math.fsum(float(z[m]) for z in rr)/64;err=abs(mean-r['metrics'][m]);assert err<=1e-10;checks.append({'run':p.stem,'metric':m,'error':err})
  if i%20==0 or i==len(runs)-1:
   pred=np.array([list(ALPHA).index(float(z['alpha'])) for z in rr]);f=frechet_distance(emb[np.arange(64),pred],target);err=abs(f-r['metrics']['fad_clap']);assert err<=1e-7;fadchecks.append({'run':p.stem,'error':err})
 means=list(csv.DictReader((OUT/'m4-means.csv').open()));per=list(csv.DictReader((OUT/'m4-per-source.csv').open()));ix=np.random.default_rng(SEED).integers(64,size=(10000,64));m4=[]
 for i,r in enumerate(means):
  if r['metric']=='fad_clap':continue
  v=[float(z[r['metric']]) for z in per if z['method']==r['method']];err=abs(math.fsum(v)/64-float(r['mean']));assert err<=1e-10
  if i%6==0:
   boot=[math.fsum(v[int(j)] for j in row)/64 for row in ix];lo,hi=percentile(boot,.025),percentile(boot,.975);err=max(err,abs(lo-float(r['ci_low'])),abs(hi-float(r['ci_high'])));assert err<=1e-10
  m4.append({'method':r['method'],'metric':r['metric'],'error':err,'CI_checked':i%6==0})
 importance=[]
 for p in OUT.glob('importance-M3-*.json'):
  r=read(p);bb=[json.loads(l) for l in p.with_name(p.stem+'-bootstrap.jsonl').read_text().splitlines()]
  for key in sorted(r['fanova'])[:max(1,math.ceil(.05*len(r['fanova'])))]:
   ci=[percentile([z['fanova'][key] for z in bb],q) for q in [.025,.975]];err=max(abs(a-b) for a,b in zip(ci,r['fanova_ci95'][key]));assert err<=1e-10;importance.append({'metric':r['metric'],'key':key,'error':err})
 spectra=list(csv.DictReader((OUT/'figures/F6_spectra.csv').open()));known=read(OUT/'pilot-inputs.json')['files'];by={r['source_id']:r for r in rows};pr={r['source_id']:float(r['alpha']) for r in csv.DictReader(P(h['best']['prediction']['path']).open())};f6=[]
 for sid in sorted({r['source_id'] for r in spectra}):
  key=by[sid]['id'];ip=B1/'audio'/key/'input.flac';bp=B1/'baseline'/key/'audio.npy';assert sha(ip)==known[str(ip)] and sha(bp)==known[str(bp)];inp=sf.read(ip,dtype='float32',always_2d=True)[0].T[:,:1320960];base=np.load(bp,allow_pickle=False);m3=inp+np.float32(pr[sid])*(base-inp)
  for name,wave in [('Copy',inp),('Model',base),('M3',m3)]:
   a=wave.mean(0);frames=np.stack([a[i:i+2048] for i in range(0,len(a)-2048+1,1024)]);frames-=frames.mean(1,keepdims=True);window=(.5-.5*np.cos(2*np.pi*np.arange(2048)/2048)).astype(np.float32);z=rfft(frames*window,axis=1);power=(z.conj()*z).real;power*=1/(44100*(window*window).sum());power[:,1:-1]*=2;db=10*np.log10(power.mean(0)+1e-12);rr=[r for r in spectra if r['source_id']==sid and r['method']==name];err=max(abs(float(r['db'])-float(v)) for r,v in zip(rr,db));assert err<=1e-10;f6.append({'source_id':sid,'method':name,'points':len(rr),'error':err})
 # Holm independently using sorted Python values and a running maximum.
 stats=list(csv.DictReader((OUT/'pilot-statistics.csv').open()));order=sorted(range(len(stats)),key=lambda i:float(stats[i]['wilcoxon_p']));running=0.;holmchecks=[]
 for rank,i in enumerate(order):
  running=max(running,min(1.,float(stats[i]['wilcoxon_p'])*(len(stats)-rank)));err=abs(running-float(stats[i]['holm_p']));assert err<=1e-10;holmchecks.append({'comparison':stats[i]['comparison'],'metric':stats[i]['metric'],'error':err})
 # Frontier recompute with scalar comparisons (all points, all reference axes).
 fr=list(csv.DictReader((OUT/'pareto-frontiers.csv').open()));frontchecks=[]
 for r in fr:
  d=-1 if r['reference_metric'] in ('mr_stft','lsd','fad_clap') else 1
  peers=[z for z in fr if z['reference_metric']==r['reference_metric']];dominators=[z['method'] for z in peers if d*float(z['reference_mean'])>=d*float(r['reference_mean']) and float(z['pq_mean'])>=float(r['pq_mean']) and (d*float(z['reference_mean'])>d*float(r['reference_mean']) or float(z['pq_mean'])>float(r['pq_mean']))];assert set(dominators)==set(filter(None,r['dominated_by'].split('|')));frontchecks.append({'metric':r['reference_metric'],'method':r['method'],'matches':True})
 listening=read(OUT/'listening/manifest.json');assert all(sha(r['path'])==r['sha256'] for r in listening['audio'])
 result={'utc':now(),'status':'PASS_with_scope_limits','run_mean_checks':checks,'run_mean_fraction':1,'fad_checks':fadchecks,'fad_fraction':len(fadchecks)/len(runs),'m4_checks':m4,'importance_CI_checks':importance,'f6_checks':f6,'holm_checks':holmchecks,'pareto_checks':frontchecks,'listening_audio_hashes_verified':len(listening['audio']),'limits':['No independent learned Audiobox-PQ/CLAP model rescore; cache hashes and aggregate calculations verified','No independent end-to-end GBM/MLP implementation rerun','R2/full band oracle/test not run; P13 full-scope remains incomplete'],'wall_s':time.monotonic()-ctx['start'],'cpu_s':time.process_time()-ctx['cpu_start']}
 put(OUT/'independent-audit.json',result);record(ctx,'independent_audit',{'scope':'all means, >=5% covariance FAD, >=5% importance CI, all F6, Holm and frontier; no model-level rescore'},[OUT/'independent-audit.json'],parent='v12_figures');print('AUDIT',len(checks),len(fadchecks),len(f6),len(importance),'PASS scoped',flush=True)
if __name__=='__main__':main()
