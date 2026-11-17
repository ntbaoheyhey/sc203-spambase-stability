"""Package verified K2/K3 pilot summaries; source statistics run on Kaggle."""
import argparse,ast,base64,hashlib,json,subprocess,sys,zlib
from datetime import datetime,timezone
from pathlib import Path
sys.path.insert(0,'scripts/v25')
from prepare_t0 import unpack
from prepare_ear_pair import verified

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    parser=argparse.ArgumentParser();parser.add_argument('item',choices=['k2','k3'])
    parser.add_argument('--score-attempt',type=int,choices=[1,2,3],default=1);args=parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    cp=Path('outputs/v26/cohorts')/(args.item+'_train64.json');cohort=json.loads(cp.read_text())
    inputs=[cp,Path('docs/v26/prereg')/(args.item.upper()+'.md')]
    parts={s:[] for s in (['common'] if args.item=='k2' else ['common','full'])};refs=[];seen=set()
    for i in range(4):
        job=f'v26-{args.item}-score-pilot-p{i}-r{args.score_attempt}'
        p,m,r=verified(job,'boundary-score/result.json')
        assert r['status']=='COMPLETE_BOUNDARY_PILOT_SCORE_PART' and r['n_sources']==4
        assert r['cohort_sha256']==sha(cp) and not seen.intersection(r['source_ids']);seen.update(r['source_ids'])
        for pin in m['outputs']:assert sha(pin['path'])==pin['sha256']
        fp,fm,fr=verified(job,'boundary-score/fixtures.json')
        assert fr['tests']==7 and fr['all_pass']
        for name,path in [('test_boundary_score.py','tests/v26/test_boundary_score.py'),('boundary_contract.py','scripts/v26/boundary_contract.py')]:
            assert sha(path)==m['source_hashes'][name]
        inputs.extend([p,fp]);refs.append(m['kernel_ref'])
        assert {s['support_id'] for s in r['supports']}==set(parts)
        for support in r['supports']:
            parts[support['support_id']].append(dict(ref=m['kernel_ref'],result_path='boundary-score/'+support['result_path'],sha256=support['sha256']))
    assert seen==set(cohort['pilot_source_ids'])
    ip,im,ir=verified(f'v26-{args.item}-inference-pilot-r1','boundary-inference/result.json')
    assert ir['cohort_sha256']==sha(cp) and ir['n_sources']==16;inputs.append(ip)
    prior=unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'))
    fad=unpack(Path('outputs/v25/jobs/a-analysis-joint-reference16-r1/run.py'))
    proof,pm,pr=verified('a-analysis-reference-tests-r1','a-stats-tests/result.json')
    assert pr['all_pass'] and pr['tests']==9 and pr['actual_train_reference_probe']['passed'];inputs.append(proof)
    assert hashlib.sha256(fad['files']['pinned_fad.py'].encode()).hexdigest()==pm['source_hashes']['pinned_fad.py']
    files={n:prior['files'][n] for n in ['offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json']}
    files['pinned_fad.py']=fad['files']['pinned_fad.py']
    paths={'pilot_aggregate.py':'scripts/v26/pilot_aggregate.py','pilot_contract.py':'scripts/v26/pilot_contract.py',
           'boundary_aggregate.py':'scripts/v26/boundary_aggregate.py','boundary_contract.py':'scripts/v26/boundary_contract.py',
           'k4_contract.py':'scripts/v26/k4_contract.py','test_pilot_decision.py':'tests/v26/test_pilot_decision.py',
           'test_boundary_score.py':'tests/v26/test_boundary_score.py'}
    files.update({n:Path(p).read_text() for n,p in paths.items()})
    for n,s in files.items():
        if n.endswith('.py'):ast.parse(s,filename=n)
    job=f'v26-{args.item}-aggregate-pilot-r1';ref='aajayagh/sc203-'+job
    model_arms=(['hard','peak','L1','L5','carry_hard','carry_peak','carry_L1','carry_L5'] if args.item=='k2' else ['B645','Z646','R646'])
    baseline='hard' if args.item=='k2' else 'B645'
    pairs=([['peak','hard'],['L1','hard'],['L5','hard'],['carry_hard','hard'],['carry_peak','carry_hard'],['carry_L1','carry_hard'],['carry_L5','carry_hard']]
           if args.item=='k2' else [['Z646','B645'],['R646','B645']])
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    spec=dict(job=job,kernel_ref=ref,account='aajayagh',code_commit=commit,item=args.item,phase='pilot',
              cohort=cohort,cohort_sha256=sha(cp),parts_by_support=parts,arms=['C','X']+model_arms,contrasts=pairs,baseline_arm=baseline,
              offline_bootstrap=dict(prior['spec']['offline_bootstrap'],account='aajayagh'))
    spec['analysis_regions']=['head','tail','whole']+(['last3'] if args.item=='k3' else [])
    spec['inference_runtime']=dict(arms=model_arms,model_load_s_by_worker=ir['model_load_s_by_worker'],worker_wall_s=ir['wall_s'],
        rows=[dict(source_id=r['source_id'],arms={a:r['arms'][a]['record']['pipeline_s_including_export'] for a in model_arms}) for r in ir['rows']])
    if args.item=='k2':
        spec['decoder_ranges']=[dict(source_id=r['source_id'],domain=r['vocal_class'],group=r['stratum'],
            arms={a:r['arms'][a]['record']['raw_decoder_ranges'] for a in model_arms}) for r in ir['rows']]
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code='import base64,json,sys,zlib\nfrom pathlib import Path\nBLOB="'+blob+'"\nif __name__=="__main__":\n    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n    for n,s in b["files"].items():Path(n).write_text(s)\n    sys.path.insert(0,str(Path.cwd()))\n    from offline_bootstrap_worker import main as bootstrap\n    bootstrap(b["spec"]["offline_bootstrap"])\n    from boundary_aggregate import main\n    main(b["spec"])\n'
    ast.parse(code);folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False);(folder/'run.py').write_text(code)
    wp=Path('outputs/v25/provenance/wheels_aajayagh.json');w=json.loads(wp.read_text())
    assert w['private_verified'] and w['owner']=='aajayagh' and not w['error'];inputs.append(wp)
    meta=dict(id=ref,title='SC203 '+job,code_file='run.py',language='python',kernel_type='script',is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[w['ref']],kernel_sources=refs)
    m=dict(account='aajayagh',kernel_ref=ref,code_commit=commit,inputs=[dict(ref=str(p),sha256=sha(p)) for p in inputs],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},script_sha256=sha(folder/'run.py'),outputs=[],
        start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=43200,attempt=1,
        created_utc=datetime.now(timezone.utc).isoformat(),result_path='boundary-aggregate/result.json',collect_roots=['boundary-aggregate','runtime-lock.json'],
        collect_extra_paths=['boundary-aggregate/'+support+'/'+name+'.png' for support in parts for name in ['native1s','context10s','block2048','phase2048']],source_ids=cohort['pilot_source_ids'])
    for n,value in [('kernel-metadata.json',meta),('manifest.json',m)]:(folder/n).write_text(json.dumps(value,indent=2)+'\n')
    print(json.dumps(dict(job=job,sources=16,submitted=False)))

if __name__=='__main__':main()
