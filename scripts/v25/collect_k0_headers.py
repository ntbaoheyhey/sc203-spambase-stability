"""Aggregate hash-verified metadata from the five K0 scans, without reading audio."""
from collections import Counter
import csv
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


rows=[];jobs=[]
names=['k0-headers-'+a+'-r2' for a in ['aajayagh','lquangnhtt','mnhcutephoomaique','tietietie']]+['k0-headers-benchmark-r1']
for name in names:
    folder=Path('outputs/v25/jobs')/name;m=json.loads((folder/'manifest.json').read_text())
    assert m['status']=='COMPLETE'
    base=folder/'collected/k0-headers';r=json.loads((base/'result.json').read_text())
    for path in [base/'result.json',base/'headers.csv']:
        assert any(o['path']==str(path) and o['sha256']==sha(path) for o in m['outputs'])
    assert r['status']=='COMPLETE_HEADER_SCAN' and r['all_hashes_match']
    assert sha(base/'headers.csv')==r['headers_sha256']
    table=list(csv.DictReader((base/'headers.csv').open()));assert len(table)==r['n_items']
    rows.extend(table);jobs.append(dict(ref=m['kernel_ref'],n_items=len(table),result_sha256=sha(base/'result.json'),wall_s=r['wall_s']))
assert len(rows)==len({r['item_id'] for r in rows})==5600
expected={i for p in Path('outputs/v25/provenance/k0/production').glob('*/sources.json') for s in json.loads(p.read_text()) for i in s['item_ids']}
expected.update(json.loads(Path('outputs/v25/provenance/k0/benchmark_coverage.json').read_text())['item_ids'])
assert expected=={r['item_id'] for r in rows}
out=Path('outputs/v25/provenance/k0');path=out/'headers_5600.csv'
with path.open('w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(sorted(rows,key=lambda r:r['item_id']))
summary=dict(status='COMPLETE_HEADERS_NOT_FULL_K0',observed_utc=datetime.now(timezone.utc).isoformat(),
    n_items=len(rows),n_sources=len({r['source_id'] for r in rows}),frames=dict(Counter(r['frames'] for r in rows)),
    subtypes=dict(Counter(r['subtype'] for r in rows)),all_waveform_hashes_match_receipts=True,
    jobs=jobs,headers_sha256=sha(path),table1_link_verified=False,listening100_link_verified=False,
    regenerated_items=0,paired_200_score_run=False)
(out/'headers_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps({k:summary[k] for k in ['n_items','n_sources','frames','subtypes','headers_sha256']}))
