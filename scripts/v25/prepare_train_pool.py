"""Metadata-only candidate pool; never import an audio/model runtime on Mac."""
from collections import defaultdict
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path

ROOT=Path('outputs/v16_20261108T162135Z')
META=Path('../sonicmaster-kaggle/.qa/sonic-metadata')
OUT=Path('outputs/v25/cohorts/train_pool.json')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
audit_path=ROOT/'v21/fgd-data-v2/audit.json'
audit=json.loads(audit_path.read_text());receipt=json.loads((META/'receipt.json').read_text())
assert sha(META/'receipt.json')==audit['metadata_receipt_sha256']
assert receipt['revision']=='04cc0dd51ff748b41373308d9ee152796c840233'
excluded=set(audit['excluded_source_ids']);pins=[dict(path=str(audit_path),sha256=sha(audit_path))]
for split in audit['splits'].values():
    p=Path(split['path']);assert sha(p)==split['sha256']
    d=json.loads(p.read_text());excluded.update(r['source_id'] for r in d['rows'])
    pins.append(dict(path=str(p),sha256=sha(p)))
p=ROOT/'v21/phase-r-extension-v1/combined-manifest.json'
d=json.loads(p.read_text());excluded.update(d['sources']);pins.append(dict(path=str(p),sha256=sha(p)))
for slug in ['sonicboost-v2','sonic-boost-speed']:
    p=Path('outputs/v25/provenance/k0/lquangnhtt')/slug/'manifest_run.jsonl'
    for line in p.read_text().splitlines():
        r=json.loads(line);excluded.add(str(r['id']).split('_deg')[0])
    pins.append(dict(path=str(p),sha256=sha(p)))
by=defaultdict(list);global_index=0;source_splits=defaultdict(set)
for pin in receipt['files']:
    p=META/pin['path'];assert sha(p)==pin['sha256']
    for ordinal,line in enumerate(p.read_text().splitlines()):
        raw=json.loads(line);m=raw['meta'];m=json.loads(m) if isinstance(m,str) else m
        sid=str(m['source_id']);source_splits[sid].add(m['split'])
        row=dict(id=str(raw['id']),source_id=sid,official_split=m['split'],global_index=global_index,
            shard='data/'+p.stem+'.parquet',ordinal=ordinal,prompt=m['prompt'],alt_prompt=m['alt_prompt'],
            group='+'.join(sorted(m['degradations'])),specifics=m['degradations_specifics'],
            clip_start=m['clip_start'],clip_end=m['clip_end'],input_sr=raw['input_sr'],gt_sr=raw['gt_sr'])
        global_index+=1
        if m['split']=='train' and sid not in excluded:by[sid].append(row)
assert all(len(s)==1 for s in source_splits.values())
eligible={sid:rs for sid,rs in by.items() if len(rs)==7 and all(r['clip_end']-r['clip_start']==30 and r['input_sr']==r['gt_sr']==44100 for r in rs)}
rank=lambda sid:hashlib.sha256(f'20261114:v25-candidate:{sid}'.encode()).hexdigest()
selected=sorted(eligible,key=rank)[:200];assert len(selected)==200
rows=[r for sid in selected for r in sorted(eligible[sid],key=lambda r:r['id'])]
for r in rows:r['metadata_row_sha256']=hashlib.sha256(json.dumps(r,sort_keys=True,separators=(',',':')).encode()).hexdigest()
intervals={sid:sorted({(r['clip_start'],r['clip_end']) for r in eligible[sid]}) for sid in selected}
payload=dict(status='LOCKED_CANDIDATE_POOL_NOT_FINAL_K1_OR_A',observed_utc=datetime.now(timezone.utc).isoformat(),
    dataset='amaai-lab/SonicMasterDataset',dataset_revision=receipt['revision'],seed=20261114,
    selection='SHA256 rank(seed:v25-candidate:source); no metric, no vocal metadata',
    eligible_sources=len(eligible),excluded_sources=len(excluded),excluded_source_ids=sorted(excluded),
    exclusion_pins=pins,metadata_receipt_sha256=sha(META/'receipt.json'),source_ids=selected,rows=rows,
    source_intervals=intervals,available_contiguous_90s=sum(len(v)>=3 for v in intervals.values()),
    audio_accessed=False,metric_calls=0)
OUT.parent.mkdir(exist_ok=True)
if OUT.exists():raise RuntimeError('Pool already locked; inspect before modifying')
OUT.write_text(json.dumps(payload,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({k:payload[k] for k in ['status','eligible_sources','excluded_sources','available_contiguous_90s']}))
print(json.dumps(dict(n_sources=len(selected),n_rows=len(rows),sha256=sha(OUT))))
