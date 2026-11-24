"""Verify small collected receipts against the exact private remote version."""
import argparse
from datetime import datetime, timezone
import fcntl
import hashlib
import json
from pathlib import Path
import subprocess
from guards import check_local, ROOT, job_folder, require
from kaggle_access import authenticate


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify(folder):
    check_local(ROOT)
    folder=job_folder(ROOT,Path(folder));manifest=json.loads((folder/'manifest.json').read_text())
    require(manifest['status']=='COMPLETE' and manifest.get('end_utc') and manifest.get('private_verified'),
            'Job is not collected COMPLETE/private')
    require(sha(folder/'run.py')==manifest['script_sha256'],'Local packaged source changed')
    raw=subprocess.check_output(['git','show',manifest['submission_commit']+':'+str(folder/'run.py')])
    require(hashlib.sha256(raw).hexdigest()==manifest['script_sha256'],'Submitted commit source mismatch')
    from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest
    api=authenticate(manifest['account']);req=ApiGetKernelRequest()
    req.user_name,req.kernel_slug=manifest['kernel_ref'].split('/')
    with api.build_kaggle_client() as client:
        remote=client.kernels.kernels_api_client.get_kernel(req)
    require(remote.metadata.is_private,'Remote kernel is not private')
    require(remote.metadata.current_version_number==manifest['version'],'Remote version changed')
    require(hashlib.sha256(remote.blob.source.encode()).hexdigest()==manifest['script_sha256'],
            'Remote source differs from committed script')
    for pin in manifest['outputs']:
        path=Path(pin['path']);path.resolve().relative_to((folder/'collected').resolve())
        require(sha(path)==pin['sha256'] and path.stat().st_size==pin['bytes'],'Collected output hash mismatch')
    path=folder/'collected'/manifest['result_path'];result=json.loads(path.read_text())
    require(any(p['path']==str(path) and p['sha256']==sha(path) for p in manifest['outputs']),
            'Worker result is not in collection receipt')
    require(result['status'].startswith('COMPLETE') and result.get('all_pass') is True,'Worker did not pass')
    require(result['source_hashes']==manifest['source_hashes'],'Worker source binding changed')
    proof=dict(utc=datetime.now(timezone.utc).isoformat(),all_pass=True,account=manifest['account'],kernel_ref=manifest['kernel_ref'],
        version=manifest['version'],script_sha256=manifest['script_sha256'],result_sha256=sha(path),
        result_path=str(path),submission_commit=manifest['submission_commit'],
        phase=manifest['authority']['phase'],private_verified=True,source_hashes=result['source_hashes'],
        local_scientific_compute=False,local_audio_reads=0)
    if manifest['authority']['phase']=='bootstrap':
        require(result['account']==manifest['account'],'Bootstrap account mismatch')
        require(result.get('gpus') and result.get('model_calls')==0 and result.get('audio_reads')==0,
                'Invalid bootstrap scope')
        name=manifest['account']+'_bootstrap_verified.json'
    else:
        name=folder.name+'_verified.json'
    dest=Path('outputs/lanes/c4/provenance')/name
    dest.write_text(json.dumps(proof,indent=2)+'\n')
    registry=Path('outputs/lanes/c4/registry.jsonl')
    with registry.open('a+') as f:
        fcntl.flock(f,fcntl.LOCK_EX);f.seek(0)
        prior=[json.loads(line) for line in f if line.strip()]
        if not any(r['kernel_ref']==proof['kernel_ref'] and r['version']==proof['version'] for r in prior):
            f.write(json.dumps(proof,sort_keys=True)+'\n');f.flush()
    print(json.dumps({k:proof[k] for k in ['all_pass','kernel_ref','version','result_sha256']}))
    return proof


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('folder');args=parser.parse_args()
    verify(args.folder)
