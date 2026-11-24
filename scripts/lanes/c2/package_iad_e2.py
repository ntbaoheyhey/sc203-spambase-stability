"""Package full E2 using exactly the science code that passed the real smoke."""
import argparse
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import subprocess
from account_pool_c2 import c2_guard
from frozen_training import derive_e2

ROOT=Path(__file__).resolve().parents[3]


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def package(job_id,account,shared_recipe):
    ref=account+'/sc203-'+job_id;c2_guard(account,ref)
    assert job_id.startswith('c2-iad-e2b-')
    folder=ROOT/'outputs/lanes/c2/jobs'/job_id;assert not folder.exists()
    base=ROOT/'outputs/lanes/c2/jobs/c2-iad-smoke-r2/run.py'
    shared_path=ROOT/shared_recipe;shared=json.loads(shared_path.read_text())
    script,spec=derive_e2(base.read_text(),shared)
    proof_path=ROOT/'outputs/lanes/c2/iad_smoke_verified_v33.json';proof=json.loads(proof_path.read_text())
    assert proof['train_200_step_smoke_complete'] and proof['code_commit']==shared['code_commit']
    c3_path=ROOT/shared['c3_data']['result_path'];release=json.loads(c3_path.read_text())
    assert sha(c3_path)==shared['manifest_sha256']
    assert release['status']=='COMPLETE' and not release['failures']
    assert len({row['source_id'] for row in release['rows']})==shared['recipe']['require_sources']
    assert release['n_complete']==release['n_requested']==len(release['rows'])
    assert all(row['split']=='POOL_TRAIN' and row['inner_split']=='train' for row in release['rows'])
    paths=[base,shared_path,proof_path,c3_path,Path(__file__),ROOT/'scripts/lanes/c2/frozen_training.py',
        ROOT/'scripts/lanes/c2/k0_wheel_runtime.py',ROOT/'outputs/lanes/c2/v33_runtime.json',
        ROOT/'outputs/lanes/c2/v33_budget.json',ROOT/'outputs/lanes/c2/iad_mechanics_verified_v33.json',
        ROOT/'docs/lanes/c2/REQUEST_C2_v33.md']
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    for path in paths:
        assert subprocess.check_output(['git','show',head+':'+str(path.relative_to(ROOT))],cwd=ROOT)==path.read_bytes()
    original=json.loads((base.parent/'manifest.json').read_text())
    folder.mkdir(parents=True);(folder/'run.py').write_text(script)
    pins={str(path.relative_to(ROOT)):sha(path) for path in paths}
    manifest=dict(lane='C2',purpose='iad-e2-full',data_scope='POOL_TRAIN',synthetic_only=False,
        authority_path='docs/lanes/c2/REQUEST_C2_v33.md',account=account,kernel_ref=ref,status='PREPARED',
        timeout_s=shared['server_timeout_s'],created_utc=datetime.now(timezone.utc).isoformat(),
        code_commit=shared['code_commit'],design_round=1,budget_bucket='E2b',
        budget_policy_path='outputs/lanes/c2/v33_budget.json',c3_data=shared['c3_data'],recipe=spec['recipe'],
        frozen_base_script_path=str(base.relative_to(ROOT)),frozen_base_script_sha256=sha(base),
        shared_recipe_path=str(shared_path.relative_to(ROOT)),smoke_proof_path=str(proof_path.relative_to(ROOT)),
        mechanics_proof_path='outputs/lanes/c2/iad_mechanics_verified_v33.json',
        runtime_transport='k0-individual-wheels',runtime_bootstrap_path='scripts/lanes/c2/k0_wheel_runtime.py',
        collect_roots=['iad-train'],result_path='iad-train/result.json',script_sha256=sha(folder/'run.py'),
        science_source_hashes={name:value for name,value in original['source_hashes'].items()
                               if name.startswith(('src/lanes/c2/iad/','tests/lanes/c2/test_iad'))},
        source_hashes=pins,inputs=[dict(ref=name,sha256=value) for name,value in pins.items()])
    (folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    metadata=dict(id=ref,title=ref.split('/')[1],code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=True,enable_internet=True,dataset_sources=[],competition_sources=[],
        kernel_sources=['aajayagh/sc203-v25-k0-stage-aajayagh-r1',shared['c3_data']['kernel_ref']])
    (folder/'kernel-metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
    print(json.dumps(dict(ref=ref,folder=str(folder.relative_to(ROOT)),script_sha256=manifest['script_sha256'])))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('job_id');parser.add_argument('--account',default='hngnguynqucc')
    parser.add_argument('--shared-recipe',default='outputs/lanes/c2/shared_e2_recipe_v33.json')
    args=parser.parse_args();package(args.job_id,args.account,args.shared_recipe)
