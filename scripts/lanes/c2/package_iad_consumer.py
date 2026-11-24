"""Package a CPU NCT consumer; no submission or numerical work on this host."""
import argparse
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib
from account_pool_c2 import c2_guard

ROOT=Path(__file__).resolve().parents[3]


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def package(job_id,account,shared_recipe=None):
    c2_guard(account,account+'/sc203-'+job_id)
    assert job_id.startswith('c2-iad-consumer-')
    folder=ROOT/'outputs/lanes/c2/jobs'/job_id
    assert not folder.exists(), 'Never overwrite prior evidence'
    source=ROOT/'src/lanes/c2/iad'
    paths=sorted(source.rglob('*.py'))
    files={'iad/'+path.relative_to(source).as_posix():path.read_text() for path in paths}
    for name in ('test_iad.py','test_iad_render.py','test_iad_nct.py'):
        path=ROOT/'tests/lanes/c2'/name;paths.append(path);files[name]=path.read_text()
    license_path=source/'vendor/LICENSE';paths.append(license_path)
    files['iad/vendor/LICENSE']=license_path.read_text()
    binding=ROOT/'scripts/lanes/c2/bind_latent_release.py';paths.append(binding)
    files['bind_latent_release.py']=binding.read_text()
    runtime_path=ROOT/'outputs/lanes/c2/v33_runtime.json'
    release_path=ROOT/'outputs/lanes/c2/c3_latent8_v33/result.json'
    release=json.loads(release_path.read_text())
    data=dict(kernel_ref='vanthinhh/sc203-c3-v33-latent8-r2',split='POOL_TRAIN',
              result_path=str(release_path.relative_to(ROOT)),result_sha256=sha(release_path),
              split_lock_sha256=release['split_lock_sha256'],contract_sha256=release['contract_sha256'])
    shared=None
    if shared_recipe:
        from sonic_training_contract import validate_shared
        shared_path=ROOT/shared_recipe;shared=json.loads(shared_path.read_text());paths.append(shared_path)
        smoke_path=ROOT/'outputs/lanes/c2/shared_smoke_recipe_v33.json';paths.append(smoke_path)
        data=shared['c3_data'];release_path=ROOT/data['result_path'];release=json.loads(release_path.read_text())
        validate_shared(shared,release,json.loads(smoke_path.read_text())['recipe'])
        assert sha(release_path)==data['result_sha256']
        paths.append(ROOT/'scripts/lanes/c2/sonic_training_contract.py')
        if data.get('mounted_result_sha256'):
            from bind_latent_release import validate_projection
            mounted_path=ROOT/data['mounted_result_path'];paths.append(mounted_path)
            assert sha(mounted_path)==data['mounted_result_sha256']
            validate_projection(release,json.loads(mounted_path.read_text()))
            files['C3_TRAIN_manifest.json']=release_path.read_text()
    bootstrap=ROOT/'scripts/lanes/c2/k0_wheel_runtime.py'
    worker=ROOT/'scripts/lanes/c2/iad_consumer_worker.py'
    paths += [runtime_path,release_path,bootstrap,worker,Path(__file__),
              ROOT/'docs/lanes/c2/REQUEST_C2_v33.md']
    paths += sorted(release_path.parent.glob('items/*/record.json'))
    commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    for path in paths:
        assert subprocess.check_output(['git','show',commit+':'+str(path.relative_to(ROOT))],cwd=ROOT)==path.read_bytes()
    expected_sources=len({str(row['source_id']) for row in release['items']})
    spec=dict(runtime=json.loads(runtime_path.read_text()),c3_data=data,code_commit=commit,
              expected_sources=expected_sources,expected_rows=len(release['items']),
              embedded_hashes={name:hashlib.sha256(body.encode()).hexdigest() for name,body in files.items()})
    packed=base64.b64encode(zlib.compress(json.dumps(files).encode())).decode()
    script='import base64,json,zlib\nFILES=json.loads(zlib.decompress(base64.b64decode('+repr(packed)+')))\n'
    script+='SPEC=json.loads('+repr(json.dumps(spec))+')\n'+bootstrap.read_text()+'\n'+worker.read_text()+'\nmain_consumer(SPEC,FILES)\n'
    folder.mkdir(parents=True);(folder/'run.py').write_text(script)
    ref=account+'/sc203-'+job_id
    pins={str(path.relative_to(ROOT)):sha(path) for path in paths}
    manifest=dict(lane='C2',purpose='iad-consumer',data_scope='POOL_TRAIN',synthetic_only=False,
        authority_path='docs/lanes/c2/REQUEST_C2_v33.md',account=account,kernel_ref=ref,status='PREPARED',
        timeout_s=1800,created_utc=datetime.now(timezone.utc).isoformat(),code_commit=commit,
        real_data_model_calls=0,quality_metrics_computed=0,c3_data=data,
        shared_recipe_path=shared_recipe,expected_sources=expected_sources,expected_rows=len(release['items']),
        runtime_transport='k0-individual-wheels',runtime_bootstrap_path=str(bootstrap.relative_to(ROOT)),
        collect_roots=['iad-consumer'],result_path='iad-consumer/result.json',
        script_sha256=sha(folder/'run.py'),source_hashes=pins,
        inputs=[dict(ref=path,sha256=value) for path,value in pins.items()])
    (folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    metadata=dict(id=ref,title=ref.split('/')[1],code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[],competition_sources=[],
        kernel_sources=['aajayagh/sc203-v25-k0-stage-aajayagh-r1',data['kernel_ref']])
    (folder/'kernel-metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
    print(json.dumps(dict(ref=ref,folder=str(folder.relative_to(ROOT)),script_sha256=manifest['script_sha256'])))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('job_id');parser.add_argument('--account',default='sirvesta128')
    parser.add_argument('--shared-recipe')
    args=parser.parse_args();package(args.job_id,args.account,args.shared_recipe)
