"""Package saved-output TRAIN diagnosis; no waveform access on the Mac."""
import argparse
import ast
import base64
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zlib
sys.path[:0]=['scripts/v25']
from prepare_ear_pair import verified


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--attempt',type=int,choices=[1,2,3],default=1);args=parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    assert shutil.disk_usage('.').free>=50_000_000_000
    sp,sm,stage=verified('v29-train-stage-r1','v29-train-stage/result.json')
    refs=[sm['kernel_ref']];inputs=[sp];screens=[]
    for name in ['v29-train-htdemucs-r2','v29-train-scnet-small-r1']:
        p,m,r=verified(name,'v29-train-screen/result.json')
        assert r['screen']['failed_gates']==['native_resum']
        refs.append(m['kernel_ref']);inputs.append(p)
        screens.append(dict(separator=r['separator'],sha256=sha(p)))
    worker=Path('scripts/v29/residual_diagnostic_worker.py')
    inputs += [worker,Path(__file__),Path('docs/v29/REQUEST_v29b.md'),
        Path('docs/v29/PREREG_LOCALISATION.md'),Path('outputs/v29/provenance/train_selection_residual_v29b.json')]
    if args.attempt>1:
        previous=Path('outputs/v25/jobs')/f'v29-train-outlier1592523-r{args.attempt-1}'/'manifest.json'
        old=json.loads(previous.read_text())
        assert old['status']=='ERROR' and old['end_utc'] and not old['outputs']
        assert not (previous.parent/'collected/v29-train-outlier/result.json').exists()
        inputs.append(previous)
    for p in inputs:
        p=p.relative_to(Path.cwd()) if p.is_absolute() else p
        assert subprocess.check_output(['git','show','HEAD:'+str(p)])==p.read_bytes(),str(p)
    files={'residual_diagnostic_worker.py':worker.read_text()};ast.parse(files[worker.name])
    spec=dict(stage_sha256=sha(sp),screens=screens,
        source_hashes={k:hashlib.sha256(v.encode()).hexdigest() for k,v in files.items()})
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code='import base64,json,sys,zlib\nfrom pathlib import Path\nb=json.loads(zlib.decompress(base64.b64decode('+repr(blob)+')))\nfor n,s in b["files"].items():Path(n).write_text(s)\nsys.path.insert(0,str(Path.cwd()))\nfrom residual_diagnostic_worker import main\nmain(b["spec"])\n'
    ast.parse(code)
    job=f'v29-train-outlier1592523-r{args.attempt}';owner='lquangnhtt';ref=owner+'/sc203-'+job
    folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False);(folder/'run.py').write_text(code)
    meta=dict(id=ref,title='SC203 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[],kernel_sources=refs)
    inputs=[p.relative_to(Path.cwd()) if p.is_absolute() else p for p in inputs]
    manifest=dict(account=owner,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        inputs=[dict(ref=str(p),sha256=sha(p)) for p in inputs],source_hashes=spec['source_hashes'],
        script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,
        status='PREPARED',failure_cause=None,timeout_s=600,attempt=args.attempt,created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='v29-train-outlier/result.json',collect_roots=['v29-train-outlier'],source_ids=['1592523'],
        phase='train_selection',new_test_compute=False,v29_authority='docs/v29/PREREG_LOCALISATION.md')
    for name,value in [('kernel-metadata.json',meta),('manifest.json',manifest)]:
        (folder/name).write_text(json.dumps(value,indent=2)+'\n')
    print(json.dumps({'job':job,'submitted':False,'model_calls':0}))


if __name__=='__main__':main()
