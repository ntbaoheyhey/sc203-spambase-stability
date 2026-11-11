"""Compute global paired FAD-CLAP and grouped PQ from verified embeddings/records."""
import csv,json,os,statistics,sys
from collections import Counter,defaultdict
from pathlib import Path
os.environ.setdefault('OPENBLAS_NUM_THREADS','4')
import numpy as np
from scipy.linalg import sqrtm
A=Path('D:/SonicMaster_Reproducing/artifacts/14_run7000/autopilot')
R=A.parent;O=R/'evaluation'/'fad_pq';K=R/'evaluation'/'kl_ssim'/'kaggle'
H=Path('D:/SonicMaster_Reproducing/artifacts/07_run1400/evaluation/fad_pq')
sys.path.insert(0,str(A))
from common import plan,read,save,sha,stamp
P=plan();assert read(K/'completion.json')['status']=='complete'
group={};source={}
for r in csv.DictReader((K/'per_sample_7000.csv').open(encoding='utf-8-sig')):
 sid=r['sample_id'];group[sid]=r['group'];source[sid]=r['source_id']
assert len(group)==len(source)==7000 and len(set(source.values()))==1000
assert set(Counter(source.values()).values())=={7}
locations=[('historical1400',H),('benchmark14',O/'benchmark14')]+[(f's{i:02}',O/f's{i:02}') for i in range(1,17)]
for _,path in locations[1:]:assert read(path/'verified.json')['status']=='verified'
emb={};pq={};clean_pq={};receipt_hashes={}
for label,path in locations:
 npz=path/'clap_embeddings.npz';pqr=path/'pq_records.jsonl'
 receipt_hashes[label]={'clap_embeddings_sha256':sha(npz),'pq_records_sha256':sha(pqr)}
 with np.load(npz,allow_pickle=False) as z:
  for key in z.files:
   if key in emb:raise ValueError('Duplicate CLAP embedding '+key)
   val=np.asarray(z[key],dtype=np.float64)
   assert val.shape==(512,) and np.all(np.isfinite(val))
   emb[key]=val
 for line in pqr.open(encoding='utf-8'):
  r=json.loads(line);sid=r['sample_id'];branch=r['branch'];scores=r['scores']
  assert set(scores)=={'CE','CU','PC','PQ'} and all(np.isfinite(v) for v in scores.values())
  if branch=='clean':
   src=r.get('source_id') or source[sid]
   assert src in set(source.values()) and src not in clean_pq
   clean_pq[src]=scores
  else:
   key=(sid,branch);assert key not in pq and sid in group
   assert branch in ('input','vae','sonicmaster')
   pq[key]=scores
assert len(emb)==1000+3*7000 and len(clean_pq)==1000 and len(pq)==3*7000
assert all(f'{src}::clean' in emb for src in set(source.values()))
assert all(f'{sid}::{b}' in emb and (sid,b) in pq for sid in group for b in ('input','vae','sonicmaster'))
groups={'single':[sid for sid in group if group[sid]=='Single'],
 'double_triple':[sid for sid in group if group[sid] in ('Double','Triple')],
 'all':list(group)}
assert [len(groups[k]) for k in ('single','double_triple','all')]==[4000,3000,7000]
fad_rows=[]
for g,ids in groups.items():
 ref=np.stack([emb[f'{source[sid]}::clean'] for sid in ids])
 m1=ref.mean(0);s1=np.cov(ref,rowvar=False)
 for b in ('input','vae','sonicmaster'):
  pred=np.stack([emb[f'{sid}::{b}'] for sid in ids])
  m2=pred.mean(0);s2=np.cov(pred,rowvar=False);cm=sqrtm(s1@s2)
  imag=float(np.max(np.abs(cm.imag))) if np.iscomplexobj(cm) else 0.0
  if np.iscomplexobj(cm):cm=cm.real
  value=float((m1-m2)@(m1-m2)+np.trace(s1+s2-2*cm))
  assert np.isfinite(value)
  fad_rows.append({'group':g,'branch':b,'n_samples':len(ids),
    'n_sources':len({source[sid] for sid in ids}),'fad_clap':value,'max_imaginary_discarded':imag})
  print('FAD',g,b,value,flush=True)
save(O/'fad_clap_7000.json',{'protocol':'Paired clean CLAP embedding lookup; one global Frechet distance per group; no shard averaging; historical sqrtm convention discards imaginary part',
 'rows':fad_rows,'receipt_hashes':receipt_hashes})
pq_rows=[]
for g,ids in groups.items():
 for b in ('clean','input','vae','sonicmaster'):
  vals=[clean_pq[source[sid]] if b=='clean' else pq[sid,b] for sid in ids]
  means={k:statistics.fmean(v[k] for v in vals) for k in ('CE','CU','PC','PQ')}
  pq_rows.append({'group':g,'branch':b,'n_samples':len(ids),
      'n_sources':len({source[sid] for sid in ids}),'scores':means})
save(O/'audiobox_pq_summary_7000.json',{'protocol':'Audiobox Aesthetics initialize_predictor/forward; clean scored once per source, paired to all seven variants',
 'rows':pq_rows,'receipt_hashes':receipt_hashes})
with (O/'per_sample_pq_7000.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=('sample_id','source_id','group','branch','CE','CU','PC','PQ'));w.writeheader()
 for sid in sorted(group):
  for b in ('clean','input','vae','sonicmaster'):
   scores=clean_pq[source[sid]] if b=='clean' else pq[sid,b]
   w.writerow({'sample_id':sid,'source_id':source[sid],'group':group[sid],
               'branch':b,**scores})
save(O/'completion.json',{'at':stamp(),'status':'complete','samples':7000,'sources':1000,
 'clap_embeddings':len(emb),'pq_records_unique':len(pq)+len(clean_pq),
 'fad_clap_sha256':sha(O/'fad_clap_7000.json'),
 'audiobox_pq_summary_sha256':sha(O/'audiobox_pq_summary_7000.json'),
 'per_sample_pq_sha256':sha(O/'per_sample_pq_7000.csv'),
 'historical_reused_samples':1400,'benchmark_samples':14,'new_kaggle_scored_samples':5586,
 'plan_sha256':sha(A/'plan.json')})
print('COMPLETE 7000',flush=True)
