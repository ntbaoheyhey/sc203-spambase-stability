"""Package one missing-only continuation campaign from a terminal full40 origin."""
import argparse, ast, base64, copy, hashlib, json, subprocess, zlib
from datetime import datetime, timezone
from pathlib import Path
from prepare_t0 import unpack
from full40_resume_package import rewrite_worker


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def encoded(text): return hashlib.sha256(text.encode()).hexdigest()


def context(job):
    folder=Path('outputs/v25/jobs')/job; manifest=json.loads((folder/'manifest.json').read_text())
    assert manifest['status'] in ['ERROR','CANCELLED','CANCEL_ACKNOWLEDGED'] and manifest['end_utc']
    bundle=unpack(folder/'run.py'); origin=dict(bundle['spec'],**manifest); origin['job']=job
    assert sha(folder/'run.py')==manifest['script_sha256']
    for name,source in bundle['files'].items(): assert encoded(source)==manifest['source_hashes'][name]
    raw={}; hashes={}; inputs=[dict(ref=str(folder/'run.py'),sha256=sha(folder/'run.py'))]
    for entry in manifest['outputs']:
        path=Path(entry['path'])
        if path.parent.name!='ear-pair': continue
        assert path.stat().st_size==entry['bytes'] and sha(path)==entry['sha256']
        raw[path.name]=path.read_bytes().decode(); hashes[path.name]=entry['sha256']
        inputs.append(dict(ref=str(path),sha256=entry['sha256']))
    for name in ['records.jsonl','checkpoint.json','RUN_REGISTRY.csv','transport-fixtures.json']: assert name in raw
    contract={k:origin.get(k,'vocal' if k=='cohort_kind' else None)
              for k in ['code','cohort_sha256','assets_sha256','protocol_sha256','cohort_kind','visqol']}
    contract['source_hashes']={n:v for n,v in manifest['source_hashes'].items() if n!='ear_pair_worker.py'}
    resume=dict(origin=origin,files=raw,file_hashes=hashes,contract_sha256=encoded(json.dumps(contract,sort_keys=True)))
    return folder,bundle,resume,inputs


def main():
    parser=argparse.ArgumentParser(); parser.add_argument('origin'); parser.add_argument('--tests',action='store_true')
    parser.add_argument('--shards',type=int,default=5)
    parser.add_argument('--route-readback',help='Fresh private readback for existing owner-local mirrors')
    args=parser.parse_args()
    assert not (args.tests and args.route_readback)
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    folder,bundle,resume,inputs=context(args.origin)
    frozen=bundle['files']['ear_pair_worker.py']; files=dict(bundle['files'])
    files['ear_pair_worker.py']=rewrite_worker(frozen)
    for name,path in [('ear_full40_resume.py','scripts/v25/ear_full40_resume.py'),
                      ('full40_checkpoint.py','src/v25/toolkit/full40_checkpoint.py')]:
        files[name]=Path(path).read_text()
    spec=copy.deepcopy(bundle['spec']); spec['resume']=resume
    spec['code_commit']=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    proof=None
    if args.tests:
        for name,path in [('full40_resume_package.py','scripts/v25/full40_resume_package.py'),
                          ('registry.py','src/v25/toolkit/registry.py'),('test_full40_resume.py','tests/v25/test_full40_resume.py')]:
            files[name]=Path(path).read_text()
        files['frozen-ear-worker.txt']=frozen
        spec['source_hashes']={n:encoded(s) for n,s in files.items()}
        files['full40-resume-fixture.json']=json.dumps(spec)
        jobs=[('ear-pair-full40-resume-tests-r1','cementtttt',spec['source_ids'],None)]
    else:
        proof=Path('outputs/v25/jobs/ear-pair-full40-resume-tests-r1/collected/full40-resume-tests/result.json')
        pm=json.loads((proof.parents[2]/'manifest.json').read_text()); result=json.loads(proof.read_text())
        assert pm['status']=='COMPLETE' and result['all_pass'] and result['tests']==18
        assert any(o['path']==str(proof) and o['sha256']==sha(proof) for o in pm['outputs'])
        for name in ['ear_pair_worker.py','ear_full40_resume.py','full40_checkpoint.py']:
            assert pm['source_hashes'][name]==encoded(files[name])
        inputs.append(dict(ref=str(proof),sha256=sha(proof)))
        completed=json.loads(resume['files']['checkpoint.json'])['completed_sources']
        remaining=[sid for sid in spec['source_ids'] if sid not in completed]
        assert 1<=args.shards<=len(remaining)
        # Fixed order; the sole partial source starts the first shard.
        groups=[]; offset=0
        for i in range(args.shards):
            size=len(remaining)//args.shards+(i<len(remaining)%args.shards)
            groups.append(remaining[offset:offset+size]); offset+=size
        if args.route_readback:
            from full40_routing import load_routes, plan_sources
            routing_folder=Path('outputs/v25/jobs/ear-pair-full40-routing-tests-r1')
            rp=routing_folder/'collected/full40-routing-tests/result.json'
            rm=json.loads((routing_folder/'manifest.json').read_text()); rr=json.loads(rp.read_text())
            assert rm['status']=='COMPLETE' and rr['all_pass'] and rr['tests']==13
            assert any(o['path']==str(rp) and o['sha256']==sha(rp) for o in rm['outputs'])
            for name in ['full40_routing.py','prepare_ear_pair.py']:
                assert rm['source_hashes'][name]==sha('scripts/v25/'+name)
            routes,route_inputs=load_routes(spec,args.route_readback)
            groups=plan_sources(spec,remaining,routes)
            inputs.extend(route_inputs+[dict(ref=str(rp),sha256=sha(rp))])
            jobs=[(f'ear-pair-{spec["code"].lower()}-full40-cont-p{i}-r1',g['account'],g['source_ids'],g['dataset_sources']) for i,g in enumerate(groups)]
        else:
            jobs=[(f'ear-pair-{spec["code"].lower()}-full40-cont-p{i}-r1',spec['account'],group,None) for i,group in enumerate(groups)]
    plan=[]
    for job,owner,ids,mounts in jobs:
        current=copy.deepcopy(spec); current.update(job=job,account=owner,kernel_ref=owner+'/sc203-v25-'+job,
            source_ids=ids,phase='acceptance' if args.tests else 'continuation_shard',
            source_hashes={n:encoded(s) for n,s in files.items()})
        for name,source in files.items():
            if name.endswith('.py'): ast.parse(source,filename=name)
        blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=current)).encode(),9)).decode()
        if args.tests:
            source=TEST_RUNNER.replace('__BLOB__',blob)
        else:
            source=(folder/'run.py').read_text(); begin=source.index('BLOB="')+6; end=source.index('"',begin)
            source=source[:begin]+blob+source[end:]
        ast.parse(source); assert len(source.encode())<1_000_000
        target=Path('outputs/v25/jobs')/job; target.mkdir(exist_ok=False); (target/'run.py').write_text(source)
        meta=json.loads((folder/'kernel-metadata.json').read_text()); meta.update(id=current['kernel_ref'],title='SC203 '+job)
        if args.tests: meta.update(enable_gpu=False,enable_internet=False,dataset_sources=[],kernel_sources=[])
        if mounts: meta.update(dataset_sources=mounts,kernel_sources=[])
        root='full40-resume-tests' if args.tests else 'ear-pair'
        manifest=dict(account=owner,kernel_ref=current['kernel_ref'],code_commit=current['code_commit'],inputs=inputs,
            source_hashes=current['source_hashes'],script_sha256=sha(target/'run.py'),outputs=[],start_utc=None,end_utc=None,
            gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=600 if args.tests else 43200,
            attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),result_path=root+'/result.json',
            collect_roots=[root] if args.tests else resume['origin']['collect_roots'],source_ids=ids,
            code=spec['code'],phase=current['phase'],resume_origin=args.origin,
            contract_sha256=resume['contract_sha256'],frozen_worker_sha256=resume['origin']['source_hashes']['ear_pair_worker.py'],
            scientific_claim='Continuation only; no adoption until a verified full40 aggregate')
        for name,value in [('manifest.json',manifest),('kernel-metadata.json',meta)]:
            (target/name).write_text(json.dumps(value,indent=2)+'\n')
        plan.append(dict(job=job,account=owner,source_ids=ids))
    if not args.tests:
        path=Path('outputs/v25/provenance')/(args.origin+'-continuation-plan.json')
        with path.open('x') as stream:
            json.dump(dict(origin=args.origin,origin_status=resume['origin']['status'],contract_sha256=resume['contract_sha256'],
                completed_sources=completed,remaining_sources=remaining,shards=plan,source_shards_disjoint=True,
                proof=str(proof),raw_sha256=resume['file_hashes'],campaigns=1,launched=False),stream,indent=2); stream.write('\n')
    print(json.dumps(dict(prepared=[r['job'] for r in plan],local_scientific_calls=0)))


TEST_RUNNER = '''import base64,csv,hashlib,json,sys,time,unittest,zlib
from pathlib import Path
from types import SimpleNamespace
BLOB="__BLOB__"
if __name__=='__main__':
    assert Path('/kaggle/input').exists()
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():
        Path(n).write_text(s)
        assert hashlib.sha256(s.encode()).hexdigest()==b['spec']['source_hashes'][n]
    sys.path.insert(0,str(Path.cwd()))
    from runlog import append_run,FIELDS
    start=time.monotonic();out=Path('full40-resume-tests');out.mkdir()
    with (out/'tests.log').open('w') as log:
        result=unittest.TextTestRunner(stream=log,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('test_full40_resume'))
    wall=time.monotonic()-start
    cfg=SimpleNamespace(mode='FULL40_RESUME_FIXTURES',persistent=False,two_gpu=False,vae_fp16=False,amp=False,skip_redundant=True,steps=0,solver='none',guidance=1.,seed=20261115,vae_mode='none',prompt_mode='none',input_gain='none',clamp=False,stitch='none')
    append_run(out/'RUN_REGISTRY.csv',b['spec'],cfg,dict(id='full40-resume-tests',official_split='synthetic'),wall,dict(operation='full40_resume_acceptance',audio_calls=0,model_calls=0))
    with (out/'RUN_REGISTRY.csv').open() as f: rows=list(csv.DictReader(f))
    for r in rows:r['gpu_h']='0';r['metrics_ref']=b['spec']['kernel_ref']+'/full40-resume-tests/result.json'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=FIELDS);writer.writeheader();writer.writerows(rows)
    (out/'result.json').write_text(json.dumps(dict(status='COMPLETE_FULL40_RESUME_TESTS' if result.wasSuccessful() else 'ERROR_FULL40_RESUME_TESTS',all_pass=result.wasSuccessful(),tests=result.testsRun,wall_s=wall,gpu_h=0,audio_calls=0,model_calls=0),indent=2)+'\\n')
    assert result.wasSuccessful()
'''


if __name__=='__main__': main()
