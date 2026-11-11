"""Aggregate original 1,400 and newly verified Table 1-2 attribute metrics."""
import csv,statistics,sys
from collections import Counter,defaultdict
from pathlib import Path
A=Path('D:/SonicMaster_Reproducing/artifacts/14_run7000/autopilot')
R=A.parent;O=R/'evaluation'/'attributes';K=R/'evaluation'/'kl_ssim'/'kaggle'
H=Path('D:/SonicMaster_Reproducing/artifacts/07_run1400/evaluation')
sys.path.insert(0,str(A))
from common import plan,read,save,sha,stamp
P=plan();assert read(K/'completion.json')['status']=='complete'
attrs={'clarity','boom','airy','bright','dark','mud','warm','vocal','mic','xband',
 'comp','punch','small','big','mix','real','clip','volume','stereo'}
expected=set(P['benchmark_case_ids'])|{sid for j in P['jobs'] for sid in j['sample_ids']}
assert len(expected)==5600
rows=[];ids=set();sources={};groups={}
for r in csv.DictReader((H/'per_sample.csv').open(encoding='utf-8-sig')):
 if r['metric'] not in attrs:continue
 rows.append({k:r[k] for k in ('sample_id','source_id','group','branch','metric','value')})
 ids.add(r['sample_id']);sources[r['sample_id']]=r['source_id'];groups[r['sample_id']]=r['group']
assert len(ids)==1400
def add(record):
 sid=record['sample_id'];assert sid in expected and sid not in ids
 ids.add(sid);sources[sid]=record['source_id'];groups[sid]=record['group']
 assert set(record['attributes']).issubset(attrs)
 for b in ('input','vae','sonicmaster'):
  for m in record['attributes']:
   rows.append({'sample_id':sid,'source_id':record['source_id'],
    'group':record['group'],'branch':b,'metric':m,'value':str(record['values'][b][m])})
B=O/'benchmark14';assert read(B/'verified.json')['status']=='verified'
assert read(B/'verified.json')['per_sample_sha256']==sha(B/'per_sample.json')
for r in read(B/'per_sample.json')['rows']:add(r)
for i in range(1,17):
 X=O/'kaggle'/f's{i:02}';v=read(X/'verified.json')
 assert v['status']=='verified' and v['per_sample_sha256']==sha(X/'per_sample.json')
 for r in read(X/'per_sample.json')['rows']:add(r)
assert len(ids)==7000 and len(set(sources.values()))==1000
assert set(Counter(sources.values()).values())=={7}
assert len({(r['sample_id'],r['branch'],r['metric']) for r in rows})==len(rows)
branches=defaultdict(set)
for r in rows:branches[r['sample_id']].add(r['branch'])
assert all(branches[sid]=={'input','vae','sonicmaster'} for sid in ids)
out=O/'per_sample_attributes_7000.csv'
with out.open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=('sample_id','source_id','group','branch','metric','value'))
 w.writeheader();w.writerows(sorted(rows,key=lambda r:(r['sample_id'],r['metric'],r['branch'])))
table=defaultdict(list);srcset=defaultdict(set)
for r in rows:
 gs=('All',r['group'],'Double+Triple' if r['group'] in ('Double','Triple') else None)
 for g in gs:
  if g is None:continue
  key=(g,r['metric'],r['branch']);table[key].append(float(r['value']));srcset[key].add(r['source_id'])
paper={r['metric']:float(r['paper']) for r in csv.DictReader((H/'paper_comparison.csv').open(encoding='utf-8-sig')) if r['metric'] in attrs}
summary=[]
for g in ('All','Single','Double','Triple','Double+Triple'):
 for m in sorted(attrs):
  n=len(table[g,m,'sonicmaster'])
  if not n:continue
  assert all(len(table[g,m,b])==n for b in ('input','vae','sonicmaster'))
  entry={'group':g,'metric':m,'n_samples':n,'n_sources':len(srcset[g,m,'sonicmaster'])}
  entry.update({b:statistics.fmean(table[g,m,b]) for b in ('input','vae','sonicmaster')})
  entry['paper_sonicmaster_all']=paper[m] if g=='All' else ''
  summary.append(entry)
summ=O/'summary_attributes_7000.csv'
with summ.open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=('group','metric','n_samples','n_sources','input','vae','sonicmaster','paper_sonicmaster_all'))
 w.writeheader();w.writerows(summary)
save(O/'completion.json',{'at':stamp(),'status':'complete','samples':7000,'sources':1000,
 'metric_rows':len(rows),'attribute_pairs':len(rows)//3,'attributes':sorted(attrs),
 'historical_reused_samples':1400,'benchmark_samples':14,'new_kaggle_scored_samples':5586,
 'plan_sha256':sha(A/'plan.json'),'historical_metric_sha256':sha(H/'per_sample.csv'),
 'per_sample_sha256':sha(out),'summary_sha256':sha(summ)})
print('COMPLETE 7000 attributes',flush=True)
