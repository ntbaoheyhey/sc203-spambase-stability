"""Independent scalar aggregation of pilot outputs, no model fitting."""
import csv,math,random,statistics,time
import numpy as np
from common import *
from sonic_panel.metrics import frechet_distance
METRICS=['mel_ssim','mr_stft','lsd','si_sdr','pq'];ALPHAS=[0,.25,.5,.75,1,1.25]
def percentile(values,p):
 s=sorted(values);x=(len(s)-1)*p;i=int(x);return s[i]*(1-x+i)+s[min(i+1,len(s)-1)]*(x-i)
def main():
 ctx=launch('independent','scripts/v11/audit_pilot.py',300);hpo=read(OUT/'pilot-hpo.json');checks=[];spec=read(V7/'blend-a1/spec.json');ev=V7/'blend-a1/download'/V7/'blend-a1/result'
 byid={r['source_id']:r['id'] for r in spec['rows']}
 for trial in hpo['trials']:
  p=P(trial['prediction']['path']);assert sha(p)==trial['prediction']['sha256'];rows=list(csv.DictReader(p.open()))
  for m in METRICS:
   value=math.fsum(float(r[m]) for r in rows)/len(rows);err=abs(value-trial['metrics'][m]);checks.append({'trial':trial['number'],'metric':m,'error':err});assert err<=1e-10
  if trial['number'] in [0,20]:
   embeddings=[];targets=[]
   for r in rows:
    alpha=float(r['alpha']);role='alpha_'+str(int(alpha) if alpha in [0,1] else alpha);key=byid[r['source_id']];embeddings.append(np.load(ev/role/(key+'.npy'),allow_pickle=False));targets.append(np.load(B1/'metrics/target'/(key+'.npy'),allow_pickle=False))
   value=frechet_distance(embeddings,targets);err=abs(value-trial['metrics']['fad_clap']);checks.append({'trial':trial['number'],'metric':'fad_clap','error':err});assert err<=1e-7
 per=list(csv.DictReader((OUT/'pilot-per-source.csv').open()));curves=list(csv.DictReader((OUT/'pilot-curves.csv').open()));ix=np.random.default_rng(SEED).integers(64,size=(10000,64));ci_checks=[]
 for curve in [r for r in curves if r['metric']!='fad_clap'][::5]:
  values=[float(r[curve['metric']]) for r in per if r['method']==curve['method']];boot=[math.fsum(values[int(i)] for i in sample)/64 for sample in ix];ci=[percentile(boot,.025),percentile(boot,.975)];err=max(abs(ci[0]-float(curve['ci_low'])),abs(ci[1]-float(curve['ci_high'])));assert err<=1e-10;ci_checks.append({'method':curve['method'],'metric':curve['metric'],'max_error':err})
 # First bootstrap interval is independently sorted/interpolated for every P4 metric.
 importance_checks=[]
 for p in sorted(OUT.glob('importance-*-*.json')):
  r=read(p)
  if 'fanova_ci95' not in r:continue
  boot=[json.loads(line) for line in p.with_name(p.stem+'-bootstrap.jsonl').read_text().splitlines()];assert len(boot)==200
  keys=sorted(r['fanova_ci95']);sample=random.Random(SEED).sample(keys,max(1,math.ceil(.05*len(keys))))
  for key in sample:
   values=[x['fanova'][key] for x in boot];ci=[percentile(values,.025),percentile(values,.975)];err=max(abs(a-b) for a,b in zip(ci,r['fanova_ci95'][key]));assert err<=1e-10;importance_checks.append({'scope':r['scope'],'metric':r['metric'],'parameter':key,'max_error':err})
 report={'utc':now(),'status':'PASS_aggregate_scope','trial_mean_checks':checks,'trial_mean_fraction':1,'fad_trial_fraction':2/40,'p1_ci_checks':ci_checks,'p1_ci_fraction':len(ci_checks)/35,'p4_ci_checks':importance_checks,'method':'math.fsum scalar + sorted linear percentile; FAD covariance implementation vs sample Gram','limits':'not an independent rescore of learned PQ/CLAP; no new inference or held-out','wall_s':time.monotonic()-ctx['start'],'cpu_s':time.process_time()-ctx['cpu_start']}
 put(OUT/'independent-audit.json',report)
 record(ctx,'independent_audit','stat',{'tolerance_scalar':1e-10,'tolerance_fad':1e-7,'seed':SEED,'scope':'aggregation only'},[OUT/'independent-audit.json',OUT/'importance-summary.json',OUT/'pilot-complete.json'],parent='pilot_hpo_summary');print('independent checks',len(checks),len(ci_checks),len(importance_checks),flush=True)
if __name__=='__main__':main()
