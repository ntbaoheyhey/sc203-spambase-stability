"""Package acceptance or one frozen full40 continuation union for Kaggle."""
import argparse,ast,base64,hashlib,json,shutil,subprocess,sys,zlib
from datetime import datetime,timezone
from pathlib import Path
from prepare_full40_resume import context,sha,encoded
from prepare_t0 import unpack


def verified(job):
    folder=Path('outputs/v25/jobs')/job;m=json.loads((folder/'manifest.json').read_text())
    assert m['status']=='COMPLETE' and m['end_utc']
    files={};pins={}
    for entry in m['outputs']:
        p=Path(entry['path']);assert sha(p)==entry['sha256'] and p.stat().st_size==entry['bytes']
        if p.parent.name=='ear-pair':
            files[p.name]=p.read_bytes().decode();pins[p.name]=entry['sha256']
            assert encoded(files[p.name])==pins[p.name], 'Preserve exact collected text bytes'
    return folder,m,files,pins


def main():
    p=argparse.ArgumentParser();p.add_argument('origin');p.add_argument('--tests',action='store_true')
    p.add_argument('--attempt',type=int,default=1);args=p.parse_args()
    assert 1<=args.attempt<=3 and (not args.tests or args.attempt==1)
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    folder,bundle,resume,inputs=context(args.origin)
    files={name:Path(path).read_text() for name,path in {
        'full40_union.py':'scripts/v25/full40_union.py','full40_aggregate_worker.py':'scripts/v25/full40_aggregate_worker.py',
        'full40_checkpoint.py':'src/v25/toolkit/full40_checkpoint.py','ear_full40_resume.py':'scripts/v25/ear_full40_resume.py',
        'test_full40_union.py':'tests/v25/test_full40_union.py'}.items()}
    for name in ['runlog.py','ear_validation.py']:files[name]=bundle['files'][name]
    files['frozen-ear-worker.txt']=bundle['files']['ear_pair_worker.py']
    spec=dict(bundle['spec'],resume=resume,tests_only=args.tests)
    if args.tests:
        job='ear-pair-full40-union-tests-r1';files['full40-union-fixture.json']=json.dumps(spec)
    else:
        _,test_manifest,test_files,test_pins=verified('ear-pair-full40-union-tests-r1')
        proof=json.loads(test_files['result.json']);assert proof['all_pass'] and proof['tests']==10
        for name in files:assert test_manifest['source_hashes'][name]==encoded(files[name])
        proof_path='outputs/v25/jobs/ear-pair-full40-union-tests-r1/collected/ear-pair/result.json'
        inputs.append(dict(ref=proof_path,sha256=test_pins['result.json']))
        plan_path=Path('outputs/v25/provenance')/(args.origin+'-continuation-plan.json');plan=json.loads(plan_path.read_text())
        assert plan['origin']==args.origin and plan['contract_sha256']==resume['contract_sha256']
        inputs.append(dict(ref=str(plan_path),sha256=sha(plan_path)));parts=[]
        for assignment in plan['shards']:
            part_folder,m,part_files,pins=verified(assignment['job']);r=json.loads(part_files['result.json'])
            assert m['resume_origin']==args.origin and m['contract_sha256']==resume['contract_sha256']
            part_bundle=unpack(part_folder/'run.py')
            assert sha(part_folder/'run.py')==m['script_sha256']
            assert part_bundle['spec']['source_ids']==assignment['source_ids']
            assert part_bundle['spec']['resume']['file_hashes']==resume['file_hashes']
            for name,value in m['source_hashes'].items():assert encoded(part_bundle['files'][name])==value
            for name in ['full40_checkpoint.py','ear_full40_resume.py']:assert m['source_hashes'][name]==encoded(files[name])
            for name,value in resume['origin']['source_hashes'].items():
                if name!='ear_pair_worker.py':assert m['source_hashes'][name]==value
            from full40_resume_package import rewrite_worker
            assert part_bundle['files']['ear_pair_worker.py']==rewrite_worker(bundle['files']['ear_pair_worker.py'])
            # Only these raw files are read by the frozen union. The complete
            # output inventory remains hash-verified above and pinned below;
            # duplicate shard registries/statistics need not be embedded again.
            union_names={'records.jsonl','checkpoint.json','retained-records.jsonl',
                         'world.jsonl','missing.jsonl','transport-fixtures.json'}
            union_files={name:body for name,body in part_files.items() if name in union_names}
            parts.append(dict(job=assignment['job'],source_ids=assignment['source_ids'],files=union_files,file_hashes=pins,
                origin_job=args.origin,**{k:r[k] for k in ['contract_sha256','frozen_worker_sha256','official_split','status','n_pairs','retained_pairs','new_pairs']}))
            inputs.extend(dict(ref=str(part_folder/'collected/ear-pair'/name),sha256=value) for name,value in pins.items())
            inputs.append(dict(ref=str(part_folder/'run.py'),sha256=m['script_sha256']))
        spec.update(parts=parts,assignments=plan['shards'],plan_sha256=sha(plan_path))
        job='ear-pair-'+spec['code'].lower()+'-full40-aggregate-r1'
    owner='cementtttt';kernel_job=job if args.attempt==1 else job.removesuffix('-r1')+'-r'+str(args.attempt)
    kernel_ref=owner+('/sc203-v25-' if args.attempt==1 else '/sc203-')+kernel_job
    target=Path('outputs/v25/jobs')/job;history=[]
    if args.attempt>1:
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'v24'))
        from dispatch_io import read_status
        prior=json.loads((target/'manifest.json').read_text())
        assert prior['status']=='ERROR' and prior['end_utc'] and prior['attempt']==args.attempt-1
        assert not prior['outputs'] and not prior.get('remote_only_outputs'), 'Archive measured outputs separately before retry'
        assert read_status(prior['account'],prior['kernel_ref'])=='ERROR', 'Never retry a live or complete ref'
        assert prior['resume_origin']==args.origin and sha(target/'run.py')==prior['script_sha256']
        archive=Path('outputs/v25/provenance/failed_attempts')/(job+'-attempt-'+str(prior['attempt']))
        archive.mkdir(parents=True,exist_ok=False);saved=[]
        for name in ['manifest.json','run.py','kernel-metadata.json','kernel.log']:
            source=target/name
            if not source.exists():continue
            dest=archive/name;shutil.copyfile(source,dest)
            assert sha(dest)==sha(source) and dest.stat().st_size==source.stat().st_size
            saved.append(dict(ref=str(dest),sha256=sha(dest),bytes=dest.stat().st_size))
        history=prior.get('attempt_history',[])+[dict(attempt=prior['attempt'],kernel_ref=prior['kernel_ref'],
            status='ERROR',read_only_status_verified_utc=datetime.now(timezone.utc).isoformat(),evidence=saved,
            failure='CSV newline conversion in package; frozen byte guard rejected before numerical validation')]
        inputs.extend(dict(ref=r['ref'],sha256=r['sha256']) for r in saved)
    else:
        assert not target.exists(), 'Existing job must be polled, not overwritten'
    spec.update(job=job,account=owner,kernel_ref=kernel_ref,
        code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),source_hashes={n:encoded(v) for n,v in files.items()})
    for name,source in files.items():
        if name.endswith('.py'):ast.parse(source,filename=name)
    blob=base64.b64encode(zlib.compress(json.dumps(dict(spec=spec,files=files)).encode(),9)).decode()
    source='\n'.join(['import base64,json,sys,zlib','from pathlib import Path','BLOB="'+blob+'"',
        "if __name__=='__main__':",'    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))',
        "    for n,s in b['files'].items():Path(n).write_text(s)","    sys.path.insert(0,str(Path.cwd()))",
        '    from full40_aggregate_worker import main',"    main(b['spec'])",''])
    if not args.tests:
        runtime=folder/'collected/runtime-lock.json'
        assert any(e['path']==str(runtime) and e['sha256']==sha(runtime) for e in resume['origin']['outputs'])
        expected=json.loads(runtime.read_text())['packages']['numpy']
        guard='    import numpy as np\n    assert np.__version__=='+repr(expected)+', "Frozen NumPy runtime required"\n'
        source=source.replace('    from full40_aggregate_worker import main\n',guard+'    from full40_aggregate_worker import main\n')
        inputs.append(dict(ref=str(runtime),sha256=sha(runtime)))
    ast.parse(source);assert len(source.encode())<1_000_000
    target.mkdir(exist_ok=args.attempt>1);(target/'run.py').write_text(source)
    meta=dict(id=spec['kernel_ref'],title='SC203 '+kernel_job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[],kernel_sources=[])
    m=dict(account=owner,kernel_ref=spec['kernel_ref'],code_commit=spec['code_commit'],inputs=inputs,
        source_hashes=spec['source_hashes'],script_sha256=sha(target/'run.py'),outputs=[],start_utc=None,end_utc=None,
        gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=1200,attempt=args.attempt,
        created_utc=datetime.now(timezone.utc).isoformat(),result_path='ear-pair/result.json',collect_roots=['ear-pair'],
        code=spec['code'],phase='acceptance' if args.tests else 'full40_aggregate',source_ids=spec['source_ids'],
        resume_origin=args.origin,contract_sha256=resume['contract_sha256'],frozen_worker_sha256=resume['origin']['source_hashes']['ear_pair_worker.py'],
        attempt_history=history,session_type='CPU')
    for name,value in [('manifest.json',m),('kernel-metadata.json',meta)]:
        (target/name).write_text(json.dumps(value,indent=2)+'\n')
    print(json.dumps(dict(job=job,status='PREPARED',script_bytes=len(source.encode()),local_scientific_calls=0)))


if __name__=='__main__':main()
