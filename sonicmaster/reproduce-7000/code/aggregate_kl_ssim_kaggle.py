"""Combine original 1,400, benchmark 14, and verified Kaggle 5,586 scores."""
import csv,statistics,sys
from collections import Counter,defaultdict
from pathlib import Path
A=Path('D:/SonicMaster_Reproducing/artifacts/14_run7000/autopilot')
E=A.parent/'evaluation'/'kl_ssim';O=E/'kaggle'
H=Path('D:/SonicMaster_Reproducing/artifacts/07_run1400')
sys.path.insert(0,str(A))
from common import plan,read,save,sha,stamp
P=plan();historical={r['sample_id']:r for r in csv.DictReader((H/'manifest1400.csv').open(encoding='utf-8-sig'))}
assert len(historical)==1400
expected=set(historical)|set(P['benchmark_case_ids'])|{sid for j in P['jobs'] for sid in j['sample_ids']}
assert len(expected)==7000
rows=[];sources={};groups={}
for r in csv.DictReader((H/'evaluation'/'per_sample.csv').open(encoding='utf-8-sig')):
 if r['metric'] not in ('kl_x1000','ssim'):continue
 assert r['sample_id'] in historical
 rows.append({k:r[k] for k in ('sample_id','source_id','group','branch','metric','value')})
 sources[r['sample_id']]=r['source_id'];groups[r['sample_id']]=r['group']
assert len(rows)==1400*3*2
def add(r):
 sid=r['sample_id'];assert sid in expected and sid not in sources
 sources[sid]=r['source_id'];groups[sid]=r['group']
 for b in ('input','vae','sonicmaster'):
  for m in ('kl_x1000','ssim'):
   rows.append({'sample_id':sid,'source_id':r['source_id'],'group':r['group'],
                'branch':b,'metric':m,'value':str(r['values'][b][m])})
for p in sorted((E/'benchmark14'/'samples').glob('*.json')):add(read(p))
assert len(sources)==1414
for shard in range(1,17):
 X=O/f's{shard:02}';v=read(X/'verified.json')
 assert v['status']=='verified' and v['plan_sha256']==sha(A/'plan.json')
 assert v['per_sample_sha256']==sha(X/'per_sample.json')
 for r in read(X/'per_sample.json')['rows']:add(r)
assert set(sources)==expected and len(rows)==7000*3*2
assert len({(r['sample_id'],r['branch'],r['metric']) for r in rows})==len(rows)
assert len(set(sources.values()))==1000 and set(Counter(sources.values()).values())=={7}
assert set(groups.values())=={'Single','Double','Triple'}
out=O/'per_sample_7000.csv'
with out.open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=('sample_id','source_id','group','branch','metric','value'))
 w.writeheader();w.writerows(sorted(rows,key=lambda r:(r['sample_id'],r['branch'],r['metric'])))
table=defaultdict(list)
for r in rows:
 key=(r['group'],r['branch'],r['metric']);table[key].append(float(r['value']))
 table[('All',r['branch'],r['metric'])].append(float(r['value']))
summary=[{'group':g,'branch':b,'metric':m,'n':len(table[g,b,m]),'mean':statistics.fmean(table[g,b,m])}
 for g in ('All','Single','Double','Triple') for b in ('input','vae','sonicmaster') for m in ('kl_x1000','ssim')]
summ=O/'summary_7000.csv'
with summ.open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=('group','branch','metric','n','mean'));w.writeheader();w.writerows(summary)
save(O/'completion.json',{'at':stamp(),'status':'complete','samples':7000,'sources':1000,
     'metric_rows':len(rows),'metrics':['kl_x1000','ssim'],'plan_sha256':sha(A/'plan.json'),
     'historical_metric_sha256':sha(H/'evaluation'/'per_sample.csv'),
     'per_sample_sha256':sha(out),'summary_sha256':sha(summ),
     'reused_historical_samples':1400,'benchmark_samples':14,'kaggle_scored_samples':5586})
print('COMPLETE 7000',flush=True)
