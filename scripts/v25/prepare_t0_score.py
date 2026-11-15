"""Package pinned evaluator calls for T0; orchestration only."""
import ast
import argparse
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib
from prepare_t0 import unpack


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--attempt',type=int,choices=[1,2,3],required=True)
    parser.add_argument('--account',choices=['sirvesta128','lquangnhtt'],required=True)
    args=parser.parse_args()
    job=f't0-score-r{args.attempt}'; account=args.account; ref=account+'/sc203-v25-'+job
    folder=Path('outputs/v25/jobs')/job; folder.mkdir(parents=True,exist_ok=False)
    prior=unpack(Path('outputs/v16_20261108T162135Z/v20b/baseline-score-dev-pilot/run.py'))
    inference=unpack(Path('outputs/v25/jobs/t0-acceptance-r1/run.py'))
    names=['metric_runtime.py','kaggle_runtime.py','evaluate_control_multiple_degs_mass.py',
        'extract_kl_ssim_mass.py','upstream_runtime.py','paired_metrics.py','refine_metrics.py',
        'ablation_metrics.py','codec_worker.py','offline_bootstrap_worker.py','wheels-expected.json',
        'stage_metric_cache.py','metric-cache-manifest.json']
    files={n:prior['files'][n] for n in names}
    files['t0_score_worker.py']=Path('scripts/v25/t0_score_worker.py').read_text()
    files['runlog.py']=Path('src/v25/engine/runlog.py').read_text()
    for name,source in files.items():
        if name.endswith('.py'): ast.parse(source,filename=name)
    spec={k:prior['spec'][k] for k in ['metric_pins','metric_sources','visqol','offline_bootstrap','metric_cache_manifest_sha256']}
    spec['offline_bootstrap']=dict(spec['offline_bootstrap'],account=account)
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    spec.update(job=job,account=account,kernel_ref=ref,code_commit=commit,
        items=inference['spec']['items'][:64],audio_result_hashes=inference['spec']['input_results'],
        t0_result_sha256=digest('outputs/v25/jobs/t0-acceptance-r1/collected/t0/result.json'),
        input_kernel_ref='lquangnhtt/sc203-v25-t0-acceptance-r1',
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()})
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code='''import base64,json,zlib,sys
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    bundle=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for name,source in bundle['files'].items():
        p=Path(name);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(source)
    sys.path.insert(0,str(Path.cwd()))
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(bundle['spec']['offline_bootstrap'])
    from stage_metric_cache import main as stage
    stage(bundle['spec'])
    from t0_score_worker import main
    main(bundle['spec'])
'''.replace('__BLOB__',blob)
    ast.parse(code)
    (folder/'run.py').write_text(code)
    sources=json.loads(Path('outputs/v25/jobs/t0-acceptance-r1/kernel-metadata.json').read_text())['kernel_sources']
    datasets=(['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'] if account=='lquangnhtt'
        else ['sirvesta128/sc203-v21-metric-cache-20261110','sirvesta128/sc203-v21-offline-wheels-20261110'])
    metadata=dict(id=ref,title=f'SC203 v25 T0 score r{args.attempt}',code_file='run.py',
        language='python',kernel_type='script',is_private=True,enable_gpu=False,enable_internet=False,
        dataset_sources=datasets,
        kernel_sources=sources+[spec['input_kernel_ref'],'lquangnhtt/sc203-v20-visqol-setup-2-localefix-20261110'])
    (folder/'kernel-metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
    manifest=dict(account=account,kernel_ref=ref,code_commit=commit,
        inputs=[dict(ref='lquangnhtt/sc203-v25-t0-acceptance-r1/t0/result.json',sha256=spec['t0_result_sha256'])],
        source_hashes=spec['source_hashes'],script_sha256=digest(folder/'run.py'),outputs=[],
        start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,created_utc=datetime.now(timezone.utc).isoformat(),
        status='PREPARED',failure_cause=None,timeout_s=10800,attempt=args.attempt,result_path='t0-score/result.json',
        collect_roots=['t0-score','offline-bootstrap','runtime-lock.json'])
    (folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(dict(job=job,n_pairs=64,gpu=False,script_bytes=len(code))))


if __name__=='__main__':
    main()
