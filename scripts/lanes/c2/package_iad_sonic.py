"""Package a pinned paired E3 round, optionally continuing its exact checkpoint."""
import argparse
import base64
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib
from account_pool_c2 import c2_guard
from sonic_training_contract import validate_shared,validate_resume

ROOT=Path(__file__).resolve().parents[3]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def package(args):
    ref=args.account+'/sc203-'+args.job_id;c2_guard(args.account,ref)
    assert args.job_id.startswith('c2-iad-e3-')
    folder=ROOT/'outputs/lanes/c2/jobs'/args.job_id;assert not folder.exists()
    shared_path=ROOT/args.shared_recipe;shared=json.loads(shared_path.read_text())
    data=shared['c3_data'];release_path=ROOT/data['result_path'];release=json.loads(release_path.read_text())
    smoke_path=ROOT/'outputs/lanes/c2/shared_smoke_recipe_v33.json';smoke=json.loads(smoke_path.read_text())
    validate_shared(shared,release,smoke['recipe']);assert sha(release_path)==data['result_sha256']
    binding=ROOT/'scripts/lanes/c2/bind_latent_release.py'
    extra_paths=[binding]
    if data.get('mounted_result_sha256'):
        from bind_latent_release import validate_projection
        mounted_path=ROOT/data['mounted_result_path'];extra_paths.append(mounted_path)
        assert sha(mounted_path)==data['mounted_result_sha256']
        validate_projection(release,json.loads(mounted_path.read_text()))
    proof_path=ROOT/'outputs/lanes/c2/iad_nct_verified_v33.json';proof=json.loads(proof_path.read_text())
    assert proof['status']=='VERIFIED_IAD_NCT_CONSUMER' and proof['tests_passed']==12
    source=ROOT/'src/lanes/c2/iad';paths=sorted(source.rglob('*.py'))
    license=source/'vendor/LICENSE';paths.append(license)
    files={'iad/'+path.relative_to(source).as_posix():path.read_text() for path in paths}
    files['bind_latent_release.py']=binding.read_text()
    if data.get('mounted_result_sha256'):files['C3_TRAIN_manifest.json']=release_path.read_text()
    for name in ('test_iad.py','test_iad_render.py','test_iad_nct.py'):
        path=ROOT/'tests/lanes/c2'/name;paths.append(path);files[name]=path.read_text()
    for path in paths:
        relative=str(path.relative_to(ROOT))
        assert sha(path)==proof['source_hashes'][relative]
        assert subprocess.check_output(['git','show',shared['code_commit']+':'+relative],cwd=ROOT)==path.read_bytes()
    consumer_folder=(ROOT/args.consumer_job).resolve()
    assert consumer_folder.parent==ROOT/'outputs/lanes/c2/jobs'
    consumer_path=consumer_folder/'manifest.json';consumer=json.loads(consumer_path.read_text())
    consumer_result_path=consumer_folder/'collected'/consumer['result_path']
    consumer_result=json.loads(consumer_result_path.read_text())
    from sonic_training_contract import validate_consumer
    validate_consumer(consumer,consumer_result,shared)
    for entry in consumer['outputs']:
        assert sha(ROOT/entry['path'])==entry['sha256']
    for path in paths:
        assert consumer['source_hashes'][str(path.relative_to(ROOT))]==sha(path)
    extra_paths += [consumer_path,consumer_result_path]
    validation=ROOT/'scripts/lanes/c2/iad_worker.py';files['validation_worker.py']=validation.read_text()
    worker=ROOT/'scripts/lanes/c2/iad_sonic_worker.py';runtime=ROOT/'outputs/lanes/c2/v33_runtime.json'
    bootstrap=ROOT/'scripts/lanes/c2/k0_wheel_runtime.py';gpu=ROOT/'scripts/lanes/c2/gpu_preflight.py'
    paths += extra_paths+[validation,worker,runtime,bootstrap,gpu,shared_path,release_path,proof_path,smoke_path,Path(__file__),
        ROOT/'scripts/lanes/c2/sonic_training_contract.py',ROOT/'scripts/lanes/c2/authority_c2.py',
        ROOT/'outputs/lanes/c2/v33_budget.json',ROOT/'docs/lanes/c2/REQUEST_C2_v33.md']
    resume=None;resume_paths={}
    if args.resume_job:
        prior=(ROOT/args.resume_job).resolve();assert prior.parent==ROOT/'outputs/lanes/c2/jobs'
        previous_path=prior/'manifest.json';previous=json.loads(previous_path.read_text())
        result_path=prior/'collected'/previous['result_path'];result=json.loads(result_path.read_text())
        resume=validate_resume(previous,result,shared);paths += [previous_path,result_path]
        resume_paths=dict(resume_manifest_path=str(previous_path.relative_to(ROOT)),resume_result_path=str(result_path.relative_to(ROOT)))
    commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    for path in paths:
        assert subprocess.check_output(['git','show',commit+':'+str(path.relative_to(ROOT))],cwd=ROOT)==path.read_bytes()
    spec=dict(code_commit=shared['code_commit'],recipe=shared['recipe'],c3_data=data,resume=resume,
        runtime=json.loads(runtime.read_text()),embedded_hashes={name:hashlib.sha256(body.encode()).hexdigest() for name,body in files.items()})
    packed=base64.b64encode(zlib.compress(json.dumps(files).encode())).decode()
    script='import base64,json,zlib\nFILES=json.loads(zlib.decompress(base64.b64decode('+repr(packed)+')))\n'
    script+='SPEC=json.loads('+repr(json.dumps(spec))+')\n'+bootstrap.read_text()+'\n'+gpu.read_text()+'\n'+worker.read_text()+'\nmain_sonic(SPEC,FILES)\n'
    folder.mkdir();(folder/'run.py').write_text(script)
    pins={str(path.relative_to(ROOT)):sha(path) for path in paths}
    manifest=dict(lane='C2',purpose='iad-e3-train',data_scope='POOL_TRAIN',account=args.account,kernel_ref=ref,
        status='PREPARED',authority_path='docs/lanes/c2/REQUEST_C2_v33.md',timeout_s=shared['server_timeout_s'],
        created_utc=datetime.now(timezone.utc).isoformat(),code_commit=shared['code_commit'],design_round=1,
        budget_bucket='E3_round1',budget_policy_path='outputs/lanes/c2/v33_budget.json',c3_data=data,recipe=shared['recipe'],
        shared_recipe_path=str(shared_path.relative_to(ROOT)),nct_proof_path=str(proof_path.relative_to(ROOT)),
        smoke_recipe_path=str(smoke_path.relative_to(ROOT)),resume_from=resume,**resume_paths,
        consumer_manifest_path=str(consumer_path.relative_to(ROOT)),
        consumer_result_path=str(consumer_result_path.relative_to(ROOT)),
        runtime_transport='k0-individual-wheels',runtime_bootstrap_path=str(bootstrap.relative_to(ROOT)),
        collect_roots=['iad-train'],result_path='iad-train/result.json',script_sha256=sha(folder/'run.py'),
        source_hashes=pins,inputs=[dict(ref=name,sha256=value) for name,value in pins.items()])
    (folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    kernels=['aajayagh/sc203-v25-k0-stage-aajayagh-r1',data['kernel_ref']]
    if resume:kernels.append(resume['kernel_ref'])
    metadata=dict(id=ref,title=ref.split('/')[1],code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=True,enable_internet=True,dataset_sources=[],competition_sources=[],kernel_sources=kernels)
    (folder/'kernel-metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
    print(json.dumps(dict(ref=ref,script_sha256=manifest['script_sha256'])))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('job_id');p.add_argument('--account',default='hngnguynqucc')
    p.add_argument('--shared-recipe',required=True);p.add_argument('--consumer-job',required=True)
    p.add_argument('--resume-job');package(p.parse_args())
