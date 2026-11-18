"""Package committed TRAIN screens; never runs models or numerical code locally."""
import argparse
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zlib
sys.path[:0] = ['scripts/v25']
from prepare_t0 import unpack
from prepare_ear_pair import verified


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('separator', choices=['htdemucs','scnet_small','melband_kj'])
    parser.add_argument('--attempt', type=int, choices=[1,2,3], default=1)
    parser.add_argument('--refresh-prepared', action='store_true')
    args=parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    assert shutil.disk_usage('.').free>=50_000_000_000
    cp=Path('outputs/v29/cohorts/train24.json'); cohort=json.loads(cp.read_text())
    sp,sm,stage=verified('v29-train-stage-r1','v29-train-stage/result.json')
    assert stage['status']=='COMPLETE_V29_TRAIN_STAGING' and stage['cohort_sha256']==sha(cp)
    assert stage['source_ids']==cohort['source_ids'] and stage['n_sources']==24
    observed_path=Path('outputs/v29/provenance/separator_assets_observed.json')
    observed=json.loads(observed_path.read_text())
    assert observed['status']=='VERIFIED_V29_TRAIN_STAGE' and observed['assets']==stage['assets']
    assert observed['result_sha256']==sha(sp) and all(len(a['sha256'])==64 for a in observed['assets'])
    runtime,rm,rr=verified('k0-stage-lquangnhtt-r1','k0-stage/result.json')
    env_path=Path('outputs/v25/jobs/t6-vocals-train198-r1/collected/v25-vocals/environment.json')
    env=json.loads(env_path.read_text()); t6m=json.loads(env_path.parents[2].joinpath('manifest.json').read_text())
    assert t6m['status']=='COMPLETE' and any(o['path']==str(env_path) and o['sha256']==sha(env_path) for o in t6m['outputs'])
    t5p=Path('outputs/v25/jobs/t5-assets-r2/run.py'); t5=unpack(t5p)
    assert t5['spec']['demucs_checkpoints']==env['checkpoints']
    analysis_path=Path('outputs/v25/provenance/analysis_wheels_lquangnhtt.json')
    analysis=json.loads(analysis_path.read_text())
    assert analysis['private_verified'] and not analysis['sharing_changes'] and not analysis['error']
    assert analysis['archive_sha256']==t5['spec']['analysis_wheels']['archive_sha256']
    source_root=Path('outputs/v29/provenance/separator_sources')
    source_index=source_root/'source_index.json'
    sources=json.loads(source_index.read_text())
    for pin in sources:
        raw=(source_root/pin['target']).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==pin['sha256']
        assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==pin['github_blob_sha']
    files={'kaggle_runtime.py':t5['files']['kaggle_runtime.py'],
        'scnet/__init__.py':'', 'models/__init__.py':'', 'models/bs_roformer/__init__.py':''}
    local_sources={
        'separator_adapters.py':Path('scripts/v29/separator_adapters.py'),
        'train_screen_worker.py':Path('scripts/v29/train_screen_worker.py'),
        'scnet/SCNet.py':source_root/'scnet/SCNet.py',
        'scnet/separation.py':source_root/'scnet/separation.py',
        'scnet/utils.py':source_root/'scnet/utils.py',
        'scnet/apply.py':source_root/'scnet/apply_reference.py',
        'scnet/config.yaml':source_root/'scnet/config.yaml',
        'scnet/LICENSE.txt':source_root/'scnet/LICENSE.txt',
        'models/bs_roformer/mel_band_roformer.py':source_root/'roformer/mel_band_roformer.py',
        'models/bs_roformer/attend.py':source_root/'roformer/attend.py',
        'roformer/config.yaml':source_root/'roformer/config.yaml',
        'roformer/LICENSE.txt':source_root/'roformer/LICENSE.txt'}
    for name,path in local_sources.items():files[name]=path.read_text()
    for name,source in files.items():
        if name.endswith('.py'):ast.parse(source,filename=name)
    prereg=Path('docs/v29/PREREG_LOCALISATION.md')
    inputs=[cp,sp,observed_path,runtime,env_path,t5p,analysis_path,source_index,prereg,
        Path('docs/v29/REQUEST_v29.md'),Path('docs/v29/LEARNING_v29.md'),
        Path('docs/v29/TEST_SUBSET_RULING.md'),Path('docs/v29/TRAIN_IMPLEMENTATION.md'),
        Path('outputs/v28/provenance/demucs_weights_permission.json'),*local_sources.values()]
    for p in inputs:assert subprocess.check_output(['git','show','HEAD:'+str(p)])==p.read_bytes(),str(p)
    owner='lquangnhtt'; stem='v29-train-'+args.separator.replace('_','-')
    job=stem+f'-r{args.attempt}'; ref=owner+'/sc203-'+job
    if args.attempt>1:
        prior=Path('outputs/v25/jobs')/(stem+f'-r{args.attempt-1}')/'manifest.json'
        previous=json.loads(prior.read_text())
        assert previous['status']=='ERROR' and previous['end_utc'], 'Collect failed attempt before remedy'
        assert not (prior.parent/'collected/v29-train-screen/result.json').exists(), 'Do not rerun completed evidence'
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    spec=dict(job=job,kernel_ref=ref,account=owner,code_commit=commit,separator=args.separator,
        source_ids=cohort['source_ids'],cohort_sha256=sha(cp),stage_sha256=sha(sp),
        prereg_sha256=sha(prereg),runtime_sha256=sha(runtime),assets=stage['assets'],
        wheels=t5['spec']['wheels'],analysis_wheels=t5['spec']['analysis_wheels'],
        demucs_checkpoints=env['checkpoints'],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()})
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code=('import base64,json,sys,zlib\nfrom pathlib import Path\nBLOB="'+blob+'"\n'
        'if __name__=="__main__":\n'
        '    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n'
        '    for n,s in b["files"].items():\n'
        '        p=Path(n);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)\n'
        '    sys.path.insert(0,str(Path.cwd()))\n'
        '    from train_screen_worker import main\n    main(b["spec"])\n')
    ast.parse(code)
    folder=Path('outputs/v25/jobs')/job
    if args.refresh_prepared:
        old=json.loads((folder/'manifest.json').read_text())
        assert old['status']=='PREPARED' and not old['start_utc'] and not old.get('submission_commit')
        assert old['kernel_ref']==ref
    else:
        folder.mkdir(exist_ok=False)
    (folder/'run.py').write_text(code)
    metadata=dict(id=ref,title='SC203 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=True,enable_internet=False,dataset_sources=[analysis['ref']],
        kernel_sources=[sm['kernel_ref'],rm['kernel_ref'],t6m['kernel_ref']])
    assert all(k.startswith(owner+'/') for k in metadata['kernel_sources'])
    manifest=dict(account=owner,kernel_ref=ref,code_commit=commit,
        inputs=[dict(ref=str(p),sha256=sha(p)) for p in inputs],source_hashes=spec['source_hashes'],
        script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,
        gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=7200,
        attempt=args.attempt,created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='v29-train-screen/result.json',collect_roots=['v29-train-screen','runtime-lock.json'],
        source_ids=cohort['source_ids'],phase='train_selection',new_test_compute=False,
        v29_authority=str(prereg),scientific_split='train',separator=args.separator)
    for name,value in [('kernel-metadata.json',metadata),('manifest.json',manifest)]:
        (folder/name).write_text(json.dumps(value,indent=2)+'\n')
    print(json.dumps(dict(job=job,source_count=24,inputs_per_source=5,submitted=False)))


if __name__=='__main__': main()
