"""Package small CPU checks with frozen sources; no numerical execution on Mac."""
import argparse,ast,base64,hashlib,json,random,subprocess,zlib
from datetime import datetime,timezone
from pathlib import Path


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--fad-only',action='store_true');args=parser.parse_args()
    space=dict(steps=[5,10,25,50,100],solver=['Euler','rk4'],guidance=[1,2,3,4.5],seed=[0,1,2,3,4],
        precision=['fp32','vae_fp16','amp','both'],prompt_mode=['given','alt_prompt','empty'],vae_mode=['mode','sample'],
        chunk=['S_on','S_off'],input_gain=['none','peak_minus1','lufs_minus14'])
    reference=dict(steps=10,solver='Euler',guidance=1,seed=0,precision='fp32',prompt_mode='given',vae_mode='mode',chunk='S_on',input_gain='none')
    rows=[dict(id='O00',family='OFAT',factor='reference',params=reference)]
    for key,values in space.items():
        for v in values:
            if v==reference[key]:continue
            rows.append(dict(id=f'O{len(rows):02d}',family='OFAT',factor=key,params=dict(reference,**{key:v})))
    rng=random.Random(20261115);seen={json.dumps(r['params'],sort_keys=True) for r in rows};joint=[]
    while len(joint)<40:
        config={k:rng.choice(v) for k,v in space.items()};fingerprint=json.dumps(config,sort_keys=True)
        if fingerprint in seen:continue
        seen.add(fingerprint);joint.append(dict(id=f'J{len(joint):02d}',family='joint',factor='joint',params=config))
    matrix=dict(status='REQUESTED_MATRIX_LOCKED_BEFORE_COST_OR_QUALITY',seed=20261115,space=space,reference=reference,configs=rows+joint,
        scope='Request matrix; locking does not authorize exceeding4T4-h',n_ofat=len(rows),n_joint=40)
    mp=Path('outputs/v25/cohorts/a_configs_requested.json')
    if mp.exists():assert json.loads(mp.read_text())==matrix
    else:mp.write_text(json.dumps(matrix,indent=2)+'\n')
    job='t8-fad-recipe-r2' if args.fad_only else 'cpu-design-checks-r1'
    ref='lquangnhtt/sc203-v25-'+job;folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=True)
    if (folder/'manifest.json').exists():assert json.loads((folder/'manifest.json').read_text())['status']=='PREPARED'
    files={n:Path(p).read_text() for n,p in {'cpu_design_checks_worker.py':'scripts/v25/cpu_design_checks_worker.py',
        'evaluate.py':'src/v25/toolkit/evaluate.py','paired_metrics.py':'outputs/v25/provenance/pinned_scorer/paired_metrics.py',
        'runlog.py':'src/v25/engine/runlog.py'}.items()}
    for n,s in files.items():ast.parse(s,filename=n)
    spec=dict(job=job,account='lquangnhtt',kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),fad_only=args.fad_only,
        matrix=matrix,matrix_sha256=sha(mp),t0_sha256=sha('outputs/v25/jobs/t0-acceptance-r1/collected/t0/result.json'),
        pinned_recipe_sha256=sha('outputs/v25/provenance/pinned_scorer/paired_metrics.py'))
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code='''import base64,json,sys,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():Path(n).write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from cpu_design_checks_worker import main
    main(b['spec'])
'''.replace('__BLOB__',blob)
    ast.parse(code);(folder/'run.py').write_text(code)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',is_private=True,
        enable_gpu=False,enable_internet=False,dataset_sources=[],kernel_sources=[] if args.fad_only else ['lquangnhtt/sc203-v25-t0-acceptance-r1'])
    manifest=dict(account='lquangnhtt',kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        inputs=[dict(ref=str(mp),sha256=sha(mp)),dict(ref='lquangnhtt/sc203-v25-t0-acceptance-r1',sha256=spec['t0_sha256'])],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},script_sha256=sha(folder/'run.py'),outputs=[],
        start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=900,attempt=2 if args.fad_only else 1,
        created_utc=datetime.now(timezone.utc).isoformat(),result_path='design-checks/result.json',collect_roots=['design-checks'])
    for n,v in [('manifest.json',manifest),('kernel-metadata.json',metadata)]:(folder/n).write_text(json.dumps(v,indent=2)+'\n')
    print(json.dumps(dict(job=job,n_ofat=len(rows),n_joint=len(joint),n_configs=len(rows+joint))))


if __name__=='__main__':main()
