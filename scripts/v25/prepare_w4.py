"""Package W4 acceptance or complete descriptive taxonomy; metadata only."""
import argparse,ast,base64,csv,hashlib,json,subprocess,zlib
from datetime import datetime,timezone
from pathlib import Path
from prepare_ear_pair import verified,sha,resolve_job
from prepare_t0 import unpack


def main():
    p=argparse.ArgumentParser();p.add_argument('phase',choices=['tests','full'])
    p.add_argument('--w2-job',action='append',default=[]);p.add_argument('--metadata-receipt')
    p.add_argument('--frozen-gap');p.add_argument('--attempt',type=int,choices=[1,2,3],default=1)
    p.add_argument('--w3-tests-job',default='w3-aggregate-tests-r2')
    a=p.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    old=unpack(Path('outputs/v25/jobs/a-stats-tests-r1/run.py'))
    files={n:old['files'][n] for n in ['pinned_fad.py','method_v25i_stats.py','runlog.py']}
    for n in ['w4_worker','w4_inputs','w2_w4_stats','w3_aggregate_stats']:
        files[n+'.py']=Path('scripts/v25',n+'.py').read_text()
    for n in ['test_w4_inputs','test_w2_w4_stats']:
        files[n+'.py']=Path('tests/v25',n+'.py').read_text()
    for n,s in files.items():ast.parse(s,filename=n)
    receipt=json.loads(Path(a.metadata_receipt).read_text()) if a.metadata_receipt else None
    owner='sirvesta128' if a.phase=='tests' else 'aajayagh'
    if receipt:
        assert a.phase=='full' and receipt['private_verified'] and not receipt['sharing_changes']
        assert receipt['audio_files']==receipt['model_files']==0
        owner=receipt['owner']
    job=f'w4-{a.phase}-r{a.attempt}';inputs=[];refs=[]
    spec=dict(job=job,account=owner,kernel_ref=owner+'/sc203-v25-'+job,phase=a.phase,
        code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip())
    if a.phase=='full':
        proof,tm,tr=verified('w4-tests-r1','w4-tests/result.json')
        assert tr['all_pass'] and tr['tests']==14
        for n in ['w4_inputs.py','w4_worker.py','w2_w4_stats.py']:
            assert tm['source_hashes'][n]==hashlib.sha256(files[n].encode()).hexdigest()
        wp,wm,wr=verified(a.w3_tests_job,'w3-aggregate-tests/result.json')
        assert wr['all_pass'] and wr['tests']==8
        assert wm['source_hashes']['w3_aggregate_stats.py']==hashlib.sha256(files['w3_aggregate_stats.py'].encode()).hexdigest()
        inputs.extend(dict(ref=str(q),sha256=sha(q)) for q in [proof,wp])
        assert a.w2_job or a.frozen_gap,'Require W2 evidence or frozen M1 gap'
        if a.frozen_gap:
            gap=json.loads(Path(a.frozen_gap).read_text())
            assert gap['milestone']=='M1' and gap['frozen'] and gap['adopted_pairs']==[]
            inputs.append(dict(ref=a.frozen_gap,sha256=sha(a.frozen_gap)))
        jobs=[resolve_job(f'w3-score-p{i}-r1') for i in range(8)]
        if receipt:
            assert receipt['jobs']==sorted(jobs)
            inputs.append(dict(ref=a.metadata_receipt,sha256=sha(a.metadata_receipt)))
        spec['w3_pins']=[]
        for name in jobs:
            folder=Path('outputs/v25/jobs')/name;m=json.loads((folder/'manifest.json').read_text())
            assert m['status']=='COMPLETE'
            if not receipt:
                assert m['account']==owner;refs.append(m['kernel_ref'])
            pin={'filenames':{}}
            for n in ['result.json','per_item.jsonl','per_5s.jsonl','local_1s.jsonl']:
                rows=[r for r in m['outputs']+m.get('remote_only_outputs',[]) if r['path'].endswith('/w3-score/'+n) or r['path']=='w3-score/'+n]
                assert len(rows)==1;pin[n]=rows[0]['sha256'];pin['filenames'][n]=n
                if receipt:
                    transported=next(r for r in receipt['pins'] if r['job']==name)
                    assert transported['source_ref']==m['kernel_ref']
                    entry=next(r for r in transported['files'] if r['filename']==name+'--'+n)
                    assert entry['sha256']==pin[n];pin['filenames'][n]=entry['filename']
                inputs.append(dict(ref=m['kernel_ref']+'/w3-score/'+n,sha256=pin[n]))
            spec['w3_pins'].append(pin)
        spec['w2_pins']=[];codes=set()
        for name in a.w2_job:
            rp,m,r=verified(name,'w2-aggregate/result.json')
            assert r['status']=='COMPLETE_W2_AGGREGATE' and r['code'] not in codes
            codes.add(r['code']);pin={}
            for key,n in [('result','result.json'),('prevalence','prevalence.json'),('presence','w2_presence.csv'),('sheet','w2_input_vs_output.csv')]:
                path=rp.with_name(n)
                assert any(o['path']==str(path) and o['sha256']==sha(path) for o in m['outputs'])
                embedded='w2-metadata/'+name+'--'+n
                files[embedded]=path.read_bytes().decode('utf-8')
                pin[key]=dict(filename=embedded,sha256=sha(path),embedded=True)
                inputs.append(dict(ref=str(path),sha256=sha(path)))
            spec['w2_pins'].append(pin)
        for key,n in [('sample','sample_192.csv'),('repeats','repeats_16.csv')]:
            path=Path('outputs/v25')/n
            with path.open() as f:spec[key]=list(csv.DictReader(f))
            spec[key+'_sha256']=sha(path);inputs.append(dict(ref=str(path),sha256=sha(path)))
        spec['binding']='5084447f83e7c298bac97d0e425b90513f1f8c03c2bede18cc7315d7f4b62690'
        spec['expected_codes']=[f'E{i}' for i in range(1,10)]+['EINT','E2m']
    spec['source_hashes']={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()}
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    source=r'''import base64,csv,json,sys,time,unittest,zlib
from pathlib import Path
from types import SimpleNamespace
BLOB="__BLOB__"
if __name__=='__main__':
    assert Path('/kaggle/input').exists()
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():
        p=Path(n);p.parent.mkdir(exist_ok=True,parents=True);p.write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    if b['spec']['phase']=='full':
        from w4_worker import main
        main(b['spec'])
    else:
        from runlog import append_run,FIELDS
        start=time.monotonic();out=Path('w4-tests');out.mkdir()
        with (out/'tests.log').open('w') as log:
            tests=unittest.TextTestRunner(stream=log,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromNames(['test_w4_inputs','test_w2_w4_stats']))
        wall=time.monotonic()-start
        cfg=SimpleNamespace(mode='W4_BINDING_FIXTURES',persistent=False,two_gpu=False,vae_fp16=False,amp=False,skip_redundant=True,steps=0,solver='none',guidance=1.,seed=20261116,vae_mode='none',prompt_mode='none',input_gain='none',clamp=False,stitch='none')
        append_run(out/'RUN_REGISTRY.csv',b['spec'],cfg,dict(id='W4-bindings',official_split='synthetic'),wall,dict(operation='W4_binding_tests',audio_calls=0,model_calls=0))
        with (out/'RUN_REGISTRY.csv').open() as f:rows=list(csv.DictReader(f))
        for r in rows:r['gpu_h']='0';r['metrics_ref']=b['spec']['kernel_ref']+'/w4-tests/result.json'
        with (out/'RUN_REGISTRY.csv').open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(rows)
        (out/'result.json').write_text(json.dumps(dict(status='COMPLETE_W4_TESTS' if tests.wasSuccessful() else 'ERROR_W4_TESTS',all_pass=tests.wasSuccessful(),tests=tests.testsRun,wall_s=wall,gpu_h=0),indent=2)+'\n')
        assert tests.wasSuccessful()
'''.replace('__BLOB__',blob)
    ast.parse(source);assert len(source.encode())<1_000_000
    folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False);(folder/'run.py').write_text(source)
    meta=dict(id=spec['kernel_ref'],title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[receipt['ref']] if receipt else [],kernel_sources=refs)
    outroot='w4-tests' if a.phase=='tests' else 'w4'
    m=dict(account=owner,kernel_ref=spec['kernel_ref'],code_commit=spec['code_commit'],inputs=inputs,
        source_hashes=spec['source_hashes'],script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,
        gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=600 if a.phase=='tests' else 14400,
        attempt=a.attempt,created_utc=datetime.now(timezone.utc).isoformat(),result_path=outroot+'/result.json',
        collect_roots=[outroot],threshold_fitting=False,method_selection=False)
    for n,v in [('manifest.json',m),('kernel-metadata.json',meta)]:(folder/n).write_text(json.dumps(v,indent=2)+'\n')
    print(job,'PREPARED')


if __name__=='__main__':main()
