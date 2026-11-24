"""Package the bounded generality dependency check, without local imports."""
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import zlib


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    assert shutil.disk_usage('.').free >= 50_000_000_000
    paths = [Path(p) for p in ['docs/v26/prereg/AUDIOSR_FEASIBILITY.md',
        'outputs/v29/provenance/audiosr_environment_assets.json',
        'outputs/v29/provenance/audiosr_dependency_reading.json']]
    source = Path('scripts/v29/audiosr_environment_worker.py'); paths.append(source)
    files = {'audiosr_environment_worker.py': source.read_text()}
    ast.parse(files['audiosr_environment_worker.py'])
    hashes = {name: hashlib.sha256(value.encode()).hexdigest() for name,value in files.items()}
    spec = dict(assets=json.loads(paths[1].read_text()), assets_sha256=sha(paths[1]),
                audio_access=False, model_weights_access=False, source_hashes=hashes)
    blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code = ('import base64,json,sys,zlib\nfrom pathlib import Path\nBLOB="'+blob+'"\n'
        'if __name__=="__main__":\n'
        '    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n'
        '    for n,s in b["files"].items():Path(n).write_text(s)\n'
        '    sys.path.insert(0,str(Path.cwd()))\n'
        '    from audiosr_environment_worker import main\n    main(b["spec"])\n')
    ast.parse(code)
    job='v26-generality-audiosr-env-r1';owner='mnhcutephoomaique';ref=owner+'/sc203-'+job
    folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False)
    (folder/'run.py').write_text(code)
    metadata=dict(id=ref,title='SC203 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=True,dataset_sources=[],kernel_sources=[])
    manifest=dict(account=owner,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        inputs=[dict(ref=str(p),sha256=sha(p)) for p in paths],source_hashes=hashes,script_sha256=sha(folder/'run.py'),
        outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,
        timeout_s=43200,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='audiosr-env/result.json',collect_roots=['audiosr-env'],source_ids=[],
        phase='generality_environment',audio_access=False,model_weights_access=False,runtime_assets_only=True)
    for name,value in [('kernel-metadata.json',metadata),('manifest.json',manifest)]:
        (folder/name).write_text(json.dumps(value,indent=2)+'\n')
    print(json.dumps(dict(job=job,cpu_only=True,submitted=False,model_or_audio_compute=False)))


if __name__=='__main__':main()
