"""Package registered train intervention shards, after their original V/S finish."""
import hashlib
import argparse
import json
from pathlib import Path
from pack_job import pack,BASE

def read(p): return json.loads(Path(p).read_text())
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main(shard):
    manifest=BASE.parent/'v20c/ablation-manifest.json';ablation=read(manifest)
    assets_path='outputs/v5_panel_20261106T025157Z/accounts/lquangnhtt/sc203-frozen-assets-20261106/payload/SC203_ASSETS.json'
    for i,account in enumerate(('aajayagh','lquangnhtt'),1):
        if i != shard: continue
        if (BASE/('ablation-generate-'+str(i))).exists():continue
        prev=BASE/('generation-remaining-'+str(i))
        assert read(prev/'latest-status.json')['status']=='COMPLETE','Do not duplicate or attach an unfinished source kernel'
        rows=[r for r in ablation['rows'] if r['role']=='dev-'+str(i)]
        assert len(rows)==140 and len({r['source_id'] for r in rows})==20
        files={p:'scripts/v20/'+p for p in ('ablation_generate.py','generation_worker.py','kaggle_runtime.py')}
        scientific=['model.py','utils.py','configs/tangoflux_config.yaml']
        files.update({p:'vendor/sonicmaster/'+p for p in scientific})
        spec=dict(rows=rows,manifest_sha256=sha(manifest),assets=read(assets_path),
            assets_sha256=sha(assets_path),source_hashes={p:sha(files[p]) for p in scientific},
            code_commit='ab32b2d456e461b6bbc188d666caf2eabefa2f31',dataset_revision=ablation['dataset_revision'])
        kernels=[account+'/sc203-v20-inputs-'+str(i)+'-headerfix-20261110',account+'/sc203-v20-generation-remaining-'+str(i)+'-20261110']
        if i==1:kernels.append(account+'/sc203-v20-generation-pilot-20261110')
        folder=pack('ablation-generate-'+str(i),account,files,
            'from kaggle_runtime import configure\nconfigure()\nfrom ablation_generate import main\nmain(bundle["spec"])',
            spec,gpu=True,timeout=7200,kernels=kernels,
            datasets=[account+('/sonicmaster-private-vae-f21265c1' if i==1 else '/sc203-frozen-assets-20261106')])
        print(folder)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('shard',type=int,choices=(1,2))
    main(parser.parse_args().shard)
