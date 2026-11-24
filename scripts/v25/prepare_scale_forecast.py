"""Package small timing metadata; never calculate the forecast on Mac."""
import argparse,ast,base64,hashlib,json,subprocess,zlib
from pathlib import Path
from datetime import datetime,timezone

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def verified(job,rel):
    d=Path('outputs/v25/jobs')/job;p=d/'collected'/rel;m=json.loads((d/'manifest.json').read_text())
    assert m['status']=='COMPLETE' and any(o['path']==str(p) and o['sha256']==sha(p) for o in m['outputs'])
    return p,json.loads(p.read_text())

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--method-job',default='method-m02-r1');args=parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    p,t0=verified('t0-acceptance-r1','t0/result.json');mp,m=verified(args.method_job,'method-pilot/result.json')
    assert m['n_sources']==24 and m['status']=='COMPLETE_METHOD_PILOT'
    job='scale-forecast-r1';ref='aajayagh/sc203-v25-'+job;folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False)
    files={n:Path(pth).read_text() for n,pth in [('scale_forecast_worker.py','scripts/v25/scale_forecast_worker.py'),('runlog.py','src/v25/engine/runlog.py')]}
    for n,s in files.items():ast.parse(s)
    spec=dict(job=job,account='aajayagh',kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        t0_throughput=t0['throughput']['EXACT'],method_timing={k:m[k] for k in ['wall_s','n_sources']},method=m['method'])
    generation=[];extra_inputs=[]
    for name in ['baseline-gen-dev-pilot']+[f'baseline-gen-dev{i}-assets' for i in range(1,5)]:
        gp=Path('outputs/v16_20261108T162135Z/v20b')/name/'collected/fgd-baseline-generated/result.json';g=json.loads(gp.read_text())
        assert g['status']=='COMPLETE_FIXED_BASELINE_GENERATION' and g['official_split']=='train' and not g['fresh_test_accessed']
        generation.append({k:g[k] for k in ['samples','sources','wall_s','allocated_t4_count']})
        extra_inputs.append(dict(ref=str(gp),sha256=sha(gp)))
    spec['generation_timings']=generation
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code='''import base64,json,zlib,sys
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():Path(n).write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from scale_forecast_worker import main
    main(b['spec'])
'''.replace('__BLOB__',blob)
    ast.parse(code);(folder/'run.py').write_text(code)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[],kernel_sources=[])
    manifest=dict(account=spec['account'],kernel_ref=ref,code_commit=spec['code_commit'],inputs=[dict(ref=str(path),sha256=sha(path)) for path in [p,mp]]+extra_inputs,
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},script_sha256=sha(folder/'run.py'),outputs=[],
        start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=300,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),result_path='scale-forecast/result.json',collect_roots=['scale-forecast'])
    for n,v in [('manifest.json',manifest),('kernel-metadata.json',metadata)]:(folder/n).write_text(json.dumps(v,indent=2)+'\n')
    print(job,manifest['script_sha256'])

if __name__=='__main__':main()
