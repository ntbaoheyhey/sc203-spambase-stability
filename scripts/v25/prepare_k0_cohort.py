"""Lock the 20-item provenance regeneration sample from verified metadata."""
from collections import Counter
from datetime import datetime,timezone
import csv
import hashlib
import json
from pathlib import Path

headers=Path('outputs/v25/provenance/k0/headers_5600.csv')
expected='7b4d8df58bdf7e1ae644b2add9e49d41a5814e2c2633e0e2b43f38f4106285dd'
assert hashlib.sha256(headers.read_bytes()).hexdigest()==expected
with headers.open(newline='') as stream:rows=list(csv.DictReader(stream))
assert len(rows)==5600 and len({r['item_id'] for r in rows})==5600
rank=lambda r:hashlib.sha256(('20261115:K0-regenerate:'+r['item_id']).encode()).hexdigest()
selected=sorted(rows,key=rank)[:20]
configs={}
for account in ['aajayagh','lquangnhtt','mnhcutephoomaique','tietietie']:
    p=Path('outputs/v25/provenance/k0/production')/account/'sources.json'
    for source in json.loads(p.read_text()):
        if source['ref'] in {r['kernel_ref'] for r in selected}:
            configs[source['ref']]=source
for row in selected:
    assert row['kernel_ref'] in configs
    assert row['source_sha256']==configs[row['kernel_ref']]['source_sha256']
    assert row['frames']=='1320960' and row['subtype']=='PCM_16'
dest=Path('outputs/v25/cohorts/k0_regeneration20.json')
if dest.exists():raise RuntimeError('Regeneration cohort already locked')
payload=dict(status='LOCKED_NOT_YET_REGENERATED',created_utc=datetime.now(timezone.utc).isoformat(),
    seed=20261115,selection='First20 by SHA256(20261115:K0-regenerate:item_id), independent of scores',
    headers_ref=str(headers),headers_sha256=expected,n_items=20,
    n_sources=len({r['source_id'] for r in selected}),official_split='test',
    scope='Discovered5600 outputs only; linkage to ThaoAnh Table1/listened set remains unresolved',
    owner_counts=dict(Counter(r['kernel_ref'].split('/')[0] for r in selected)),
    items=selected,configs_by_kernel=configs,
    arms=['EXACT_S_on','OFFICIAL_S_off_trimmed'],regions_s=[[0,20],[20,30]],
    match_rule='correlation>0.999 in BOTH regions per item on common raw support',
    intended_use='descriptive provenance only; never method selection',inference_runs=0)
dest.write_text(json.dumps(payload,indent=2)+'\n')
print(json.dumps({k:payload[k] for k in ['status','n_items','n_sources','owner_counts']}))
