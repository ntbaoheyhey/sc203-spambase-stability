"""Package owner-local CPU assets, then bounded EXACT/OFFICIAL regeneration."""
import argparse
import ast
import base64
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib
from prepare_t0 import unpack


def main():
    p=argparse.ArgumentParser();p.add_argument('phase',choices=['stage','regenerate'])
    p.add_argument('account',choices=['aajayagh','lquangnhtt','mnhcutephoomaique','tietietie'])
    p.add_argument('--attempt',type=int,choices=[1,2,3],default=1);args=p.parse_args()
    cohort_path=Path('outputs/v25/cohorts/k0_regeneration20.json');cohort=json.loads(cohort_path.read_text())
    provenance=json.loads(Path('outputs/v25/provenance/k0/regeneration_inputs.json').read_text())
    old=unpack(Path('outputs/v25/jobs/t0-acceptance-r1/run.py'))
    job=f'k0-{args.phase}-{args.account}-r{args.attempt}';ref=args.account+'/sc203-v25-'+job
    folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=True)
    if (folder/'manifest.json').exists():assert json.loads((folder/'manifest.json').read_text())['status']=='PREPARED'
    items=[r for r in cohort['items'] if r['kernel_ref'].startswith(args.account+'/')]
    pins={r['ref']:r for r in provenance['kernels'] if r['ref'] in {i['kernel_ref'] for i in items}}
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    spec=dict(job=job,account=args.account,code_commit=commit,items=items,provenance=pins,
        cohort_sha256=hashlib.sha256(cohort_path.read_bytes()).hexdigest(),assets=old['spec']['assets'],
        wheels=json.loads(old['files']['wheels-expected.json']))
    files={'k0_regeneration_worker.py':Path('scripts/v25/k0_regeneration_worker.py').read_text()}
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=args.phase=='regenerate',enable_internet=args.phase=='stage',
        dataset_sources=[],kernel_sources=[])
    if args.phase=='stage':
        metadata['dataset_sources']=sorted({d for pin in pins.values() for d in pin['dataset_sources']})
        metadata['kernel_sources']=sorted(pins)
        frozen={'aajayagh':'aajayagh/sc203-frozen-assets-20261104','lquangnhtt':'lquangnhtt/sc203-frozen-assets-20261106'}
        if args.account in frozen:metadata['dataset_sources'].append(frozen[args.account])
        action='from k0_regeneration_worker import stage; stage(bundle["spec"])'
    else:
        stage=Path('outputs/v25/jobs')/f'k0-stage-{args.account}-r1'
        m=json.loads((stage/'manifest.json').read_text());result=stage/'collected/k0-stage/result.json'
        assert m['status']=='COMPLETE' and result.exists()
        spec['stage_sha256']=hashlib.sha256(result.read_bytes()).hexdigest()
        assert any(o['path']==str(result) and o['sha256']==spec['stage_sha256'] for o in m['outputs'])
        metadata['kernel_sources']=[m['kernel_ref']]
        for name in ['model.py','utils.py','configs/tangoflux_config.yaml','kaggle_runtime.py']:
            files[name]=old['files'][name]
        for name in ['core.py','runlog.py']:files[name]=(Path('src/v25/engine')/name).read_text()
        action='''from k0_regeneration_worker import sha
roots=[p.parent for p in Path('/kaggle/input').rglob('k0-stage/result.json') if sha(p)==bundle['spec']['stage_sha256']]
assert len(roots)==1
for pin in bundle['spec']['wheels']['files']:
    f=roots[0]/'wheels'/pin['filename'];assert f.stat().st_size==pin['size'] and sha(f)==pin['sha256']
os.environ['PIP_NO_INDEX']='1';os.environ['PIP_FIND_LINKS']=str(roots[0]/'wheels')
from kaggle_runtime import configure
configure()
from k0_regeneration_worker import regenerate
regenerate(bundle['spec'])'''
    for n,s in files.items():
        if n.endswith('.py'):ast.parse(s,filename=n)
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code='''import base64,json,os,sys,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    bundle=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for name,source in bundle['files'].items():
        p=Path(name);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(source)
    sys.path.insert(0,str(Path.cwd()))
__ACTION__
'''.replace('__BLOB__',blob).replace('__ACTION__','\n'.join('    '+line for line in action.splitlines()))
    ast.parse(code)
    (folder/'run.py').write_text(code)
    (folder/'kernel-metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
    output_root='k0-stage' if args.phase=='stage' else 'k0-regeneration'
    manifest=dict(account=args.account,kernel_ref=ref,code_commit=commit,
        inputs=[dict(ref=str(cohort_path),sha256=spec['cohort_sha256'])],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},
        script_sha256=hashlib.sha256(code.encode()).hexdigest(),outputs=[],start_utc=None,end_utc=None,
        gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,attempt=args.attempt,
        timeout_s=3600 if args.phase=='stage' else 450,created_utc=datetime.now(timezone.utc).isoformat(),
        result_path=output_root+'/result.json',collect_roots=[output_root,'runtime-lock.json'])
    (folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(dict(job=job,items=len(items),datasets=len(metadata['dataset_sources']),kernels=len(metadata['kernel_sources']))))


if __name__=='__main__':main()
