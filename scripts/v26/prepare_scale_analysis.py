"""Bind64 K1+ scores; prepare one descriptive job and ten pinned FAD shards."""
import ast,base64,hashlib,json,struct,subprocess,sys,zlib
from datetime import datetime,timezone
from pathlib import Path
sys.path.insert(0,'scripts/v25')
from prepare_t0 import unpack
from prepare_ear_pair import verified


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def package(job,owner,files,spec,inputs,root,refs=(),extra=()):
    for name,source in files.items():
        if name.endswith('.py'):ast.parse(source,filename=name)
    old=unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'))
    spec=dict(spec,job=job,account=owner,kernel_ref=owner+'/sc203-'+job,
        code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        offline_bootstrap=dict(old['spec']['offline_bootstrap'],account=owner))
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    module={'scale-descriptive':'pilot_aggregate','scale-fad':'scale_fad_worker','scale-finish':'scale_finish_worker',
            'heldout-scalars':'heldout_scalar_worker','heldout-fad':'heldout_fad_worker','heldout-finish':'heldout_finish_worker',
            'k7-scale-scalars':'k7_scale_scalar_worker','k7-scale-fad':'k7_scale_fad_worker',
            'k7-scale-finish':'k7_scale_finish_worker','k7-scale-tests':'k7_scale_test_worker',
            'boundary-workspace-tests':'boundary_workspace_test_worker',
            'embedding-transport':'embedding_transport_worker',
            'embedding-transport-tests':'embedding_transport_test_worker',
            'k7-embedding-tests':'k7_embedding_test_worker','owner-aggregate':'k1plus_owner_aggregate',
            'heldout-owner-aggregate':'heldout_owner_aggregate',
            'k7-owner-aggregate':'k7_owner_aggregate'}[root]
    code=('import base64,json,sys,zlib\nfrom pathlib import Path\nBLOB="'+blob+'"\n'
        'if __name__=="__main__":\n'
        '    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n'
        '    for n,s in b["files"].items():Path(n).write_text(s)\n'
        '    sys.path.insert(0,str(Path.cwd()))\n'
        '    from offline_bootstrap_worker import main as bootstrap\n    bootstrap(b["spec"]["offline_bootstrap"])\n'
        '    from '+module+' import main\n    main(b["spec"])\n')
    ast.parse(code);assert len(code.encode())<1_000_000,'Metadata package too large; no save or implicit lossy conversion'
    wp=Path('outputs/v25/provenance/wheels_'+owner+'.json');w=json.loads(wp.read_text())
    assert w['owner']==owner and w['private_verified'] and not w['error']
    meta=dict(id=spec['kernel_ref'],title='SC203 '+job,code_file='run.py',language='python',kernel_type='script',is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[w['ref']],kernel_sources=list(refs))
    manifest=dict(account=owner,kernel_ref=spec['kernel_ref'],code_commit=spec['code_commit'],
        inputs=[dict(ref=str(p),sha256=sha(p)) for p in [*inputs,wp]],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},script_sha256=hashlib.sha256(code.encode()).hexdigest(),
        outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=43200,
        attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),result_path=root+'/result.json',collect_roots=[root,'runtime-lock.json'],
        collect_extra_paths=list(extra),source_ids=spec.get('source_ids',spec.get('analysis_source_ids')),phase='scale')
    return dict(job=job,code=code,manifest=manifest,metadata=meta)


def legacy_transport_main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    cp=Path('outputs/v26/cohorts/k1plus_train64.json');cohort=json.loads(cp.read_text());ids=cohort['source_ids']
    assert len(ids)==len(set(ids))==64 and ids[:16]==cohort['pilot_source_ids']
    gate,_,gr=verified('v26-k1plus-aggregate-pilot-r1','pilot-aggregate/result.json')
    assert gr['cohort_sha256']==sha(cp) and gr['next_action']=='SCALE_TO_64'
    fixture,fm,fr=verified('v26-k1plus-scale-tests-r1','scale-tests/result.json')
    assert fr['all_pass'] and fr['tests']==17
    for name,path in [('scale_contract.py','scripts/v26/scale_contract.py'),('test_scale_contract.py','tests/v26/test_scale_contract.py')]:assert sha(path)==fm['source_hashes'][name]
    inputs=[cp,gate,fixture,Path('docs/v26/prereg/K1plus.md'),Path('docs/v26/prereg/K1PLUS_SCALE_IMPLEMENTATION.md')]
    parts=[];refs=[];seen=set();bindings=set();whole={};runtimes=[];loads=[];job_walls=[]
    inference_binding=None;score_binding=None
    # One pilot16 plus three new16 blocks; the historical pilot is reused unchanged.
    for phase in ['pilot','scale-p0','scale-p1','scale-p2']:
        ip,im,ir=verified(f'v26-k1plus-inference-{phase}-r1','k1plus-inference/result.json')
        assert ir['cohort_sha256']==sha(cp) and ir['n_sources']==16 and im['account']=='aajayagh'
        expected_ids=ids[:16] if phase=='pilot' else ids[16+16*int(phase[-1]):32+16*int(phase[-1])]
        assert set(ir['source_ids'])==set(expected_ids)
        bound={k:v for k,v in im['source_hashes'].items() if k!='k1plus_inference_worker.py'}
        if inference_binding is None:inference_binding=bound
        assert bound==inference_binding,'Same engine/model/config for all64 sources'
        inputs.append(ip);loads.extend(ir['model_load_s_by_worker']);job_walls.append(ir['wall_s'])
        for row in ir['rows']:
            runtimes.append(dict(source_id=row['source_id'],arms={a:row['arms'][a]['record']['pipeline_s_including_export'] for a in ['S_on','S_off','S_fix']}))
        for part in range(4):
            p,m,r=verified(f'v26-k1plus-score-{phase}-p{part}-r1','paired-score/result.json')
            assert r['status']=='COMPLETE_FRESH_PAIRED_SCORE_PART' and r['item']=='k1plus' and r['n_sources']==4
            assert r['cohort_sha256']==sha(cp) and m['account']=='aajayagh'
            assert set(r['source_ids'])==set(expected_ids[part::4])
            if score_binding is None:score_binding=m['source_hashes']
            assert m['source_hashes']==score_binding,'No scorer change across pilot/scale'
            assert not seen.intersection(r['source_ids']);seen.update(r['source_ids']);bindings.add(r['evaluator_binding'])
            parts.append(dict(ref=m['kernel_ref'],sha256=sha(p)));refs.append(m['kernel_ref']);inputs.append(p)
            for pin in m['outputs']:assert sha(pin['path'])==pin['sha256']
            available={Path(o['path']).relative_to(p.parent).as_posix():o for o in m['outputs'] if Path(o['path']).is_relative_to(p.parent)}
            for entry in r['files']:
                rel=entry['path']
                if not rel.startswith('embeddings/'):continue
                assert rel in available and available[rel]['sha256']==entry['sha256'],'Whole embeddings must be collected, never silently truncated'
                for line in (p.parent/rel).read_text().splitlines():
                    row=json.loads(line)
                    if row['region']!='whole' or row['arm'] not in ['C','S_on','S_off']:continue
                    key=(row['source_id'],row['arm'],row['aligned']);assert key not in whole;whole[key]=row['embedding']
    assert seen==set(ids) and len(bindings)==1 and len(runtimes)==64 and {r['source_id'] for r in runtimes}==set(ids)
    assert len(whole)==64*3*2
    embedding={key:{arm:[whole[sid,arm,aligned] for sid in ids] for arm in ['C','S_on','S_off']} for key,aligned in [('raw',False),('aligned',True)]}
    for group in embedding.values():
        for rows in group.values():assert len(rows)==64 and all(len(v)==512 for v in rows)
    encoded=json.dumps(embedding,sort_keys=True,separators=(',',':'),allow_nan=False).encode();embedding_sha=hashlib.sha256(encoded).hexdigest()
    old=unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'));fad=unpack(Path('outputs/v25/jobs/a-analysis-joint-reference16-r1/run.py'))
    shared={n:old['files'][n] for n in ['offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json']}
    shared['pinned_fad.py']=fad['files']['pinned_fad.py']
    assert hashlib.sha256(shared['pinned_fad.py'].encode()).hexdigest()==fm['source_hashes']['pinned_fad.py']
    from prepare_embedding_transport import ensure_transport, verified_transport_tests
    inputs.append(verified_transport_tests())
    owners=['sirvesta128','mnhcutephoomaique','vientaifjs','tietietie','cementtttt','tnpham1710']
    transport=ensure_transport('v26-k1plus',owners,embedding,['C','S_on','S_off'],64,shared,inputs)
    if transport is None:return
    files=dict(shared)
    for name,path in [('pilot_aggregate.py','scripts/v26/pilot_aggregate.py'),('pilot_contract.py','scripts/v26/pilot_contract.py'),('test_pilot_decision.py','tests/v26/test_pilot_decision.py')]:files[name]=Path(path).read_text()
    spec=dict(item='k1plus',phase='scale',cohort=cohort,cohort_sha256=sha(cp),parts=parts,
        arms=['C','X','S_on','S_off','S_fix'],contrasts=[['S_on','S_off'],['S_fix','S_off'],['chunk2','S_off']],
        primary_arm='S_on',baseline_arm='S_off',analysis_source_ids=ids,output_root='scale-descriptive',
        decision_override=dict(next_action='AWAIT_PINNED_FAD_CI',confirmatory_WIN=False),
        inference_runtime=dict(arms=['S_on','S_off','S_fix'],rows=runtimes,model_load_s_by_worker=loads,worker_wall_s_by_job=job_walls,
            worker_wall_s=sum(job_walls)),inference_source_hashes=inference_binding,score_source_hashes=score_binding)
    # Summing recorded runtimes is metadata accounting, not a local statistical estimate.
    packages=[package('v26-k1plus-scale-descriptive-r1','aajayagh',files,spec,inputs,'scale-descriptive',refs,
        ['scale-descriptive/'+n+'.png' for n in ['native1s','context10s','block2048','phase2048']])]
    files=dict(shared,**{n:Path('scripts/v26',n).read_text() for n in ['scale_contract.py','scale_fad_worker.py','embedding_transport.py']})
    for part in range(10):
        owner=owners[part%len(owners)];bound=transport[owner]
        spec=dict(item='k1plus',part=part,start=1000*part,stop=1000*(part+1),draws=10000,seed=20261117,
            source_ids=ids,cohort_sha256=sha(cp),evaluator_binding=next(iter(bindings)),embedding_payload=bound['payload'],
            embeddings_sha256=embedding_sha,pinned_fad_sha256=fm['source_hashes']['pinned_fad.py'],contract_sha256=sha('scripts/v26/scale_contract.py'))
        packages.append(package(f'v26-k1plus-scale-fad-p{part}-r1',owner,files,spec,[*inputs,*bound['receipts']],'scale-fad',bound['refs']))
    assert all(not (Path('outputs/v25/jobs')/p['job']).exists() for p in packages),'Never overwrite prepared/submitted packages'
    for p in packages:
        folder=Path('outputs/v25/jobs')/p['job'];folder.mkdir()
        (folder/'run.py').write_text(p['code'])
        for name,key in [('manifest.json','manifest'),('kernel-metadata.json','metadata')]:(folder/name).write_text(json.dumps(p[key],indent=2)+'\n')
    print(json.dumps(dict(packages=[p['job'] for p in packages],sources=64,numerical_execution=False,submitted=False)))


def main():
    sys.path.insert(0,'scripts/v28')
    from prepare_k1plus_owner_aggregate import main as prepare_owner
    prepare_owner()


if __name__=='__main__':main()
