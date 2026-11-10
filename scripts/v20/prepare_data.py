"""Metadata-only, deterministic source-stratified v20 data manifests."""
from pathlib import Path
import collections
import hashlib
import json
import sys
import numpy as np
import pandas as pd
sys.path.insert(0,'src')
from sonic_refine.data import catalog
from sonic_refine.common import DATA_REV
from s2_lite import ATTRS
ROOT=Path('outputs/v16_20261108T162135Z'); OUT=ROOT/'v20b/data'; SEED=20261110

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def put(p,j):
 with Path(p).open('x') as f:json.dump(j,f,indent=2,allow_nan=False);f.write('\n')
def rank(s):return hashlib.sha256((str(SEED)+':'+s).encode()).hexdigest()
def coverage(rows):return {a:len({r['source_id'] for r in rows if a in r['specifics']}) for a in ATTRS}
def sources(j):
 found=set()
 if isinstance(j,list):
  for x in j:found.update(sources(x))
 elif isinstance(j,dict):
  if j.get('source_id') is not None:found.add(str(j['source_id']))
  for k,v in j.items():
   if k not in ('scores','metrics','degradation_tracking'):found.update(sources(v))
 return found

def draw(by,n):
 tags={sid:{a for r in rs for a in r['specifics']} for sid,rs in by.items()}
 prevalence=collections.Counter(a for ss in tags.values() for a in ss)
 strata=collections.defaultdict(list)
 for sid,ss in tags.items():strata[min(ss,key=lambda a:(prevalence[a],rank(sid+':'+a)))].append(sid)
 # At least one source per present stratum, remaining allocations proportional.
 target={a:1+(n-len(strata))*len(ss)/len(by) for a,ss in strata.items()}
 quotas={a:int(x) for a,x in target.items()}
 for a in sorted(target,key=lambda a:(-(target[a]-quotas[a]),a))[:n-sum(quotas.values())]:quotas[a]+=1
 chosen=[]
 for a,ss in sorted(strata.items()):chosen.extend(sorted(ss,key=rank)[:quotas[a]])
 assert len(chosen)==n
 return sorted(chosen,key=rank),quotas

def main():
 assert not Path('STOP').exists(); OUT.mkdir(parents=True,exist_ok=True); assert not (OUT/'audit.json').exists()
 meta=Path('../sonicmaster-kaggle/.qa/sonic-metadata'); receipt=json.loads((meta/'receipt.json').read_text()); assert receipt['revision']==DATA_REV
 for pin in receipt['files']:assert sha(meta/pin['path'])==pin['sha256']
 rows,audit=catalog(meta); index={r['id']:r for r in rows}
 light=ROOT/'local-only/run1400_handoff_light'
 vrgpath=light/'compensation/posthoc_vrg_pilot/artifacts/10_vrg_pilot/manifest.json'
 paths=[Path('configs/kaggle/manifest.jsonl'),Path('configs/kaggle/manifest_research.jsonl'),Path('outputs/v11_20261107T134644Z/split-final.json'),Path('outputs/v5_panel_20261106T025157Z/input_manifest.json'),vrgpath]
 excluded=set(); pins=[]
 for p in paths:
  j=[json.loads(l) for l in p.read_text().splitlines()] if p.suffix=='.jsonl' else json.loads(p.read_text())
  ss=sources(j);excluded.update(ss);pins.append(dict(path=str(p),sha256=sha(p),sources=len(ss)))
 p=light/'manifest1400.csv'; ss=set(pd.read_csv(p,dtype={'source_id':str}).source_id);excluded.update(ss);pins.append(dict(path=str(p),sha256=sha(p),sources=len(ss)))
 vrg=json.loads(vrgpath.read_text()); vrg_splits=collections.Counter(index[r['id']]['official_split'] for r in vrg)
 assert len(vrg)==420 and vrg_splits=={'val':280,'test':140}
 pools={split:collections.defaultdict(list) for split in ('train','test')}
 for r in rows:
  if r['official_split'] in pools and r['source_id'] not in excluded:pools[r['official_split']][r['source_id']].append(r)
 for by in pools.values():assert all(len(v)==7 and all(set(r['specifics'])<=set(ATTRS) for r in v) for v in by.values())
 test,qt=draw(pools['test'],100); dev,qd=draw(pools['train'],48)
 # Deterministic metadata-only swaps repair rare-label source coverage before freezing.
 tags={sid:{a for r in rs for a in r['specifics']} for sid,rs in pools['train'].items()}
 repairs=[]
 for iteration in range(48):
  count=collections.Counter(a for sid in dev for a in tags[sid]); deficit=sum(max(0,8-count[a]) for a in ATTRS)
  if not deficit:break
  choices=[]
  deficient={a for a in ATTRS if count[a]<8}
  for incoming in sorted(set(tags)-set(dev),key=rank):
   if not tags[incoming]&deficient:continue
   for outgoing in dev:
    nxt={a:count[a]+int(a in tags[incoming])-int(a in tags[outgoing]) for a in ATTRS}
    remaining=sum(max(0,8-nxt[a]) for a in ATTRS)
    if remaining<deficit:choices.append((remaining,rank(incoming+':'+outgoing),incoming,outgoing))
  assert choices,'Cannot achieve requested coverage at fixed source count'
  _,_,incoming,outgoing=min(choices);dev[dev.index(outgoing)]=incoming
  repairs.append(dict(incoming=incoming,outgoing=outgoing,metadata_only=True))
 # Split source clusters into two balanced halves using their same fixed strata.
 half,qh=draw({s:pools['train'][s] for s in dev},24); half=set(half)
 devrows=[dict(r,role='dev-1' if sid in half else 'dev-2') for sid in dev for r in sorted(pools['train'][sid],key=lambda r:r['id'])]
 testrows=[dict(r,role='fresh-test-generation-only') for sid in test for r in sorted(pools['test'][sid],key=lambda r:r['id'])]
 assert not set(dev)&set(test) and not (set(dev)|set(test))&excluded
 assert min(coverage(devrows).values())>=8,coverage(devrows)
 for name,rs in [('dev',devrows),('fresh-test',testrows)]:
  for r in rs:r['metadata_row_sha256']=hashlib.sha256(json.dumps(r,sort_keys=True,separators=(',',':')).encode()).hexdigest()
  put(OUT/(name+'.json'),dict(seed=SEED,dataset_revision=DATA_REV,rows=rs,samples=len(rs),sources=len({r['source_id'] for r in rs}),source_coverage=coverage(rs),metric_calls=0,audio_accessed=False))
 put(OUT/'official-test-sources.json',dict(dataset_revision=DATA_REV,sources=sorted({r['source_id'] for r in rows if r['official_split']=='test'})))
 result=dict(status='PASS',seed=SEED,dataset_revision=DATA_REV,catalog={k:v for k,v in audit.items() if k!='groups'},metadata_receipt_sha256=sha(meta/'receipt.json'),metadata_files_verified=len(receipt['files']),prior_cohort_pins=pins,excluded_source_ids=sorted(excluded),untouched_test_sources_before_draw=len(pools['test']),VRG_official_splits=dict(vrg_splits),VRG_reused=False,dev_sources=48,fresh_test_sources=100,coverage_repairs=repairs,stratum_quotas=dict(dev=qd,fresh_test=qt,dev1=qh),dev_coverage=coverage(devrows),dev1_coverage=coverage([r for r in devrows if r['role']=='dev-1']),dev2_coverage=coverage([r for r in devrows if r['role']=='dev-2']),manifests=[dict(path=str(OUT/(n+'.json')),sha256=sha(OUT/(n+'.json'))) for n in ('dev','fresh-test','official-test-sources')],official_test_values_read=False)
 put(OUT/'audit.json',result)
 print(json.dumps({k:v for k,v in result.items() if k not in ('excluded_source_ids','prior_cohort_pins','stratum_quotas')}))

if __name__=='__main__':main()
