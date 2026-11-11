"""Descriptive paired metric diagnostics; metric changes are not listening failures."""
import csv,json,statistics,sys
from collections import Counter,defaultdict
from pathlib import Path
A=Path('D:/SonicMaster_Reproducing/artifacts/14_run7000/autopilot')
R=A.parent;K=R/'evaluation'/'kl_ssim'/'kaggle';F=R/'evaluation'/'fad_pq';T=R/'evaluation'/'attributes'
sys.path.insert(0,str(A))
from common import read,save,stamp
assert read(K/'completion.json')['status']=='complete' and read(F/'completion.json')['status']=='complete'
kl=defaultdict(dict);groups={};sources={}
for r in csv.DictReader((K/'per_sample_7000.csv').open(encoding='utf-8-sig')):
 sid=r['sample_id'];kl[sid][r['branch'],r['metric']]=float(r['value'])
 groups[sid]=r['group'];sources[sid]=r['source_id']
pq=defaultdict(dict)
for r in csv.DictReader((F/'per_sample_pq_7000.csv').open(encoding='utf-8-sig')):
 pq[r['sample_id']][r['branch']]=float(r['PQ'])
assert len(kl)==len(pq)==7000
def describe(ids):
 n=len(ids)
 return {'n':n,
  'kl_improved_count':sum(kl[s]['sonicmaster','kl_x1000']<kl[s]['input','kl_x1000'] for s in ids),
  'ssim_improved_count':sum(kl[s]['sonicmaster','ssim']>kl[s]['input','ssim'] for s in ids),
  'pq_improved_count':sum(pq[s]['sonicmaster']>pq[s]['input'] for s in ids),
  'kl_better_ssim_worse_count':sum(kl[s]['sonicmaster','kl_x1000']<kl[s]['input','kl_x1000'] and kl[s]['sonicmaster','ssim']<kl[s]['input','ssim'] for s in ids),
  'pq_change_mean':statistics.fmean(pq[s]['sonicmaster']-pq[s]['input'] for s in ids),
  'ssim_change_mean':statistics.fmean(kl[s]['sonicmaster','ssim']-kl[s]['input','ssim'] for s in ids)}
summary={g:describe([sid for sid in kl if g=='All' or groups[sid]==g])
 for g in ('All','Single','Double','Triple')}
def top(metric,reverse=False):
 pairs=[]
 for sid in kl:
  if metric=='pq_drop':value=pq[sid]['sonicmaster']-pq[sid]['input']
  elif metric=='ssim_drop':value=kl[sid]['sonicmaster','ssim']-kl[sid]['input','ssim']
  else:value=kl[sid]['sonicmaster','kl_x1000']-kl[sid]['input','kl_x1000']
  pairs.append((value,sid))
 pairs.sort(reverse=reverse)
 return [{'sample_id':sid,'source_id':sources[sid],'group':groups[sid],'delta':value}
         for value,sid in pairs[:10]]
output={'at':stamp(),'scope':'paired metric diagnostics; not audio failure labels',
 'summary':summary,'most_negative_pq_change':top('pq_drop'),
 'most_negative_ssim_change':top('ssim_drop'),
 'largest_kl_increase':top('kl_increase',reverse=True)}
if (T/'completion.json').exists() and read(T/'completion.json')['status']=='complete':
 rows=list(csv.DictReader((T/'per_sample_attributes_7000.csv').open(encoding='utf-8-sig')))
 value=defaultdict(dict)
 for r in rows:value[r['sample_id'],r['metric']][r['branch']]=float(r['value'])
 assert all(set(v)=={'input','vae','sonicmaster'} for v in value.values())
 worse=[{'sample_id':sid,'metric':metric,'delta':v['sonicmaster']-v['input']}
        for (sid,metric),v in value.items() if v['sonicmaster']>v['input']+1e-8]
 output['attribute_pairs']=len(value);output['attribute_worse_pairs']=len(worse)
 output['attribute_worse_samples']=len({r['sample_id'] for r in worse})
 output['attribute_worse_by_metric']=dict(Counter(r['metric'] for r in worse))
 output['largest_attribute_worsening']=sorted(worse,key=lambda r:r['delta'],reverse=True)[:20]
save(R/'evaluation'/'diagnostics_7000.json',output)
print(json.dumps({'summary':summary,'attribute_pairs':output.get('attribute_pairs'),
 'attribute_worse_pairs':output.get('attribute_worse_pairs')}))
