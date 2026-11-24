"""Package a Kaggle CPU checkpoint readback; never load tensors on the host."""
import argparse
import base64
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib
from account_pool_c2 import c2_guard

ROOT=Path(__file__).resolve().parents[3]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def package(job_id):
    account='hngnguynqucc';ref=account+'/sc203-'+job_id;c2_guard(account,ref)
    assert job_id.startswith('c2-iad-checkpoint-')
    folder=ROOT/'outputs/lanes/c2/jobs'/job_id;assert not folder.exists()
    source=ROOT/'src/lanes/c2/iad';paths=sorted(source.rglob('*.py'))
    files={'iad/'+p.relative_to(source).as_posix():p.read_text() for p in paths}
    license=source/'vendor/LICENSE';paths.append(license);files['iad/vendor/LICENSE']=license.read_text()
    training=ROOT/'outputs/lanes/c2/jobs/c2-iad-smoke-r2'
    job_path=training/'manifest.json';job=json.loads(job_path.read_text());assert job['status']=='COMPLETE'
    result_path=training/'collected/iad-train/result.json';result=json.loads(result_path.read_text())
    recipe_path=training/'collected/iad-train/recipe.json';recipe=json.loads(recipe_path.read_text())
    proof_path=ROOT/'outputs/lanes/c2/iad_smoke_verified_v33.json';proof=json.loads(proof_path.read_text())
    assert proof['result_sha256']==sha(result_path) and proof['train_200_step_smoke_complete']
    assert result['checkpoint_sha256']==proof['checkpoint_sha256']
    bootstrap=ROOT/'scripts/lanes/c2/k0_wheel_runtime.py'
    worker=ROOT/'scripts/lanes/c2/iad_checkpoint_worker.py'
    runtime=ROOT/'outputs/lanes/c2/v33_runtime.json'
    paths += [job_path,result_path,recipe_path,proof_path,bootstrap,worker,runtime,Path(__file__),
              ROOT/'scripts/lanes/c2/authority_c2.py',ROOT/'docs/lanes/c2/REQUEST_C2_v33.md']
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    for path in paths:
        assert subprocess.check_output(['git','show',head+':'+str(path.relative_to(ROOT))],cwd=ROOT)==path.read_bytes()
    spec=dict(code_commit=head,runtime=json.loads(runtime.read_text()),recipe=recipe,
        checkpoint_sha256=result['checkpoint_sha256'],step=result['step'],fixed_probe_before=result['fixed_probe_before'],
        embedded_hashes={name:hashlib.sha256(body.encode()).hexdigest() for name,body in files.items()})
    packed=base64.b64encode(zlib.compress(json.dumps(files).encode())).decode()
    script='import base64,json,zlib\nFILES=json.loads(zlib.decompress(base64.b64decode('+repr(packed)+')))\n'
    script+='SPEC=json.loads('+repr(json.dumps(spec))+')\n'+bootstrap.read_text()+'\n'+worker.read_text()+'\nmain_checkpoint(SPEC,FILES)\n'
    folder.mkdir();(folder/'run.py').write_text(script)
    pins={str(path.relative_to(ROOT)):sha(path) for path in paths}
    manifest=dict(lane='C2',purpose='iad-checkpoint',data_scope='NONE',account=account,kernel_ref=ref,
        status='PREPARED',authority_path='docs/lanes/c2/REQUEST_C2_v33.md',timeout_s=900,
        created_utc=datetime.now(timezone.utc).isoformat(),code_commit=head,real_data_model_calls=0,
        quality_metrics_computed=0,training_ref=job['kernel_ref'],training_manifest_path=str(job_path.relative_to(ROOT)),
        smoke_proof_path=str(proof_path.relative_to(ROOT)),checkpoint_sha256=result['checkpoint_sha256'],
        runtime_transport='k0-individual-wheels',runtime_bootstrap_path=str(bootstrap.relative_to(ROOT)),
        collect_roots=['iad-checkpoint'],result_path='iad-checkpoint/result.json',script_sha256=sha(folder/'run.py'),
        source_hashes=pins,inputs=[dict(ref=name,sha256=value) for name,value in pins.items()])
    (folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    metadata=dict(id=ref,title=ref.split('/')[1],code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[],competition_sources=[],
        kernel_sources=['aajayagh/sc203-v25-k0-stage-aajayagh-r1',job['kernel_ref']])
    (folder/'kernel-metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
    print(json.dumps(dict(ref=ref,script_sha256=manifest['script_sha256'])))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('job_id');package(parser.parse_args().job_id)
