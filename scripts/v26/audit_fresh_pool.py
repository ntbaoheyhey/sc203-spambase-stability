"""Metadata-only audit of fresh TRAIN identities; never score or open audio."""
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
import csv,hashlib,json,re

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
pool_path=Path('outputs/v25/cohorts/train_pool.json');pool=json.loads(pool_path.read_text());ids=set(map(str,pool['source_ids']))
excluded=set();pins=[]
def visit(x):
    if isinstance(x,dict):
        for k,v in x.items():
            if k in ['source_id','original_id'] and isinstance(v,(str,int)):excluded.add(str(v))
            elif k in ['source_ids','excluded_source_ids','calibration_sources','protected_reserve_sources','eligible_sources'] and isinstance(v,list):excluded.update(str(i) for i in v if isinstance(i,(str,int)))
            elif k in ['item_id','id'] and isinstance(v,str) and re.fullmatch(r'\d+_deg\d+',v):excluded.add(v.split('_deg')[0])
            else:visit(v)
    elif isinstance(x,list):
        for v in x:visit(v)
for p in sorted(Path('outputs').glob('v2*/cohorts/*.json')):
    if p.name=='train_pool.json':continue # Pool is the sampling frame, not an experimental cohort.
    visit(json.loads(p.read_text()));pins.append(dict(path=str(p),sha256=sha(p)))
hashes={hashlib.sha256((r['id']+'\n').encode()).hexdigest():r['source_id'] for r in pool['rows']}
registries=[Path('outputs/v25/RUN_REGISTRY.csv'),*sorted(Path('outputs/v25/RUN_REGISTRY.parts').glob('*.csv')),*sorted(Path('registry').glob('*.jsonl'))]
for p in registries:
    with p.open() as f:
        rows=csv.DictReader(f) if p.suffix=='.csv' else (json.loads(l) for l in f if l.strip())
        for row in rows:
            visit(row)
            if row.get('item_list_sha256') in hashes:excluded.add(hashes[row['item_list_sha256']])
            if row.get('other_params_json'):visit(json.loads(row['other_params_json']))
    pins.append(dict(path=str(p),sha256=sha(p)))
labels={}
for job in ['t6-vocals-train198-r1','t6-vocals-initial200-r1']:
    p=Path('outputs/v25/jobs')/job/'collected/v25-vocals/per_source.jsonl';m=json.loads((p.parents[2]/'manifest.json').read_text())
    assert m['status']=='COMPLETE' and any(o['path']==str(p) and o['sha256']==sha(p) for o in m['outputs'])
    for line in p.read_text().splitlines():
        r=json.loads(line);sid=str(r['source_id'])
        if sid in ids:
            if sid in labels:assert labels[sid]==r['vocal_class']
            labels[sid]=r['vocal_class']
    pins.append(dict(path=str(p),sha256=sha(p)))
fresh=ids-excluded;counts=Counter(labels.get(s,'unknown') for s in fresh)
r=dict(utc=datetime.now(timezone.utc).isoformat(),pool_path=str(pool_path),pool_sha256=sha(pool_path),pool_sources=len(ids),fresh_sources=len(fresh),fresh_domain_counts=dict(counts),fresh_source_ids=sorted(fresh),excluded_pool_source_ids=sorted(ids&excluded),input_pins=pins,metadata_only=True,audio_accessed=False,metric_calls=0,balanced_pilot16_feasible=counts['vocal']>=8 and counts['no_vocal']>=8,balanced_scale64_feasible=counts['vocal']>=32 and counts['no_vocal']>=32,interpretation='Unknown/ambiguous are not no_vocal; pool file itself excluded from cohort union as sampling frame.')
Path('outputs/v26/provenance/fresh_pool_audit.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps({k:v for k,v in r.items() if k not in ['input_pins','fresh_source_ids','excluded_pool_source_ids']}))
