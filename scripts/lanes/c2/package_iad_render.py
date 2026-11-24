"""Prepare a private GPU render after a full paired recipe and checkpoint exist."""
import argparse
import base64
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib
from account_pool_c2 import c2_guard
from render_contract import validate_training,validate_dev

ROOT=Path(__file__).resolve().parents[3]


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def package(args):
    c2_guard(args.account,args.account+'/sc203-'+args.job_id)
    assert args.job_id.startswith('c2-iad-render-')
    folder=ROOT/'outputs/lanes/c2/jobs'/args.job_id;assert not folder.exists()
    train_folder=(ROOT/args.training_job).resolve()
    assert train_folder.parent==ROOT/'outputs/lanes/c2/jobs'
    train_path=train_folder/'manifest.json';train=json.loads(train_path.read_text())
    result_path=train_folder/'collected'/train['result_path'];result=json.loads(result_path.read_text())
    shared_path=ROOT/args.shared_recipe;shared=json.loads(shared_path.read_text())
    validate_training(train,result,shared)
    dev_path=ROOT/args.dev_result;dev=json.loads(dev_path.read_text())
    validate_dev(dev,train['c3_data']['split_lock_sha256'])
    assert 0<=args.row_start<len(dev['rows']) and 0<args.row_count<=len(dev['rows'])-args.row_start
    assert 0<args.timeout<=3600
    membership=ROOT/args.membership
    from importlib.util import spec_from_file_location,module_from_spec
    module_spec=spec_from_file_location('c3_request',ROOT/'src/lanes/c2/iad/c3_request.py')
    request=module_from_spec(module_spec);module_spec.loader.exec_module(request)
    canonical=request.load_membership(membership,sha(membership))
    for row in dev['rows']:
        assert all(row.get(key)==value for key,value in canonical[row['row_id']].items())
    source=ROOT/'src/lanes/c2/iad';paths=sorted(source.rglob('*.py'))
    files={'iad/'+path.relative_to(source).as_posix():path.read_text() for path in paths}
    license_path=source/'vendor/LICENSE';paths.append(license_path);files['iad/vendor/LICENSE']=license_path.read_text()
    files['DEV_FIT_rows.jsonl']=membership.read_text()
    binding=ROOT/'scripts/lanes/c2/bind_latent_release.py';paths.append(binding)
    files['bind_latent_release.py']=binding.read_text()
    if train['c3_data'].get('mounted_result_sha256'):
        from bind_latent_release import validate_projection
        selected_path=ROOT/train['c3_data']['result_path']
        mounted_path=ROOT/train['c3_data']['mounted_result_path'];paths.append(mounted_path)
        assert sha(mounted_path)==train['c3_data']['mounted_result_sha256']
        validate_projection(json.loads(selected_path.read_text()),json.loads(mounted_path.read_text()))
        files['C3_TRAIN_manifest.json']=selected_path.read_text()
    worker=ROOT/'scripts/lanes/c2/iad_render_worker.py'
    bootstrap=ROOT/'scripts/lanes/c2/k0_wheel_runtime.py';gpu=ROOT/'scripts/lanes/c2/gpu_preflight.py'
    runtime_path=ROOT/'outputs/lanes/c2/v33_runtime.json'
    budget_path=ROOT/'outputs/lanes/c2/v33_budget.json'
    paths += [train_path,result_path,shared_path,dev_path,membership,worker,bootstrap,gpu,runtime_path,
              budget_path,ROOT/'scripts/lanes/c2/render_contract.py',Path(__file__),
              ROOT/'docs/lanes/c2/REQUEST_C2_v33.md',ROOT/train['c3_data']['result_path']]
    ref=args.account+'/sc203-'+args.job_id
    kernels=['aajayagh/sc203-v25-k0-stage-aajayagh-r1',train['kernel_ref'],train['c3_data']['kernel_ref'],args.dev_ref]
    latent=None
    if train['recipe']['latent_source']=='sonic':
        assert args.latent_result and args.latent_ref
        latent_path=ROOT/args.latent_result;release=json.loads(latent_path.read_text());paths.append(latent_path)
        assert release['status']=='COMPLETE' and not release['failures'] and not release['remaining_ids']
        assert all(item['split']=='DEV_FIT' for item in release['items'])
        assert release['contract_sha256']==train['recipe']['latent_contract_sha256']
        latent=dict(kernel_ref=args.latent_ref,result_sha256=sha(latent_path),
                    contract_sha256=release['contract_sha256'])
        kernels.append(args.latent_ref)
    elif args.latent_result or args.latent_ref:
        raise ValueError('Oracle render must not accept unused practical latent inputs')
    commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    for path in paths:
        assert path.resolve().is_relative_to(ROOT)
        assert subprocess.check_output(['git','show',commit+':'+str(path.relative_to(ROOT))],cwd=ROOT)==path.read_bytes()
    spec=dict(kernel_ref=ref,code_commit=commit,runtime=json.loads(runtime_path.read_text()),
        training=dict(kernel_ref=train['kernel_ref'],checkpoint_sha256=result['checkpoint_sha256'],
            steps=result['step'],latent_source=result['latent_source'],manifest_sha256=train['c3_data']['result_sha256'],
            c3_data=train['c3_data'],
            manifest_relative=('c3-v33-waveforms' if result['latent_source']=='oracle' else 'c3-v33-latents')+'/result.json'),
        dev=dict(kernel_ref=args.dev_ref,result_sha256=sha(dev_path),split_lock_sha256=dev['split_lock_sha256']),
        latent=latent,membership_sha256=sha(membership),profile=args.profile,
        strengths=[0,0.25,0.5,0.75,1],row_start=args.row_start,row_count=args.row_count,
        embedded_hashes={name:hashlib.sha256(body.encode()).hexdigest() for name,body in files.items()})
    packed=base64.b64encode(zlib.compress(json.dumps(files).encode())).decode()
    script='import base64,json,zlib\nFILES=json.loads(zlib.decompress(base64.b64decode('+repr(packed)+')))\n'
    script+='SPEC=json.loads('+repr(json.dumps(spec))+')\n'+bootstrap.read_text()+'\n'+gpu.read_text()+'\n'+worker.read_text()+'\nmain_render(SPEC,FILES)\n'
    folder.mkdir(parents=True);(folder/'run.py').write_text(script)
    pins={str(path.relative_to(ROOT)):sha(path) for path in paths}
    manifest=dict(lane='C2',purpose='iad-render',data_scope='DEV_FIT',
        authority_path='docs/lanes/c2/REQUEST_C2_v33.md',account=args.account,kernel_ref=ref,status='PREPARED',
        timeout_s=args.timeout,created_utc=datetime.now(timezone.utc).isoformat(),code_commit=commit,
        design_round=train['design_round'],budget_bucket='render_eval',budget_policy_path=str(budget_path.relative_to(ROOT)),
        runtime_transport='k0-individual-wheels',runtime_bootstrap_path=str(bootstrap.relative_to(ROOT)),
        training_manifest_path=str(train_path.relative_to(ROOT)),training_result_path=str(result_path.relative_to(ROOT)),
        shared_recipe_path=str(shared_path.relative_to(ROOT)),dev_result_path=str(dev_path.relative_to(ROOT)),
        dev_ref=args.dev_ref,latent_ref=args.latent_ref,collect_roots=['iad-render','iad-render-runtime','iad-train'],
        result_path='iad-render-runtime/result.json',script_sha256=sha(folder/'run.py'),source_hashes=pins,
        inputs=[dict(ref=name,sha256=value) for name,value in pins.items()])
    (folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    metadata=dict(id=ref,title=ref.split('/')[1],code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=True,enable_internet=True,dataset_sources=[],competition_sources=[],
        kernel_sources=list(dict.fromkeys(kernels)))
    (folder/'kernel-metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
    print(json.dumps(dict(ref=ref,folder=str(folder.relative_to(ROOT)))))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('job_id');p.add_argument('--account',default='hngnguynqucc')
    for name in ('training-job','shared-recipe','dev-result','dev-ref','membership'):
        p.add_argument('--'+name,required=True)
    p.add_argument('--latent-result');p.add_argument('--latent-ref');p.add_argument('--row-start',type=int,default=0)
    p.add_argument('--row-count',type=int,required=True);p.add_argument('--timeout',type=int,default=1800)
    p.add_argument('--profile',choices=['fast','full'],default='fast');package(p.parse_args())
