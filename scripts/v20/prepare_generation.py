"""Immutable first timing shard: exactly the ten predeclared G1 train sources."""
import hashlib
import json
from pathlib import Path
from pack_job import BASE,pack

def read(p): return json.loads(Path(p).read_text())
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    folder=BASE/'inputs-1-headerfix'
    assert read(folder/'latest-status.json')['status']=='COMPLETE'
    ready=read(folder/'collected/prepared-audio/result.json')
    assert ready['status']=='COMPLETE' and ready['completed']==518 and ready['metric_calls']==0
    manifest=read(BASE/'data/dev.json')
    dev=[r for r in manifest['rows'] if r['role']=='dev-1']
    sources=sorted({r['source_id'] for r in dev},key=lambda s:hashlib.sha256(('20261110:'+s).encode()).hexdigest())[:10]
    rows=[r for source in sources for r in sorted(dev,key=lambda r:r['id']) if r['source_id']==source]
    assert len(rows)==70 and all(r['official_split']=='train' for r in rows)
    assert len({r['source_id'] for r in rows})==10
    ready_map={r['id']:r for r in ready['rows']}
    for r in rows:
        assert ready_map[r['id']]['source_id']==r['source_id']
        assert ready_map[r['id']]['role']=='dev-1'
    files={p:'scripts/v20/'+p for p in ('generation_worker.py','kaggle_runtime.py')}
    scientific=['model.py','utils.py','configs/tangoflux_config.yaml']
    files.update({p:'vendor/sonicmaster/'+p for p in scientific})
    asset_path=Path('outputs/v5_panel_20261106T025157Z/accounts/lquangnhtt/sc203-frozen-assets-20261106/payload/SC203_ASSETS.json')
    spec=dict(rows=rows,dataset_revision=manifest['dataset_revision'],assets=read(asset_path),
        assets_sha256=sha(asset_path),source_hashes={p:sha(files[p]) for p in scientific},
        code_commit='ab32b2d456e461b6bbc188d666caf2eabefa2f31',worker_timeout_s=1800,
        input_receipt_sha256=sha(folder/'collected/prepared-audio/result.json'),
        planned_total_clips=1036,g1_sources=sources)
    print(pack('generation-pilot','aajayagh',files,
        'from kaggle_runtime import configure\nconfigure()\nfrom generation_worker import main\nmain(bundle["spec"])',
        spec,gpu=True,timeout=2100,datasets=['aajayagh/sonicmaster-private-vae-f21265c1'],
        kernels=[read(folder/'submission.json')['ref'].removeprefix('/code/')]))

if __name__=='__main__':main()
