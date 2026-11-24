"""Package one source per CPU job for the frozen 90-second K7 pilot."""
import argparse,ast,base64,hashlib,json,subprocess,sys,zlib
from datetime import datetime,timezone
from pathlib import Path
sys.path[:0]=['scripts/v25','scripts/v28']
from prepare_t0 import unpack
from prepare_ear_pair import verified


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--latent',action='store_true',help='Matched K7b arms; retain existing waveform scores as descriptive anchors')
    parser.add_argument('--scale-part',type=int,choices=range(3))
    parser.add_argument('--stage-attempt',type=int,choices=[1,2,3],default=1)
    args=parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    cp=Path('outputs/v26/cohorts/k7_train64.json');cohort=json.loads(cp.read_text())
    ids=cohort['pilot_source_ids'];plan=None;gate=None
    if args.scale_part is not None:
        from k7_scale_plan import scale_plan
        prefix='v26-k7-latent' if args.latent else 'v26-k7'
        gate,gm,gr=verified(prefix+'-aggregate-pilot-r1',('latent-aggregate' if args.latent else 'stitch-aggregate')+'/result.json')
        assert gr['cohort_sha256']==sha(cp)
        plan=scale_plan(cohort,gr,args.scale_part);ids=plan['source_ids']
    assert len(ids)==len(set(ids))==16
    assert subprocess.check_output(['git','show','HEAD:'+str(cp)])==cp.read_bytes()
    source_root='latent-inference' if args.latent else 'stitch-inference'
    source_job='v26-k7-latent-inference-pilot-r1' if args.latent else 'v26-k7-inference-pilot-r1'
    expected_status='COMPLETE_K7_LATENT_PILOT_INFERENCE' if args.latent else 'COMPLETE_K7_WAVEFORM_PILOT_INFERENCE'
    if plan:
        source_job=prefix+f'-inference-scale-p{args.scale_part}-r1'
        expected_status=expected_status.replace('PILOT','SCALE_PART')
    ip,im,ir=verified(source_job,source_root+'/result.json')
    assert ir['status']==expected_status and ir['cohort_sha256']==sha(cp)
    owner = im['account']
    assert owner in ['lquangnhtt', 'aajayagh', 'tietietie']
    assert ir['n_sources']==16 and ir['source_ids']==ids
    assert len(ir['identity_checks'])==2 and all(r['all_pass'] for r in ir['identity_checks'])
    if plan:assert ir['plan']==plan and ir['pilot_gate_sha256']==sha(gate)
    stage_job=f'v26-k7-stage-scale-p{args.scale_part}-r1' if plan else f'v26-k7-stage-long-proxy-r{args.stage_attempt}'
    sp,sm,sr=verified(stage_job,'fresh-stage/result.json')
    assert sr['phase']==('scale_proxy' if plan else 'long_proxy')
    assert sr['cohort_sha256']==sha(cp) and sr['n_items']==48 and sr['n_sources']==16
    assert ir['stage_sha256']==sha(sp)
    assert sm['account'] == owner
    for pin in im['outputs']+sm['outputs']:assert sha(pin['path'])==pin['sha256']
    inputs=[cp,ip,sp,Path('docs/v26/prereg/K7.md'),Path('docs/v26/prereg/K7_WAVEFORM_IMPLEMENTATION.md'),Path('docs/v26/prereg/K7_AGGREGATION_IMPLEMENTATION.md')]
    if plan:inputs.extend([gate,Path('docs/v26/prereg/K7_SCALE_IMPLEMENTATION.md')])
    if args.latent:
        inputs.append(Path('docs/v26/prereg/K7_LATENT_IMPLEMENTATION.md'))
        lp,lm,lr=verified('v26-k7-latent-tests-r1','latent-tests/result.json')
        assert lr['all_pass'] and lr['tests']==10;inputs.append(lp)
        assert sha('scripts/v28/k7_latent_adapter.py')==lm['source_hashes']['k7_latent_adapter.py']
        assert ir['source_hashes']==im['source_hashes']
    fp,fm,fr=verified('v26-k7-score-tests-r1','stitch-score-tests/result.json')
    assert fr['all_pass'] and fr['tests']==9;inputs.append(fp)
    for n,p in [('stitch_contract.py','scripts/v26/stitch_contract.py'),('k4_contract.py','scripts/v26/k4_contract.py'),
                ('pilot_contract.py','scripts/v26/pilot_contract.py'),('test_stitch_score.py','tests/v26/test_stitch_score.py')]:
        assert sha(p)==fm['source_hashes'][n]
    old=unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'))
    files={n:s for n,s in old['files'].items() if n!='t0_score_worker.py'}
    paths={n:'scripts/v26/'+n for n in ['stitch_score_worker.py','stitch_contract.py','pilot_contract.py','k4_contract.py']}
    paths.update({'test_stitch_score.py':'tests/v26/test_stitch_score.py','segments.py':'src/v25/toolkit/segments.py','align.py':'src/v25/toolkit/align.py'})
    files.update({n:Path(p).read_text() for n,p in paths.items()})
    profile_receipt=Path('outputs/v29/provenance/k7_decision_source_bindings.json')
    profile_binding=json.loads(profile_receipt.read_text())
    assert profile_binding['scientific_contracts_unchanged'] and profile_binding['metric_outputs_compared'] is False
    assert hashlib.sha256(files['stitch_score_worker.py'].encode()).hexdigest()==profile_binding['current']['stitch_score_worker.py']
    inputs.extend([profile_receipt,Path('docs/v29/K7_DECISION_PROFILE.md')])
    if owner=='tietietie':
        access_path=Path('outputs/v29/provenance/k7_metric_mount_readback.json')
        access=json.loads(access_path.read_text())
        assert access['account']==owner and access['read_only'] and not access['sharing_changes']
        required={'lquangnhtt/sc203-v21-pinned-metric-wheels-20261110',
                  'lquangnhtt/sc203-v20-visqol-setup-2-localefix-20261110'}
        assert required<={r['ref'] for r in access['assets'] if r['readable'] and r['private']}
        inputs.append(access_path)
    for n,s in files.items():
        if n.endswith('.py'):ast.parse(s,filename=n)
    arms=['C','W_grid','L_grid'] if args.latent else ['C','X','O','L10','E10','L5','L15','N10']
    if plan:arms=['C']+plan['arms']
    rows={r['source_id']:r for r in ir['rows']}
    stage={r['id']:r for r in sr['rows']};commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    packages=[]
    for part,sid in enumerate(ids):
        row=rows[sid];assert row['common_frames']==3966960 and not row['natural_contiguous_90s']
        pins={p['path']:p for p in row['files']};first=stage[row['item_ids'][0]]
        entry=dict(source_id=sid,item_id=row['item_id'],official_split='train',domain=row['vocal_class'],
                   group=first['stratum'],input_group=first['group'],input_groups=row['input_groups'],arms={})
        for arm in arms:
            if arm in ['C','X']:pin=pins[f'audio/{sid}/{arm}.wav'];relative=pin['path']
            else:
                pin=row['arms'][arm];relative=pin['file']
                assert row['arms'][arm]['record']['valid_support'][0]==0 and row['arms'][arm]['record']['valid_support'][1]>=3966960
                assert pins[relative]['sha256']==pin['sha256']
            entry['arms'][arm]=dict(path=source_root+'/'+relative,sha256=pin['sha256'],source_id=sid,
                                   source_ref=im['kernel_ref'],frames=3969000)
        prefix='v26-k7-latent' if args.latent else 'v26-k7'
        phase_tag=f'scale-p{args.scale_part}' if plan else 'pilot'
        job=f'{prefix}-score-{phase_tag}-p{part:02d}-r1';ref=owner+'/sc203-'+job
        spec=dict(old['spec'],job=job,account=owner,kernel_ref=ref,code_commit=commit,item='k7',phase='scale' if plan else 'pilot',
            part=part,entries=[entry],source_ids=[sid],cohort_sha256=sha(cp),arms=arms,scoring_profile='decision',
            source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()})
        spec['offline_bootstrap']=dict(spec['offline_bootstrap'],account=owner)
        blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
        code=('import base64,json,sys,zlib\nfrom pathlib import Path\nBLOB="'+blob+'"\n'
            'if __name__=="__main__":\n'
            '    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n'
            '    for n,s in b["files"].items():\n'
            '        p=Path(n);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)\n'
            '    sys.path.insert(0,str(Path.cwd()))\n'
            '    from offline_bootstrap_worker import main as bootstrap\n    bootstrap(b["spec"]["offline_bootstrap"])\n'
            '    from stage_metric_cache import main as stage\n    stage(b["spec"])\n'
            '    from stitch_score_worker import main\n    main(b["spec"])\n')
        ast.parse(code);assert len(code.encode())<1_000_000
        meta=dict(id=ref,title='SC203 '+job,code_file='run.py',language='python',kernel_type='script',is_private=True,
            enable_gpu=False,enable_internet=False,dataset_sources=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'],
            kernel_sources=[im['kernel_ref'],'lquangnhtt/sc203-v20-visqol-setup-2-localefix-20261110'])
        m=dict(account=owner,kernel_ref=ref,code_commit=commit,inputs=[dict(ref=str(p),sha256=sha(p)) for p in inputs],
            source_hashes=spec['source_hashes'],script_sha256=hashlib.sha256(code.encode()).hexdigest(),outputs=[],
            start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=43200,
            attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),result_path='stitch-score/result.json',
            collect_roots=['stitch-score','runtime-lock.json'],source_ids=[sid],phase='scale' if plan else 'pilot',scoring_profile='decision')
        packages.append((job,code,meta,m))
    assert all(not (Path('outputs/v25/jobs')/p[0]).exists() for p in packages)
    for job,code,meta,m in packages:
        folder=Path('outputs/v25/jobs')/job;folder.mkdir();(folder/'run.py').write_text(code)
        for name,obj in [('manifest.json',m),('kernel-metadata.json',meta)]:(folder/name).write_text(json.dumps(obj,indent=2)+'\n')
    print(json.dumps(dict(item='k7b' if args.latent else 'k7',parts=16,sources=16,submitted=False)))


if __name__=='__main__':main()
