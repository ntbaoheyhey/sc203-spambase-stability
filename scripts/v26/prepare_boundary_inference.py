"""Package K2/K3 only after verified staging and numerical limiter fixtures."""
import argparse
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zlib
sys.path.insert(0, 'scripts/v25')
from prepare_t0 import unpack
from prepare_ear_pair import verified


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('item', choices=['k2','k3'])
    args=parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    cp=Path('outputs/v26/cohorts')/(args.item+'_train64.json')
    cohort=json.loads(cp.read_text())
    assert subprocess.check_output(['git','show','HEAD:'+str(cp)])==cp.read_bytes()
    stage,sm,sr=verified(f'v26-{args.item}-stage-pilot-r1','fresh-stage/result.json')
    assert sr['status']=='COMPLETE_FRESH_TRAIN_STAGING' and sr['phase']=='pilot'
    assert sr['n_sources']==sr['n_items']==16 and sr['cohort_sha256']==sha(cp)
    assert [r['source_id'] for r in sr['rows']]==cohort['pilot_source_ids']
    fixture,fm,fr=verified('v26-boundary-tests-r1','boundary-tests/result.json')
    assert fr['all_pass'] and fr['tests']==7
    assert sha('scripts/v26/boundary_adapters.py')==fm['source_hashes']['boundary_adapters.py']
    assert sha('tests/v26/test_boundary_adapters.py')==fm['source_hashes']['test_boundary_adapters.py']
    for pin in sm['outputs']+fm['outputs']: assert sha(pin['path'])==pin['sha256']
    runtime,rm,rr=verified('k0-stage-aajayagh-r1','k0-stage/result.json')
    assert rr['status']=='COMPLETE_K0_STAGING' and sm['account']==fm['account']==rm['account']=='aajayagh'
    prior=unpack(Path('outputs/v25/jobs/t0-acceptance-r1/run.py'))
    files={n:prior['files'][n] for n in ['model.py','utils.py','configs/tangoflux_config.yaml','kaggle_runtime.py']}
    paths={'core.py':'src/v25/engine/core.py','runlog.py':'src/v25/engine/runlog.py',
           'k0_regeneration_worker.py':'scripts/v25/k0_regeneration_worker.py',
           'boundary_adapters.py':'scripts/v26/boundary_adapters.py',
           'boundary_inference_worker.py':'scripts/v26/boundary_inference_worker.py'}
    files.update({n:Path(p).read_text() for n,p in paths.items()})
    for n,s in files.items():
        if n.endswith('.py'):ast.parse(s,filename=n)
    job=f'v26-{args.item}-inference-pilot-r1'
    ref='aajayagh/sc203-'+job
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    spec=dict(job=job,kernel_ref=ref,account='aajayagh',code_commit=commit,item=args.item,
              source_ids=cohort['pilot_source_ids'],cohort_sha256=sha(cp),stage_sha256=sha(stage),
              runtime_sha256=sha(runtime),wheels=json.loads(prior['files']['wheels-expected.json']),
              ffmpeg_sha256=fr['ffmpeg_sha256'],fixture_sha256=sha(fixture),runtime_assets_only=True)
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code=('import base64,json,os,sys,zlib\nfrom pathlib import Path\nBLOB="'+blob+'"\n'
          'if __name__=="__main__":\n'
          '    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n'
          '    for n,s in b["files"].items():\n'
          '        p=Path(n);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)\n'
          '    sys.path.insert(0,str(Path.cwd()))\n'
          '    from k0_regeneration_worker import sha\n'
          '    roots=[p.parent for p in Path("/kaggle/input").rglob("k0-stage/result.json") if sha(p)==b["spec"]["runtime_sha256"]]\n'
          '    assert len(roots)==1\n'
          '    for pin in b["spec"]["wheels"]["files"]:assert sha(roots[0]/"wheels"/pin["filename"])==pin["sha256"]\n'
          '    os.environ["PIP_NO_INDEX"]="1";os.environ["PIP_FIND_LINKS"]=str(roots[0]/"wheels")\n'
          '    from kaggle_runtime import configure\n    configure()\n'
          '    from boundary_inference_worker import main\n    main(b["spec"])\n')
    ast.parse(code)
    folder=Path('outputs/v25/jobs')/job
    folder.mkdir(exist_ok=False)
    (folder/'run.py').write_text(code)
    prereg=Path('docs/v26/prereg')/(args.item.upper()+'.md')
    meta=dict(id=ref,title='SC203 '+job,code_file='run.py',language='python',kernel_type='script',
              is_private=True,enable_gpu=True,enable_internet=False,dataset_sources=[],kernel_sources=[sm['kernel_ref'],rm['kernel_ref']])
    manifest=dict(account='aajayagh',kernel_ref=ref,code_commit=commit,
        inputs=[dict(ref=str(p),sha256=sha(p)) for p in [cp,stage,fixture,runtime,prereg]],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},script_sha256=sha(folder/'run.py'),
        outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,
        timeout_s=7200 if args.item=='k2' else 3600,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='boundary-inference/result.json',collect_roots=['boundary-inference','runtime-lock.json'],
        source_ids=cohort['pilot_source_ids'],phase='pilot',runtime_assets_only=True)
    for n,value in [('kernel-metadata.json',meta),('manifest.json',manifest)]:
        (folder/n).write_text(json.dumps(value,indent=2)+'\n')
    print(json.dumps(dict(job=job,sources=16,submitted=False)))


if __name__=='__main__':main()
