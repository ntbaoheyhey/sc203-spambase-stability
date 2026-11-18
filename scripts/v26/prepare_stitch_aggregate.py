"""Bind sixteen verified K7 score parts without computing local statistics."""
import argparse,ast,base64,hashlib,json,subprocess,sys,zlib
from datetime import datetime,timezone
from pathlib import Path
sys.path.insert(0,'scripts/v25')
from prepare_t0 import unpack
from prepare_ear_pair import verified


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--latent',action='store_true');args=parser.parse_args()
    prefix='v26-k7-latent' if args.latent else 'v26-k7'
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    cp=Path('outputs/v26/cohorts/k7_train64.json');cohort=json.loads(cp.read_text());ids=cohort['pilot_source_ids']
    inputs=[cp,Path('docs/v26/prereg/K7.md'),Path('docs/v26/prereg/K7_WAVEFORM_IMPLEMENTATION.md'),Path('docs/v26/prereg/K7_AGGREGATION_IMPLEMENTATION.md')]
    profile_receipt=Path('outputs/v29/provenance/k7_decision_source_bindings.json')
    profile_binding=json.loads(profile_receipt.read_text())
    assert profile_binding['scientific_contracts_unchanged'] and profile_binding['metric_outputs_compared'] is False
    inputs.extend([profile_receipt,Path('docs/v29/K7_DECISION_PROFILE.md')])
    if args.latent:inputs.append(Path('docs/v26/prereg/K7_LATENT_IMPLEMENTATION.md'))
    parts=[];refs=[];seen=set();source_binding=None;owner=None
    for part,sid in enumerate(ids):
        p,m,r=verified(f'{prefix}-score-pilot-p{part:02d}-r1','stitch-score/result.json')
        assert r['status']=='COMPLETE_K7_PAIRED_SCORE_PART' and r['source_ids']==[sid] and r['n_sources']==1
        assert r['scoring_profile']==m['scoring_profile']=='decision'
        audit=Path('outputs/v29/provenance/k7_collections')/(f'{prefix}-score-pilot-p{part:02d}-r1.json')
        checked=json.loads(audit.read_text())
        assert checked['result_sha256']==sha(p) and checked['source_ids']==[sid]
        inputs.append(audit)
        if owner is None: owner = m['account']
        assert owner in ['lquangnhtt', 'aajayagh', 'tietietie']
        assert r['cohort_sha256']==sha(cp) and m['account']==owner
        if source_binding is None:source_binding=m['source_hashes']
        assert m['source_hashes']==source_binding
        for pin in m['outputs']:assert sha(pin['path'])==pin['sha256']
        assert sid not in seen;seen.add(sid);parts.append(dict(ref=m['kernel_ref'],sha256=sha(p)))
        inputs.append(p);refs.append(m['kernel_ref'])
    assert len(seen)==16
    wheels_path=Path('outputs/v25/provenance')/f'wheels_{owner}.json'
    wheels=json.loads(wheels_path.read_text())
    assert wheels['owner']==owner and wheels['private_verified'] and not wheels['error']
    inputs.append(wheels_path)
    ip,im,ir=verified(prefix+'-inference-pilot-r1',('latent-inference' if args.latent else 'stitch-inference')+'/result.json')
    assert ir['cohort_sha256']==sha(cp) and ir['source_ids']==ids and im['account']==owner;inputs.append(ip)
    old=unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'));fad=unpack(Path('outputs/v25/jobs/a-analysis-joint-reference16-r1/run.py'))
    files={n:old['files'][n] for n in ['offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json']}
    files['pinned_fad.py']=fad['files']['pinned_fad.py']
    fp,fm,fr=verified('a-analysis-reference-tests-r1','a-stats-tests/result.json')
    assert fr['all_pass'] and fr['tests']==9 and fr['actual_train_reference_probe']['passed'];inputs.append(fp)
    assert hashlib.sha256(files['pinned_fad.py'].encode()).hexdigest()==fm['source_hashes']['pinned_fad.py']
    for n in ['stitch_aggregate.py','stitch_contract.py','pilot_contract.py','k4_contract.py']:files[n]=Path('scripts/v26',n).read_text()
    for n in ['test_stitch_score.py','test_stitch_aggregate.py']:files[n]=Path('tests/v26',n).read_text()
    if args.latent:
        files['k7_latent_aggregate.py']=Path('scripts/v28/k7_latent_aggregate.py').read_text()
        files['test_k7_latent_decision.py']=Path('tests/v28/test_k7_latent_decision.py').read_text()
        dp,dm,dr=verified('v26-k7-latent-decision-tests-r1','latent-decision-tests/result.json')
        assert dr['all_pass'] and dr['tests']==6;inputs.append(dp)
        for n in ['k7_latent_aggregate.py','test_k7_latent_decision.py']:
            assert hashlib.sha256(files[n].encode()).hexdigest()==dm['source_hashes'][n]
    for job,root,count,names in [('v26-k7-score-tests-r1','stitch-score-tests',9,['stitch_contract.py','pilot_contract.py','k4_contract.py','test_stitch_score.py']),
        ('v26-k7-aggregate-tests-r1','stitch-aggregate-tests',4,['stitch_aggregate.py','test_stitch_aggregate.py'])]:
        p,m,r=verified(job,root+'/result.json');assert r['all_pass'] and r['tests']==count;inputs.append(p)
        for n in names:
            actual=hashlib.sha256(files[n].encode()).hexdigest()
            if n=='stitch_aggregate.py':
                assert m['source_hashes'][n]==profile_binding['legacy'][n] and actual==profile_binding['current'][n]
            else:assert actual==m['source_hashes'][n]
    for n,s in files.items():
        if n.endswith('.py'):ast.parse(s,filename=n)
    arms=['W_grid','L_grid'] if args.latent else ['O','L10','E10','L5','L15','N10']
    job=prefix+'-aggregate-pilot-r1';ref=owner+'/sc203-'+job
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    spec=dict(job=job,account=owner,kernel_ref=ref,code_commit=commit,item='k7b' if args.latent else 'k7',phase='pilot',
        cohort=cohort,cohort_sha256=sha(cp),parts=parts,scoring_profile='decision',arms=(['C'] if args.latent else ['C','X'])+arms,
        contrasts=[['L_grid','W_grid']] if args.latent else [[a,'L10'] for a in ['O','E10','L5','L15','N10']],
        offline_bootstrap=dict(old['spec']['offline_bootstrap'],account=owner),
        inference_runtime=dict(arms=arms,model_load_s_by_worker=ir['model_load_s_by_worker'],worker_wall_s=ir['wall_s'],
            rows=[dict(source_id=r['source_id'],input_assembly_s=r['input_assembly_s'],
                arms={a:r['arms'][a]['record']['pipeline_s_including_export'] for a in arms}) for r in ir['rows']]))
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code=('import base64,json,sys,zlib\nfrom pathlib import Path\nBLOB="'+blob+'"\nif __name__=="__main__":\n'
        '    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n'
        '    for n,s in b["files"].items():Path(n).write_text(s)\n'
        '    sys.path.insert(0,str(Path.cwd()))\n'
        '    from offline_bootstrap_worker import main as bootstrap\n    bootstrap(b["spec"]["offline_bootstrap"])\n'
        '    from stitch_aggregate import main\n    main(b["spec"])\n')
    if args.latent:code=code.replace('from stitch_aggregate import main','from k7_latent_aggregate import main')
    ast.parse(code);assert len(code.encode())<1_000_000
    folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False);(folder/'run.py').write_text(code)
    meta=dict(id=ref,title='SC203 '+job,code_file='run.py',language='python',kernel_type='script',is_private=True,
        enable_gpu=False,enable_internet=False,dataset_sources=[wheels['ref']],kernel_sources=refs)
    m=dict(account=owner,kernel_ref=ref,code_commit=commit,inputs=[dict(ref=str(p),sha256=sha(p)) for p in inputs],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},script_sha256=sha(folder/'run.py'),
        outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=43200,
        attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),result_path='stitch-aggregate/result.json',
        collect_roots=['stitch-aggregate','runtime-lock.json'],collect_extra_paths=[],source_ids=ids,scoring_profile='decision')
    if args.latent:m.update(result_path='latent-aggregate/result.json',
        collect_roots=['latent-aggregate','runtime-lock.json'],collect_extra_paths=['latent-aggregate/primary-contrasts.png'])
    for n,obj in [('manifest.json',m),('kernel-metadata.json',meta)]:(folder/n).write_text(json.dumps(obj,indent=2)+'\n')
    print(json.dumps(dict(job=job,sources=16,submitted=False)))


if __name__=='__main__':main()
