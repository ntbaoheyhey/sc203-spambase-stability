"""Package a GPU read/decode check for the verified private latent8 release."""
import hashlib
import json
from pathlib import Path
from package_v33 import package


def main():
    receipt=Path('outputs/lanes/c3/provenance/c3-v33-latent8-r2_verified.json');verified=json.loads(receipt.read_text())
    manifest=Path('outputs/lanes/c3/jobs/c3-v33-latent8-r2/manifest.json');m=json.loads(manifest.read_text())
    result=manifest.parent/'collected'/m['result_path'];r=json.loads(result.read_text())
    assert hashlib.sha256(result.read_bytes()).hexdigest()==verified['result_sha256']
    assert r['n_complete']==8 and r['status']=='COMPLETE'
    files={str(p):p.read_text() for p in Path('src/lanes/c3/latent').rglob('*') if p.is_file()}
    bootstrap=json.loads(Path('src/lanes/c3/latent/c1_metric_pins.json').read_text())['offline_bootstrap']
    spec=dict(offline_bootstrap=dict(bootstrap,account='vanthinhh'),
        runtime_sha256='3e1c83a243629376639aa814aca6f0e896cd0855a9c02ec48cf60520b3bb4edb',
        split_lock_sha256=r['split_lock_sha256'],contract_sha256=r['contract_sha256'],
        records=[dict(row_id=row['row_id'],sha256=row['record_sha256']) for row in r['items']])
    package('c3-v33-latent-reload-r1','vanthinhh',files,spec,
        [str(receipt),str(result),'scripts/lanes/c3/prepare_latent_reload_v33.py','scripts/lanes/c3/package_v33.py'],
        entrypoint='src.lanes.c3.latent.reload_worker',result_root='c3-v33-latent-reload',gpu=True,
        kernels=[verified['kernel_ref'],'lquangnhtt/sc203-v25-k0-stage-lquangnhtt-r1'],
        datasets=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'])


if __name__=='__main__':main()
