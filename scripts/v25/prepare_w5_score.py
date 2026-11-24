"""Prepare owner-local W5 mixture jobs only after immutable full TRAIN gates."""
import argparse,ast,base64,hashlib,json,shutil,subprocess,zlib
from pathlib import Path
from datetime import datetime,timezone
from prepare_t0 import unpack
from prepare_ear_pair import verified,sha
from w5_score_inputs import CODES,HELPERS,validate_entries


def main():
    parser=argparse.ArgumentParser();parser.add_argument('code',choices=CODES)
    parser.add_argument('--account',required=True,choices=['aajayagh','lquangnhtt','mnhcutephoomaique','tietietie','vientaifjs'])
    parser.add_argument('--domain',required=True,choices=['vocal','no_vocal'])
    parser.add_argument('--part',type=int,required=True);args=parser.parse_args()
    assert args.part>=0 and not Path('STOP').exists() and not Path('../../STOP').exists()
    assert shutil.disk_usage('.').free>=50_000_000_000
    proof,tm,tr=verified('w5-score-tests-r1','w5-score-tests/result.json')
    assert tr['all_pass'] and tr['tests']==13
    for name in ['w5_score_inputs.py','w5_score_worker.py','w2_w4_stats.py']:
        assert tm['source_hashes'][name]==sha(Path('scripts/v25')/name)
    gate,gm,gr=verified('w2-w4-tests-r1','w2-w4-tests/result.json')
    assert gr['all_pass'] and gr['tests']==10
    assert gm['source_hashes']['w2_w4_stats.py']==sha('scripts/v25/w2_w4_stats.py')
    owner=args.account;code=args.code;inputs=[proof,gate,Path('docs/v25/learn/W5_SCORING.md')]
    domains={};frozen=None
    for domain,suffix in [('vocal',''),('no_vocal','-novocal')]:
        if domain!=args.domain:continue
        name='ear-pair-'+code.lower()+suffix+'-v2-r1'
        from prepare_ear_pair import resolve_job
        folder=Path('outputs/v25/jobs')/resolve_job(name)
        if not (folder/'manifest.json').exists():continue
        manifest=json.loads((folder/'manifest.json').read_text())
        if manifest['status']!='COMPLETE' or not manifest.get('end_utc'):continue
        rp,vm,vr=verified(name,'ear-pair/result.json')
        if not vr['pair_eligible']:continue
        vp,_,ears=verified(name,'ear-pair/validation.json')
        assert vr['n_sources']==40 and vr['code']==code and vr['cohort_kind']==domain
        assert vr['official_split']=='train' and not vr['fresh_test_accessed']
        assert vr['status']=='COMPLETE_EAR_PAIR_VALIDATION' and vr['validation_sha256']==sha(vp)
        assert all(code in v['accepted_codes'] and v['phase']=='validation' for v in ears.values())
        bundle=unpack(folder/'run.py')
        for n in HELPERS:assert hashlib.sha256(bundle['files'][n].encode()).hexdigest()==vm['source_hashes'][n]
        if frozen is None:frozen=bundle
        else:
            assert all(frozen['files'][n]==bundle['files'][n] for n in HELPERS)
            assert frozen['spec']['visqol']==bundle['spec']['visqol']
        domains[domain]=dict(result=vr,ears=ears,source_hashes=vm['source_hashes'],validation_sha256=sha(vp))
        inputs.extend([rp,vp,folder/'run.py'])
    assert domains and frozen,'No adopted independent TRAIN pair: retain W5 as pending'
    paths={k:Path(v) for k,v in dict(routing='outputs/v25/provenance/w5_routing.json',
        bindings='outputs/v25/provenance/w5_asset_bindings_v2.json',
        domains='outputs/v25/provenance/w5_domains.json',inventory='outputs/v25/cohorts/w5_inventory.json').items()}
    data={k:json.loads(p.read_text()) for k,p in paths.items()};inputs.extend(paths.values())
    routes=data['routing'];route=routes['owners'][owner]
    assert not routes['reserve_accessed'] and not routes['sharing_changes']
    for p in routes['inputs']:assert sha(p['ref'])==p['sha256']
    eligible_ids=[sid for sid in route['sources'] if data['domains']['cohorts'][routes['source_owner'][sid]['cohort']]['sources'][sid]['domain']==args.domain]
    ids=sorted(eligible_ids,key=lambda s:hashlib.sha256(('W5-20261116:'+s).encode()).hexdigest())
    ids=ids[args.part*6:(args.part+1)*6];assert ids,'No source block at this part'
    forbidden=data['inventory']['protected_reserve_sources']+data['inventory']['calibration_sources']
    entries=[];refs=set();datasets=set();transfer_pins={}
    selected=[r for r in route['items'] if r['source_id'] in ids]
    needs_transfer=any(p['access']=='private_transfer_required' for r in selected for p in r['arms'].values())
    if needs_transfer:
        path=Path('outputs/v25/provenance')/('w5-assets-'+owner+'-r1.json')
        transfer=json.loads(path.read_text());inputs.append(path)
        assert transfer['owner']==owner and transfer['state']=='PRIVATE_VERIFIED' and transfer['private_verified']
        assert transfer['routing_sha256']==sha(paths['routing']) and not transfer['sharing_changes']
        assert transfer['mac_audio_bytes']==transfer['mac_model_bytes']==0
        rp,_,rr=verified(transfer['transport_job'],'mentor-transport/result.json')
        assert sha(rp)==transfer['transport_result_sha256'] and rr['status']=='COMPLETE_MENTOR_TRANSPORT'
        assert rr['files']==[dict(**p,uploaded=True) for p in transfer['pins']]
        transfer_pins={p['path']:p for p in transfer['pins']};datasets.add(transfer['ref']);inputs.append(rp)
    for row in selected:
        sid=row['source_id'];cohort=row['cohort']
        assert sid in data['inventory']['cohorts'][cohort]['eligible_sources']
        original=data['bindings']['cohorts'][cohort][row['item_id']]
        domain=data['domains']['cohorts'][cohort]['sources'][sid]
        entry=dict(cohort=cohort,item_id=row['item_id'],source_id=sid,official_split='train',
            input_group=original['input_group'],specifics=original['specifics'],domain=domain['domain'],
            clean_sha256=domain['clean_sha256'],arms={})
        assert original['source_id']==sid and original['official_split']=='train'
        for arm,pin in row['arms'].items():
            assert pin['sha256']==original['arms'][arm]['sha256']
            remote=pin['access']=='private_transfer_required'
            chosen=route['transfer_pins' if remote else 'native_pins'][pin['pin_id']]
            assert chosen['source_id']==sid and chosen['sha256']==pin['sha256']
            assert chosen['frames']==original['arms'][arm]['frames']
            if remote:
                received=transfer_pins[chosen['path']]
                assert all(received[k]==v for k,v in chosen.items())
            else:
                assert chosen['source_ref'].startswith(owner+'/sc203-')
                refs.add(chosen['source_ref'])
            entry['arms'][arm]=dict(chosen)
        entries.append(entry)
    validate_entries(entries,ids,forbidden)
    assert any(r['domain'] in domains for r in entries),'Block has no eligible domain; report NA in aggregate'
    if owner=='lquangnhtt':
        datasets.add('lquangnhtt/sc203-v21-pinned-metric-wheels-20261110')
        refs.add('lquangnhtt/sc203-v20-visqol-setup-2-localefix-20261110')
    else:
        path=Path('outputs/v25/provenance')/('wheels_'+owner+'.json')
        wheel=json.loads(path.read_text());inputs.append(path)
        assert wheel['owner']==owner and wheel['private_verified'] and not wheel['sharing_changes']
        assert wheel['archive_sha256']==frozen['spec']['bootstrap']['archive_sha256']
        datasets.add(wheel['ref'])
        if owner=='aajayagh':
            path=Path('outputs/v25/provenance/w3_metric_inputs_aajayagh.json');receipt=json.loads(path.read_text())
            ref='lquangnhtt/sc203-v20-visqol-setup-2-localefix-20261110'
            assert not receipt['sharing_changes']
            assert any(r['ref']==ref and r['private_verified'] and r['metadata_read'] for r in receipt['rows'])
            refs.add(ref);inputs.append(path)
        else:
            path=Path('outputs/v25/provenance')/('mentor-muted-'+owner+'-r1.json')
            receipt=json.loads(path.read_text());inputs.append(path)
            assert receipt['owner']==owner and receipt['private_verified'] and receipt['state']=='PRIVATE_VERIFIED'
            assert not receipt['sharing_changes'];datasets.add(receipt['ref'])
    files={n:frozen['files'][n] for n in [*HELPERS,'offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json','runlog.py']}
    for n in ['w5_score_inputs.py','w5_score_worker.py','w2_w4_stats.py']:files[n]=Path('scripts/v25',n).read_text()
    for n,s in files.items():
        if n.endswith('.py'):ast.parse(s,filename=n)
    job=f'w5-score-{code.lower()}-{args.domain.replace("_","")}-{owner}-p{args.part}-r1'
    ref=owner+'/sc203-'+job;folder=Path('outputs/v25/jobs')/job
    spec=dict(job=job,account=owner,kernel_ref=ref,code=code,
        code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        source_ids=ids,entries=entries,forbidden_sources=forbidden,validation_domains=domains,
        visqol=frozen['spec']['visqol'],bootstrap=dict(frozen['spec']['bootstrap'],account=owner),
        routing_sha256=sha(paths['routing']),bindings_sha256=sha(paths['bindings']),
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()})
    blob=base64.b64encode(zlib.compress(json.dumps(dict(spec=spec,files=files)).encode(),9)).decode()
    source='import base64,json,sys,zlib\nfrom pathlib import Path\nBLOB="'+blob+'"\n'
    source+="if __name__=='__main__':\n    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n"
    source+="    for n,s in b['files'].items():Path(n).write_text(s)\n    sys.path.insert(0,str(Path.cwd()))\n"
    source+="    from offline_bootstrap_worker import main as bootstrap\n    bootstrap(b['spec']['bootstrap'])\n"
    source+="    from w5_score_worker import main\n    main(b['spec'])\n"
    ast.parse(source);assert len(source.encode())<1_000_000
    folder.mkdir(exist_ok=False);(folder/'run.py').write_text(source)
    meta=dict(id=ref,title='SC203 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=sorted(datasets),kernel_sources=sorted(refs))
    manifest=dict(account=owner,kernel_ref=ref,code_commit=spec['code_commit'],
        inputs=[dict(ref=str(p),sha256=sha(p)) for p in inputs],source_hashes=spec['source_hashes'],
        script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,
        status='PREPARED',failure_cause=None,timeout_s=43200,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='w5-score/result.json',collect_roots=['w5-score','runtime-lock.json'],
        code=code,domain=args.domain,source_ids=ids,n_items=len(entries),reserve_accessed=False,threshold_fitting=False,method_selection=False)
    for n,v in [('manifest.json',manifest),('kernel-metadata.json',meta)]:(folder/n).write_text(json.dumps(v,indent=2)+'\n')
    print(job,'PREPARED',len(ids),'sources',len(entries),'variants')


if __name__=='__main__':main()
