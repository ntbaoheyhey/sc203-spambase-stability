"""Package already-computed small pilot tables; all statistics run on Kaggle."""
import argparse,ast,base64,hashlib,json,subprocess,zlib
from datetime import datetime,timezone
from pathlib import Path
from prepare_t0 import unpack

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--attempt',type=int,default=1);args=parser.parse_args()
    assert args.attempt in [1,2,3]
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    root=Path('outputs/v25/jobs');jobs=['method-m02-r1','method-m03-r1','method-m05-r1','method-blend-p0-r1','method-blend-p1-r1']
    frozen=unpack(root/jobs[0]/'run.py');files={n:frozen['files'][n] for n in ['method_v25i_stats.py','pinned_fad.py','runlog.py']}
    files['method_v25i_aggregate.py']=Path('scripts/v25/method_v25i_aggregate.py').read_text()
    pins=[];inputs=[];necessary_gates={};mounted_files={};kernel_refs=[]
    for job in jobs:
        folder=root/job;m=json.loads((folder/'manifest.json').read_text());assert m['status']=='COMPLETE'
        kernel_refs.append(m['kernel_ref'])
        bundle=unpack(folder/'run.py')
        assert bundle['files']['method_v25i_stats.py']==files['method_v25i_stats.py'] and bundle['files']['pinned_fad.py']==files['pinned_fad.py']
        for name in ['per_item.jsonl','result.json']:
            p=folder/'collected/method-pilot'/name;h=sha(p)
            assert any(o['path']==str(p) and o['sha256']==h for o in m['outputs'])
            mounted_files[job+'-'+name]=dict(pattern='method-pilot/'+name,sha256=h)
            inputs.append(dict(ref=str(p),sha256=h))
        if bundle['spec']['method']!='blend':
            p=folder/'collected/method-pilot/necessary_gate.json';h=sha(p)
            assert any(o['path']==str(p) and o['sha256']==h for o in m['outputs'])
            name=job+'-necessary_gate.json';mounted_files[name]=dict(pattern='method-pilot/necessary_gate.json',sha256=h)
            necessary_gates[bundle['spec']['method']]=name;inputs.append(dict(ref=str(p),sha256=h))
        pins.append(dict(file=job+'-per_item.jsonl',sha256=sha(folder/'collected/method-pilot/per_item.jsonl'),
            result_file=job+'-result.json',result_sha256=sha(folder/'collected/method-pilot/result.json')))
    job='method-aggregate-r'+str(args.attempt);ref='lquangnhtt/sc203-v25-'+job
    spec=dict(job=job,account='lquangnhtt',kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        binding=frozen['spec']['binding'],split_sha256=frozen['spec']['split_sha256'],dev=frozen['spec']['split']['dev'],inputs=pins,
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},necessary_gates=necessary_gates,mounted_files=mounted_files)
    for n,s in files.items():
        if n.endswith('.py'):ast.parse(s)
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code='''import base64,json,zlib,sys
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():Path(n).write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from method_v25i_aggregate import main
    main(b['spec'])
'''.replace('__BLOB__',blob)
    ast.parse(code);folder=root/job;folder.mkdir(exist_ok=False);(folder/'run.py').write_text(code)
    meta=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[],kernel_sources=kernel_refs)
    m=dict(account='lquangnhtt',kernel_ref=ref,code_commit=spec['code_commit'],inputs=inputs,source_hashes=spec['source_hashes'],script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=3600,attempt=args.attempt,created_utc=datetime.now(timezone.utc).isoformat(),result_path='method-aggregate/result.json',collect_roots=['method-aggregate'],session_budget_wall_cap_hours=16)
    m['collect_extra_paths']=['method-aggregate/method_effects_vs_S.png']
    for n,v in [('manifest.json',m),('kernel-metadata.json',meta)]:(folder/n).write_text(json.dumps(v,indent=2)+'\n')
    print(job,m['script_sha256'])

if __name__=='__main__':main()
