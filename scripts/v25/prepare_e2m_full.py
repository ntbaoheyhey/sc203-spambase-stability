"""Package frozen E2m source shards and a strict CPU full-cohort union."""
import argparse,ast,base64,hashlib,json,subprocess,zlib
from datetime import datetime,timezone
from pathlib import Path
from prepare_ear_pair import verified,sha
from prepare_t0 import unpack


def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['tests','shard','aggregate'])
    p.add_argument('--part',type=int);args=p.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    plan_path=Path('outputs/v25/cohorts/e2m_full_plan.json');plan=json.loads(plan_path.read_text())
    original=Path('outputs/v25/jobs')/plan['pilot_job']
    old=unpack(original/'run.py');pm=json.loads((original/'manifest.json').read_text())
    assert pm['status']=='COMPLETE'
    for n,s in old['files'].items():assert hashlib.sha256(s.encode()).hexdigest()==pm['source_hashes'][n]
    files={n:Path(path).read_text() for n,path in {
        'e2m_full_union.py':'scripts/v25/e2m_full_union.py','e2m_full_worker.py':'scripts/v25/e2m_full_worker.py',
        'test_e2m_full_union.py':'tests/v25/test_e2m_full_union.py'}.items()}
    files['runlog.py']=old['files']['runlog.py'];files['ear_validation.py']=old['files']['ear_validation.py']
    common_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()}
    inputs=[dict(ref=str(q),sha256=sha(q)) for q in [plan_path,original/'run.py',Path('docs/v25/learn/MUTED_INSTRUMENT.md')]]
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    if args.action!='tests':
        proof,tm,tr=verified('ear-pair-e2m-full-tests-r1','ear-pair/result.json')
        assert tr['all_pass'] and tr['tests']==7
        assert tm['source_hashes']==common_hashes
        inputs.append(dict(ref=str(proof),sha256=sha(proof)))
    if args.action=='shard':
        shard=next(s for s in plan['shards'] if s['part']==args.part)
        owner=shard['account'];job=shard['job'];ref=owner+'/sc203-e2m-full-p'+str(args.part)+'-r1'
        receipt=Path('outputs/v25/provenance')/('mentor-muted-'+owner+'-r1.json')
        transport=json.loads(receipt.read_text())
        assert transport['owner']==owner and transport['private_verified'] and transport['state']=='PRIVATE_VERIFIED'
        assert not transport['sharing_changes']
        transport_job=Path('outputs/v25/jobs')/transport['transport_job']
        assert json.loads((transport_job/'manifest.json').read_text())['e2m_plan_sha256']==sha(plan_path)
        pins={r['path']:r['sha256'] for r in transport['pins']}
        ap,_,ar=verified('t5-assets-r2','t5-assets/result.json')
        assert pins['t5-assets/result.json']==sha(ap)==plan['assets_sha256']
        for row in ar['rows']:
            if row['source_id'] not in shard['source_ids']:continue
            for role in ['C','Cv']:assert pins['t5-assets/'+row[role+'_file']]==row[role+'_sha256']
        wheels_path=Path('outputs/v25/provenance')/('wheels_'+owner+'.json')
        wheels=json.loads(wheels_path.read_text())
        assert wheels['owner']==owner and wheels['private_verified'] and not wheels['sharing_changes']
        assert wheels['archive_sha256']==old['spec']['bootstrap']['archive_sha256']
        files=old['files'];spec=dict(old['spec']);spec.pop('resume')
        spec.update(job=job,account=owner,kernel_ref=ref,code_commit=commit,source_ids=shard['source_ids'],phase='shard')
        spec['bootstrap']=dict(spec['bootstrap'],account=owner)
        source=(original/'run.py').read_text()
        timeout=shard['timeout_s'];gpu=True;datasets=[transport['ref'],wheels['ref']]
        inputs.extend(dict(ref=str(q),sha256=sha(q)) for q in [receipt,wheels_path])
    else:
        owner='cementtttt';job='ear-pair-e2m-full-'+('tests-r1' if args.action=='tests' else 'aggregate-r1')
        ref=owner+'/sc203-e2m-'+('full-tests-r1' if args.action=='tests' else 'full-aggregate-r1')
        spec=dict(job=job,account=owner,kernel_ref=ref,code_commit=commit,tests_only=args.action=='tests',
            plan=plan,source_hashes=common_hashes)
        if args.action=='aggregate':
            parts=[]
            for label,name,ids in [('pilot',plan['pilot_job'],plan['pilot_source_ids'])]+[
                (s['job'],s['job'],s['source_ids']) for s in plan['shards']]:
                result,m,data=verified(name,'ear-pair/result.json')
                raw=result.parent/'records.jsonl'
                assert any(o['path']==str(raw) and o['sha256']==sha(raw) for o in m['outputs'])
                assert data['records_sha256']==sha(raw) and data['official_split']=='train'
                bundle=unpack(Path('outputs/v25/jobs')/name/'run.py')
                for k,v in plan['contract'].items():
                    if k=='measurement_source_hashes':
                        assert all(bundle['spec']['source_hashes'][n]==h for n,h in v.items())
                    else:assert bundle['spec'][k]==v
                assert bundle['spec']['source_ids']==ids
                assert data['n_sources']==len(ids)
                parts.append(dict(part=label,job=name,source_ids=ids,records_text=raw.read_text(),
                    records_sha256=sha(raw),official_split='train',contract_sha256=plan['contract_sha256'],
                    result_sha256=sha(result),kernel_ref=m['kernel_ref']))
                inputs.extend(dict(ref=str(q),sha256=sha(q)) for q in [result,raw])
            spec['parts']=parts
        source="import base64,json,zlib,sys\nfrom pathlib import Path\nBLOB=\"PLACEHOLDER\"\n"
        source+="if __name__=='__main__':\n    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n"
        source+="    for n,s in b['files'].items():Path(n).write_text(s)\n    sys.path.insert(0,str(Path.cwd()))\n"
        source+="    from e2m_full_worker import main\n    main(b['spec'])\n"
        timeout=1200;gpu=False;datasets=[]
    for n,s in files.items():
        if n.endswith('.py'):ast.parse(s,filename=n)
    spec['source_hashes']={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()}
    blob=base64.b64encode(zlib.compress(json.dumps(dict(spec=spec,files=files)).encode(),9)).decode()
    begin=source.index('BLOB="')+6;end=source.index('"',begin)
    source=source[:begin]+blob+source[end:]
    ast.parse(source);assert len(source.encode())<1_000_000
    folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False);(folder/'run.py').write_text(source)
    meta=dict(id=ref,title='SC203 E2m '+job.removeprefix('ear-pair-e2m-'),code_file='run.py',
        language='python',kernel_type='script',is_private=True,enable_gpu=gpu,enable_internet=False,
        dataset_sources=datasets,kernel_sources=[])
    manifest=dict(account=owner,kernel_ref=ref,code_commit=commit,inputs=inputs,source_hashes=spec['source_hashes'],
        script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,
        status='PREPARED',failure_cause=None,timeout_s=timeout,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='ear-pair/result.json',collect_roots=['ear-pair','ear-gate-tests.log','runtime-lock.json'],
        source_ids=spec.get('source_ids',plan['source_ids']),code='E2m',phase=args.action,
        e2m_plan_sha256=sha(plan_path),measurement_contract_sha256=plan['contract_sha256'],
        budget_scope='mentor; separate from Phase A')
    for n,row in [('manifest.json',manifest),('kernel-metadata.json',meta)]:
        (folder/n).write_text(json.dumps(row,indent=2)+'\n')
    print(job,'PREPARED',len(source.encode()))


if __name__=='__main__':main()
