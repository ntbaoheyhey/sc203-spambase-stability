"""Prepare immutable private IAD jobs; packaging performs no numerical work or save."""
import argparse
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib

from account_pool_c2 import c2_guard

ROOT = Path(__file__).resolve().parents[3]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def package(mode, job_id, account, timeout_s, code_commit=None):
    c2_guard(account, account+'/sc203-'+job_id)
    assert mode in ('mechanics','train') and job_id.startswith('c2-iad-')
    folder = ROOT/'outputs/lanes/c2/jobs'/job_id
    assert not folder.exists(), 'Never replace prior attempt evidence'
    source_root = ROOT/'src/lanes/c2/iad'
    if mode == 'train':
        assert code_commit and len(code_commit)==40
        names=subprocess.check_output(['git','ls-tree','-r','--name-only',code_commit,'src/lanes/c2/iad'],cwd=ROOT,text=True).splitlines()
        paths=[ROOT/name for name in names if name.endswith('.py')]
    else:
        paths = sorted(source_root.rglob('*.py'))
    test = ROOT/'tests/lanes/c2/test_iad.py'
    files = {'iad/'+p.relative_to(source_root).as_posix():p.read_text() for p in paths}
    files['test_iad.py']=test.read_text()
    paths.append(test)
    if mode == 'mechanics':
        render_test=ROOT/'tests/lanes/c2/test_iad_render.py'
        if render_test.exists():
            files['test_iad_render.py']=render_test.read_text();paths.append(render_test)
        license_path=source_root/'vendor/LICENSE'
        if license_path.exists():
            files['iad/vendor/LICENSE']=license_path.read_text();paths.append(license_path)
    worker = ROOT/'scripts/lanes/c2/iad_worker.py'
    runtime_path = ROOT/'outputs/lanes/c2/v33_runtime.json'
    runtime = json.loads(runtime_path.read_text())
    spec = dict(mode=mode,output_name='iad-'+mode,runtime=runtime,
                embedded_hashes={name:hashlib.sha256(body.encode()).hexdigest() for name,body in files.items()})
    paths += [worker,runtime_path,ROOT/'docs/lanes/c2/IAD_DESIGN.md',ROOT/'docs/lanes/c2/REQUEST_C2_v33.md']
    ref=account+'/sc203-'+job_id
    manifest=dict(lane='C2',purpose='iad-'+mode,data_scope='NONE' if mode=='mechanics' else 'POOL_TRAIN',
                  synthetic_only=mode=='mechanics',authority_path='docs/lanes/c2/REQUEST_C2_v33.md',
                  account=account,kernel_ref=ref,status='PREPARED',timeout_s=timeout_s,
                  created_utc=datetime.now(timezone.utc).isoformat(),
                  offline_wheels_ref=runtime['dataset_ref'],collect_roots=[spec['output_name']],
                  result_path=spec['output_name']+'/result.json')
    sources=['aajayagh/sc203-v25-k0-stage-aajayagh-r1']
    if mode == 'train':
        assert code_commit and len(code_commit)==40
        for path in paths:
            relative=str(path.relative_to(ROOT))
            assert subprocess.check_output(['git','show',code_commit+':'+relative],cwd=ROOT)==path.read_bytes(), relative
        c3_path=ROOT/'outputs/lanes/c2/c3_stage8_v33.json'
        c3=json.loads(c3_path.read_text())
        assert c3['status']=='COMPLETE' and c3['n_complete']==8
        data=dict(kernel_ref='vanthinhh/sc203-c3-v33-stage8-r1',split='POOL_TRAIN',
                  result_path=str(c3_path.relative_to(ROOT)),result_sha256=sha(c3_path),
                  split_lock_sha256=c3['split_lock_sha256'])
        recipe=dict(no_x=False,latent_source='oracle',steps=200,frames=96,halo_frames=16,width=32,
                    accumulation=4,lr=1e-4,seed=20333,precision='fp32',gradient_checkpointing=True,
                    disable_cudnn=False,save_every=50,session_seconds=timeout_s-180,
                    run_gpu_hours=10,resume=None,resume_sha256=None,require_sources=8,probe_sources=8)
        spec.update(c3_data=data,recipe=recipe,code_commit=code_commit)
        manifest.update(c3_data=data,recipe=recipe,code_commit=code_commit,design_round=1,budget_bucket='E2b',
                        budget_policy_path='outputs/lanes/c2/v33_budget.json',
                        mechanics_proof_path='outputs/lanes/c2/iad_mechanics_verified_v33.json')
        paths += [c3_path,ROOT/manifest['budget_policy_path'],ROOT/manifest['mechanics_proof_path']]
        sources.append(data['kernel_ref'])
    compressed=base64.b64encode(zlib.compress(json.dumps(files).encode())).decode()
    script='import base64,json,zlib\nFILES=json.loads(zlib.decompress(base64.b64decode('+repr(compressed)+')))\n'
    script+='SPEC=json.loads('+repr(json.dumps(spec))+')\n'+worker.read_text()+'\nmain(SPEC,FILES)\n'
    folder.mkdir(parents=True)
    (folder/'run.py').write_text(script)
    manifest.update(script_sha256=sha(folder/'run.py'),
                    source_hashes={str(p.relative_to(ROOT)):sha(p) for p in paths},
                    inputs=[dict(ref=str(p.relative_to(ROOT)),sha256=sha(p)) for p in paths])
    (folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    metadata=dict(id=ref,title=ref.split('/')[1],code_file='run.py',language='python',kernel_type='script',
                  is_private=True,enable_gpu=mode=='train',enable_internet=False,
                  dataset_sources=[runtime['dataset_ref']],kernel_sources=sources,competition_sources=[])
    (folder/'kernel-metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
    print(json.dumps(dict(folder=str(folder.relative_to(ROOT)),ref=ref,mode=mode,script_sha256=manifest['script_sha256'])))


if __name__ == '__main__':
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['mechanics','train'])
    parser.add_argument('job_id');parser.add_argument('--account',default='sirvesta128')
    parser.add_argument('--timeout',type=int,default=1800);parser.add_argument('--code-commit')
    args=parser.parse_args()
    package(args.mode,args.job_id,args.account,args.timeout,args.code_commit)
