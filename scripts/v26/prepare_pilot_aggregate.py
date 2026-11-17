"""Package verified fresh-pilot scores; all statistics execute on Kaggle."""
import argparse,ast,base64,hashlib,json,subprocess,sys,zlib
from datetime import datetime,timezone
from pathlib import Path
sys.path.insert(0,'scripts/v25')
from prepare_t0 import unpack
from prepare_ear_pair import verified

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    parser=argparse.ArgumentParser();parser.add_argument('item',choices=['k1plus','k6','k5']);parser.add_argument('--deployable',action='store_true');args=parser.parse_args()
    phase='oracle-pilot' if args.item=='k6' else 'pilot'
    if args.deployable:assert args.item=='k6';phase='deployable-pilot'
    owner='lquangnhtt' if args.item=='k5' else 'aajayagh'
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    cp=Path('outputs/v26/cohorts')/(args.item+'_train64.json');cohort=json.loads(cp.read_text())
    inputs=[cp,Path('docs/v26/prereg')/('K1plus.md' if args.item=='k1plus' else args.item.upper()+'.md')];parts=[];seen=set();refs=[]
    for i in range(4):
        p,m,r=verified(f'v26-{args.item}-score-{phase}-p{i}-r1','paired-score/result.json')
        assert r['status']=='COMPLETE_FRESH_PAIRED_SCORE_PART' and r['cohort_sha256']==sha(cp) and r['n_sources']==4
        assert m['account']==owner and r['item']==args.item
        assert not seen.intersection(r['source_ids']);seen.update(r['source_ids'])
        parts.append(dict(ref=m['kernel_ref'],sha256=sha(p)));refs.append(m['kernel_ref']);inputs.append(p)
        for pin in m['outputs']:assert sha(pin['path'])==pin['sha256']
        if args.item=='k5':
            fp,_,fr=verified(f'v26-k5-score-pilot-p{i}-r1','schedule-score-fixtures/result.json')
            assert fr['all_pass'] and fr['tests']==6;inputs.append(fp)
            for name,path in [('schedule_contract.py','scripts/v26/schedule_contract.py'),('test_schedule_decision.py','tests/v26/test_schedule_decision.py')]:
                assert sha(path)==m['source_hashes'][name]
    assert seen==set(cohort['pilot_source_ids']) and len(seen)==16
    old=unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'))
    fad=unpack(Path('outputs/v25/jobs/a-analysis-joint-reference16-r1/run.py'))
    proof,pm,pr=verified('a-analysis-reference-tests-r1','a-stats-tests/result.json')
    assert pr['all_pass'] and pr['tests']>=9 and pr['actual_train_reference_probe']['passed'];inputs.append(proof)
    assert hashlib.sha256(fad['files']['pinned_fad.py'].encode()).hexdigest()==pm['source_hashes']['pinned_fad.py']
    files={n:old['files'][n] for n in ['offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json']}
    files['pinned_fad.py']=fad['files']['pinned_fad.py']
    for name,path in [('pilot_aggregate.py','scripts/v26/pilot_aggregate.py'),('pilot_contract.py','scripts/v26/pilot_contract.py'),('test_pilot_decision.py','tests/v26/test_pilot_decision.py')]:files[name]=Path(path).read_text()
    if args.item=='k5':
        for name,path in [('schedule_aggregate.py','scripts/v26/schedule_aggregate.py'),('schedule_contract.py','scripts/v26/schedule_contract.py'),('test_schedule_decision.py','tests/v26/test_schedule_decision.py')]:files[name]=Path(path).read_text()
    if args.deployable:
        rp,rm,rr=verified('v26-k6-reference-tests-r1','reference-tests/result.json');assert rr['all_pass'] and rr['tests']==8
        inputs.extend([rp,Path('docs/v26/prereg/K6_DEPLOYABLE_IMPLEMENTATION.md')])
        for name in ['reference_aggregate.py','reference_contract.py']:files[name]=Path('scripts/v26',name).read_text()
        for name in ['reference_contract.py','pilot_contract.py']:assert hashlib.sha256(files[name].encode()).hexdigest()==rm['source_hashes'][name]
    test,tm,tr=verified('v26-pilot-tests-r1','pilot-tests/result.json');assert tr['all_pass'] and tr['tests']==7;inputs.append(test)
    for name in ['pilot_contract.py','test_pilot_decision.py']:assert hashlib.sha256(files[name].encode()).hexdigest()==tm['source_hashes'][name]
    for n,s in files.items():
        if n.endswith('.py'):ast.parse(s,filename=n)
    job=f'v26-{args.item}-aggregate-{phase}-r1';ref=owner+'/sc203-'+job;folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False)
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    arms=['C','X','S_on','S_off','S_fix'] if args.item=='k1plus' else ['C','X','zero_g1','zero_g2','oracle_g1','oracle_g2']
    pairs=[['S_on','S_off'],['S_fix','S_off'],['chunk2','S_off']] if args.item=='k1plus' else [['oracle_g1','zero_g1'],['oracle_g2','zero_g1'],['zero_g2','zero_g1'],['oracle_g2','zero_g2']]
    if args.item=='k5':arms=['C','X','U10','T10','R10'];pairs=[['T10','U10'],['R10','U10']]
    if args.deployable:
        arms=['C','X','zero_g1','zero_g2','input_g1','input_g2','self_g1','self_g2']
        pairs=[[a,'zero_g1'] for a in arms if a not in ['C','X','zero_g1']]
    primary='T10' if args.item=='k5' else ('S_on' if args.item=='k1plus' else 'oracle_g1')
    baseline='U10' if args.item=='k5' else ('S_off' if args.item=='k1plus' else 'zero_g1')
    if args.deployable:primary='input_g1'
    spec=dict(job=job,kernel_ref=ref,account=owner,code_commit=commit,item=args.item,phase=phase,cohort=cohort,cohort_sha256=sha(cp),parts=parts,arms=arms,contrasts=pairs,primary_arm=primary,baseline_arm=baseline,offline_bootstrap=dict(old['spec']['offline_bootstrap'],account=owner))
    inference_root='schedule-inference' if args.item=='k5' else ('k1plus-inference' if args.item=='k1plus' else 'k6-oracle')
    if args.deployable:inference_root='k6-deployable'
    ip,im,ir=verified(f'v26-{args.item}-inference-{phase}-r1',inference_root+'/result.json')
    assert ir['cohort_sha256']==sha(cp) and ir['n_sources']==16;inputs.append(ip)
    runtime_arms=[a for a in arms if a not in ['C','X']]
    runtime_rows={r['source_id']:dict(r['arms']) for r in ir['rows']}
    if args.deployable:
        op,om,prior=verified('v26-k6-inference-oracle-pilot-r1','k6-oracle/result.json');assert ir['oracle_sha256']==sha(op);inputs.append(op)
        for row in prior['rows']:runtime_rows[row['source_id']].update({a:row['arms'][a] for a in ['zero_g1','zero_g2']})
    spec['inference_runtime']=dict(arms=runtime_arms,model_load_s_by_worker=ir['model_load_s_by_worker'],worker_wall_s=ir['wall_s'],
        rows=[dict(source_id=sid,arms={a:row[a]['record']['pipeline_s_including_export'] for a in runtime_arms}) for sid,row in runtime_rows.items()])
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code='import base64,json,sys,zlib\nfrom pathlib import Path\nBLOB="'+blob+'"\nif __name__=="__main__":\n    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n    for n,s in b["files"].items():Path(n).write_text(s)\n    sys.path.insert(0,str(Path.cwd()))\n    from offline_bootstrap_worker import main as bootstrap\n    bootstrap(b["spec"]["offline_bootstrap"])\n    from pilot_aggregate import main\n    main(b["spec"])\n'
    if args.item=='k5':code=code.replace('from pilot_aggregate import main','from schedule_aggregate import main')
    if args.deployable:code=code.replace('from pilot_aggregate import main','from reference_aggregate import main')
    ast.parse(code);(folder/'run.py').write_text(code)
    meta=dict(id=ref,title='SC203 '+job,code_file='run.py',language='python',kernel_type='script',is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'],kernel_sources=refs)
    m=dict(account=owner,kernel_ref=ref,code_commit=commit,inputs=[dict(ref=str(p),sha256=sha(p)) for p in inputs],source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=43200,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),result_path='pilot-aggregate/result.json',collect_roots=['pilot-aggregate','runtime-lock.json'],collect_extra_paths=['pilot-aggregate/'+n+'.png' for n in ['native1s','context10s','block2048','phase2048']],source_ids=cohort['pilot_source_ids'])
    for n,d in [('kernel-metadata.json',meta),('manifest.json',m)]:(folder/n).write_text(json.dumps(d,indent=2)+'\n')
    print(json.dumps(dict(job=job,sources=16,scientific_compute_local=False,submitted=False)))

if __name__=='__main__':main()
