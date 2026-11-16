"""Package checkpoint acceptance and one bounded E2m continuation."""
import argparse,ast,base64,hashlib,json,subprocess,zlib
from datetime import datetime,timezone
from pathlib import Path
from prepare_t0 import unpack
from prepare_ear_pair import sha,verified


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--tests',action='store_true');args=parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    parent='ear-pair-e2m-pilot-r1';old=Path('outputs/v25/jobs')/parent
    pm=json.loads((old/'manifest.json').read_text());assert pm['status']=='CANCEL_ACKNOWLEDGED'
    bundle=unpack(old/'run.py');spec=bundle['spec'];files=bundle['files']
    for n,s in files.items():assert hashlib.sha256(s.encode()).hexdigest()==pm['source_hashes'][n]
    resume_files={};hashes={};inputs=[]
    for n in ['records.jsonl','checkpoint.json']:
        p=old/'collected/ear-pair'/n
        assert any(o['path']==str(p) and o['sha256']==sha(p) for o in pm['outputs'])
        resume_files[n]=p.read_bytes().decode();hashes[n]=sha(p);inputs.append(dict(ref=str(p),sha256=sha(p)))
    contract={k:spec[k] for k in ['code','cohort_sha256','assets_sha256','protocol_sha256','visqol','demucs_checkpoints']}
    contract['measurement_source_hashes']={k:v for k,v in pm['source_hashes'].items() if k!='ear_pair_worker.py'}
    spec['resume']=dict(origin_job=parent,origin_script_sha256=sha(old/'run.py'),files=resume_files,
        file_hashes=hashes,expected_rows=113,expected_new_rows=167,
        measurement_contract=contract,measurement_contract_sha256=hashlib.sha256(json.dumps(contract,sort_keys=True).encode()).hexdigest())
    files['e2m-resume-fixture.json']=json.dumps({k:spec[k] for k in ['code','phase','source_ids','resume']})
    for n,p in [('ear_pair_worker.py','scripts/v25/ear_pair_worker.py'),('ear_pair_resume.py','scripts/v25/ear_pair_resume.py'),
        ('test_ear_pair_resume.py','tests/v25/test_ear_pair_resume.py')]:files[n]=Path(p).read_text()
    for n,s in files.items():
        if n.endswith('.py'):ast.parse(s,filename=n)
    job='ear-pair-e2m-resume-tests-r1' if args.tests else 'ear-pair-e2m-pilot-r2'
    owner='cementtttt' if args.tests else pm['account']
    spec.update(job=job,account=owner,kernel_ref=owner+'/sc203-v25-'+job,
        code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()})
    if not args.tests:
        p,tm,tr=verified('ear-pair-e2m-resume-tests-r1','ear-resume-tests/result.json')
        assert tr['all_pass'] and tr['tests']==5
        for n in ['ear_pair_worker.py','ear_pair_resume.py','test_ear_pair_resume.py','e2m-resume-fixture.json']:
            assert tm['source_hashes'][n]==spec['source_hashes'][n]
        inputs.append(dict(ref=str(p),sha256=sha(p)))
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    if args.tests:
        source='''import base64,csv,json,sys,time,unittest,zlib
from pathlib import Path
from types import SimpleNamespace
BLOB="__BLOB__"
if __name__=='__main__':
    assert Path('/kaggle/input').exists()
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():Path(n).write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from runlog import append_run,FIELDS
    start=time.monotonic();out=Path('ear-resume-tests');out.mkdir()
    with (out/'tests.log').open('w') as log:
        tests=unittest.TextTestRunner(stream=log,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('test_ear_pair_resume'))
    wall=time.monotonic()-start
    cfg=SimpleNamespace(mode='E2M_RESUME_FIXTURES',persistent=False,two_gpu=False,vae_fp16=False,amp=False,skip_redundant=True,steps=0,solver='none',guidance=1.,seed=20261115,vae_mode='none',prompt_mode='none',input_gain='none',clamp=False,stitch='none')
    append_run(out/'RUN_REGISTRY.csv',b['spec'],cfg,dict(id='E2m-resume-acceptance',official_split='synthetic'),wall,dict(operation='E2m_resume_tests',audio_calls=0,model_calls=0))
    with (out/'RUN_REGISTRY.csv').open() as f:rows=list(csv.DictReader(f))
    for r in rows:r['gpu_h']='0';r['metrics_ref']=b['spec']['kernel_ref']+'/ear-resume-tests/result.json'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as f:\n+        writer=csv.DictWriter(f,fieldnames=FIELDS);writer.writeheader();writer.writerows(rows)
    (out/'result.json').write_text(json.dumps(dict(status='COMPLETE_EAR_RESUME_TESTS' if tests.wasSuccessful() else 'ERROR_EAR_RESUME_TESTS',all_pass=tests.wasSuccessful(),tests=tests.testsRun,wall_s=wall,gpu_h=0,audio_calls=0,model_calls=0),indent=2)+'\\n')
    assert tests.wasSuccessful()
'''.replace('__BLOB__',blob)
    else:
        source=(old/'run.py').read_text();begin=source.index('BLOB="')+6;end=source.index('"',begin)
        source=source[:begin]+blob+source[end:]
    ast.parse(source);folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False);(folder/'run.py').write_text(source)
    meta=json.loads((old/'kernel-metadata.json').read_text());meta.update(id=spec['kernel_ref'],title='SC203 '+job)
    if args.tests:meta.update(enable_gpu=False,dataset_sources=[],kernel_sources=[],enable_internet=False)
    m=dict(account=owner,kernel_ref=spec['kernel_ref'],code_commit=spec['code_commit'],inputs=inputs,
        source_hashes=spec['source_hashes'],script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,
        gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=600 if args.tests else 9600,
        attempt=1 if args.tests else 2,created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='ear-resume-tests/result.json' if args.tests else 'ear-pair/result.json',
        collect_roots=['ear-resume-tests'] if args.tests else pm['collect_roots'],source_ids=spec['source_ids'],
        phase='acceptance' if args.tests else 'pilot',code='E2m',retained_pairs=113,expected_new_pairs=167,
        resume_origin=parent,budget_scope='mentor diagnosis; separate from Phase A',
        measurement_contract_sha256=spec['resume']['measurement_contract_sha256'])
    for n,r in [('manifest.json',m),('kernel-metadata.json',meta)]:(folder/n).write_text(json.dumps(r,indent=2)+'\n')
    print(job,'PREPARED')


if __name__=='__main__':main()
