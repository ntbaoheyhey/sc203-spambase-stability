"""Bind64 scores, reuse pilot, package confirmatory56 scalar/FAD calculations."""
import argparse,base64,hashlib,json,struct,sys,zlib
from pathlib import Path
sys.path[:0]=['scripts/v25','scripts/v26']
from prepare_scale_analysis import package,unpack,verified
from heldout_plan import scale_plan


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def legacy_transport_main():
    parser=argparse.ArgumentParser();parser.add_argument('item',choices=['k2','k3','k5','k6'])
    parser.add_argument('--pilot-score-attempt',type=int,choices=[1,2,3],default=1);args=parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    raise RuntimeError('v28a: automatic embedding transport is disabled. For K5 use '
        'scripts/v28/prepare_k5_owner_aggregate.py --parity-job <verified-PASS-job>. '
        'Other heldout items require a same-owner route before transport can be considered.')
    item=args.item;owner='lquangnhtt' if item=='k5' else 'aajayagh';boundary=item in ['k2','k3']
    cp=Path('outputs/v26/cohorts')/(item+'_train64.json');cohort=json.loads(cp.read_text());ids=cohort['source_ids']
    pilot_phase='deployable-pilot' if item=='k6' else 'pilot'
    gp,gm,gr=verified(f'v26-{item}-aggregate-{pilot_phase}-r1',('boundary-aggregate' if boundary else 'pilot-aggregate')+'/result.json')
    assert gr['cohort_sha256']==sha(cp);plan=scale_plan(cohort,gr,0);confirm=plan['confirmation_source_ids']
    fp,fm,fr=verified('v26-heldout-stat-tests-r1','heldout-stat-tests/result.json');assert fr['all_pass'] and fr['tests']==20
    for n,path in [('heldout_scale_contract.py','scripts/v26/heldout_scale_contract.py'),('heldout_plan.py','scripts/v26/heldout_plan.py'),
        ('test_heldout_scale_contract.py','tests/v26/test_heldout_scale_contract.py')]:assert sha(path)==fm['source_hashes'][n]
    inputs=[cp,gp,fp,Path('docs/v26/prereg')/(item.upper()+'.md'),Path('docs/v26/prereg/HELDOUT_SCALE_IMPLEMENTATION.md')]
    parts={s:[] for s in (['common','full'] if item=='k3' else ['common'])}
    refs=[];seen=set();bindings=set();whole={};runtime_rows=[];loads=[];walls=[];score_binding=None;inference_binding=None
    selected,baseline=plan['chosen'],plan['baseline']
    for phase in [pilot_phase,'scale-p0','scale-p1','scale-p2']:
        pilot=phase==pilot_phase
        root=({'k2':'boundary-inference','k3':'boundary-inference','k5':'schedule-inference','k6':'k6-deployable'}[item] if pilot else 'heldout-inference')
        ip,im,ir=verified(f'v26-{item}-inference-{phase}-r1',root+'/result.json')
        expected_ids=ids[:16] if pilot else ids[16+16*int(phase[-1]):32+16*int(phase[-1])]
        assert ir['cohort_sha256']==sha(cp) and ir['n_sources']==16 and im['account']==owner
        assert ir['source_ids']==expected_ids
        if not pilot:
            assert ir['pilot_gate_sha256']==sha(gp) and ir['plan']==scale_plan(cohort,gr,int(phase[-1]))
        core_binding={k:v for k,v in im['source_hashes'].items() if k in ['core.py','model.py','utils.py','configs/tangoflux_config.yaml',
            'boundary_adapters.py','schedule_adapter.py','scheduled_flow_source.txt','k6_reference.py']}
        if inference_binding is None:inference_binding=core_binding
        assert core_binding==inference_binding,'No model/adapter change across pilot and new48'
        inputs.append(ip);loads.extend(ir['model_load_s_by_worker']);walls.append(ir['wall_s'])
        records={r['source_id']:dict(r['arms']) for r in ir['rows']}
        if pilot and item=='k6':
            op,om,oracle=verified('v26-k6-inference-oracle-pilot-r1','k6-oracle/result.json')
            assert ir['oracle_sha256']==sha(op);inputs.append(op)
            for row in oracle['rows']:records[row['source_id']]['zero_g1']=row['arms']['zero_g1']
        for sid,row in records.items():runtime_rows.append(dict(source_id=sid,arms={a:row[a]['record']['pipeline_s_including_export'] for a in [selected,baseline]}))
        for part in range(4):
            attempt=args.pilot_score_attempt if pilot else 1
            job=f'v26-{item}-score-{phase}-p{part}-r{attempt}'
            p,m,r=verified(job,('boundary-score' if boundary else 'paired-score')+'/result.json')
            assert r['item']==item and r['cohort_sha256']==sha(cp) and r['n_sources']==4 and m['account']==owner
            assert r['source_ids']==expected_ids[part::4]
            assert not seen.intersection(r['source_ids']);seen.update(r['source_ids'])
            if score_binding is None:score_binding=m['source_hashes']
            assert m['source_hashes']==score_binding,'Pinned scorer must stay byte-identical'
            for pin in m['outputs']:assert sha(pin['path'])==pin['sha256']
            inputs.append(p);refs.append(m['kernel_ref'])
            views=({v['support_id']:v for v in r['supports']} if boundary else {'common':dict(result_path='result.json',sha256=sha(p))})
            assert set(views)==set(parts)
            for support,view in views.items():
                vp=p.parent/view['result_path'];vr=json.loads(vp.read_text());assert sha(vp)==view['sha256']
                assert any(o['path']==str(vp) and o['sha256']==sha(vp) for o in m['outputs'])
                assert vr['status']=='COMPLETE_FRESH_PAIRED_SCORE_PART' and vr['source_ids']==r['source_ids']
                bindings.add(vr['evaluator_binding']);inputs.append(vp)
                parts[support].append(dict(ref=m['kernel_ref'],sha256=sha(vp),result_path=('boundary-score/'+view['result_path']) if boundary else 'paired-score/result.json'))
                if support!=plan['decision_support']:continue
                for entry in vr['files']:
                    if not entry['path'].startswith('embeddings/'):continue
                    ep=vp.parent/entry['path']
                    assert any(o['path']==str(ep) and o['sha256']==entry['sha256'] for o in m['outputs']), 'Embeddings must be collected intact'
                    assert sha(ep)==entry['sha256']
                    for line in ep.read_text().splitlines():
                        row=json.loads(line)
                        if row['region']!='whole' or row['source_id'] not in confirm or row['arm'] not in ['C',selected,baseline]:continue
                        key=(row['source_id'],row['arm'],row['aligned']);assert key not in whole;whole[key]=row['embedding']
    assert seen==set(ids) and len(bindings)==1 and len(runtime_rows)==64 and len(whole)==56*3*2
    aliases={'C':'C','candidate':selected,'baseline':baseline}
    embeddings={alignment:{alias:[whole[sid,arm,aligned] for sid in confirm] for alias,arm in aliases.items()} for alignment,aligned in [('raw',False),('aligned',True)]}
    for group in embeddings.values():
        for vectors in group.values():assert len(vectors)==56 and all(len(v)==512 for v in vectors)
    encoded=json.dumps(embeddings,sort_keys=True,separators=(',',':'),allow_nan=False).encode();embedding_sha=hashlib.sha256(encoded).hexdigest()
    old=unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'));fad=unpack(Path('outputs/v25/jobs/a-analysis-joint-reference16-r1/run.py'))
    shared={n:old['files'][n] for n in ['offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json']}
    shared['pinned_fad.py']=fad['files']['pinned_fad.py'];assert hashlib.sha256(shared['pinned_fad.py'].encode()).hexdigest()==fm['source_hashes']['pinned_fad.py']
    from prepare_embedding_transport import ensure_transport, verified_transport_tests
    inputs.append(verified_transport_tests())
    owners=['sirvesta128','mnhcutephoomaique','vientaifjs','tietietie','cementtttt','tnpham1710']
    transport=ensure_transport('v26-'+item,owners,embeddings,['C','candidate','baseline'],56,shared,inputs)
    if transport is None:return
    files=dict(shared,**{n:Path('scripts/v26',n).read_text() for n in ['pilot_aggregate.py','pilot_contract.py','heldout_scalar_worker.py','heldout_plan.py']})
    files['test_pilot_decision.py']=Path('tests/v26/test_pilot_decision.py').read_text()
    spec=dict(item=item,phase='scale',cohort=cohort,cohort_sha256=sha(cp),pilot_gate=gr,pilot_gate_sha256=sha(gp),
        parts_by_support=parts,analysis_source_ids=ids,source_ids=confirm,
        inference_runtime=dict(arms=[selected,baseline],rows=runtime_rows,model_load_s_by_worker=loads,worker_wall_s_by_job=walls,worker_wall_s=sum(walls)))
    extra=['heldout-scalars/'+support+'/all64/'+n+'.png' for support in parts for n in ['native1s','context10s','block2048','phase2048']]
    packages=[package(f'v26-{item}-heldout-scalars-r1',owner,files,spec,inputs,'heldout-scalars',refs,extra)]
    files=dict(shared,**{n:Path('scripts/v26',n).read_text() for n in ['heldout_scale_contract.py','heldout_plan.py','heldout_fad_worker.py','embedding_transport.py']})
    for part in range(10):
        fad_owner=owners[part%len(owners)];bound=transport[fad_owner]
        spec=dict(item=item,part=part,start=1000*part,stop=1000*(part+1),draws=10000,seed=20261117,
            source_ids=confirm,selection_source_ids=plan['selection_source_ids'],chosen=selected,baseline=baseline,pilot_gate_sha256=sha(gp),
            cohort_sha256=sha(cp),evaluator_binding=next(iter(bindings)),embedding_payload=bound['payload'],embeddings_sha256=embedding_sha,
            pinned_fad_sha256=fm['source_hashes']['pinned_fad.py'],contract_sha256=sha('scripts/v26/heldout_scale_contract.py'))
        packages.append(package(f'v26-{item}-heldout-fad-p{part}-r1',fad_owner,files,spec,[*inputs,*bound['receipts']],'heldout-fad',bound['refs']))
    assert all(not (Path('outputs/v25/jobs')/p['job']).exists() for p in packages)
    for p in packages:
        folder=Path('outputs/v25/jobs')/p['job'];folder.mkdir();(folder/'run.py').write_text(p['code'])
        for n,key in [('manifest.json','manifest'),('kernel-metadata.json','metadata')]:(folder/n).write_text(json.dumps(p[key],indent=2)+'\n')
    print(json.dumps(dict(item=item,packages=len(packages),confirmation_sources=56,all_sources=64,submitted=False)))


def main():
    parser=argparse.ArgumentParser(description='v28a: aggregate on the score-owning account')
    parser.add_argument('item',choices=['k2','k3','k5'])
    sys.path.insert(0,'scripts/v28')
    from decision_parity_acceptance import proof_arguments
    proof_arguments(parser)
    args=parser.parse_args()
    from prepare_k5_owner_aggregate import prepare
    prepare(args.parity_job,args.ruling,args.item)


if __name__=='__main__':main()
