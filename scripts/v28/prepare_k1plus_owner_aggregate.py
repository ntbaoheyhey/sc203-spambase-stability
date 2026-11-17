"""Bind exact historical/validated decision profiles; all inference statistics stay on Kaggle."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
sys.path[:0] = ['scripts/v25','scripts/v26']
from prepare_scale_analysis import package,unpack,verified


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--parity-job',required=True,help='Explicit hash-verified PASS receipt; no implicit rejected parity attempt');args=parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    cp = Path('outputs/v26/cohorts/k1plus_train64.json'); cohort = json.loads(cp.read_text()); ids = cohort['source_ids']
    assert len(ids) == len(set(ids)) == 64 and ids[:16] == cohort['pilot_source_ids']
    gate,_,gr = verified('v26-k1plus-aggregate-pilot-r1','pilot-aggregate/result.json')
    assert gr['cohort_sha256'] == sha(cp) and gr['next_action'] == 'SCALE_TO_64'
    proof,fm,fr = verified('v26-k1plus-scale-tests-r1','scale-tests/result.json')
    assert fr['all_pass'] and fr['tests'] == 17
    for name,path in [('scale_contract.py','scripts/v26/scale_contract.py'),('test_scale_contract.py','tests/v26/test_scale_contract.py')]:
        assert sha(path) == fm['source_hashes'][name]
    pp,pm,pr = verified(args.parity_job,'decision-parity/result.json')
    assert pr['all_pass'] and pr['tests'] == pr['fixture_sources'] == 1 and pr['tolerance'] == 0
    accepted = {label:pr[key] for label,key in [('position','historical_score_source_hashes'),('decision','decision_score_source_hashes')]}
    assert [k for k in accepted['position'] if accepted['position'][k] != accepted['decision'][k]] == ['paired_score_worker.py']
    bp=Path('outputs/v28/provenance/v28a_profile_source_bindings.json');bound=json.loads(bp.read_text())
    assert bound['region_body_exact'] and bound['historical_score_source_hashes']==accepted['position']
    assert bound['decision_worker_sha256']==accepted['decision']['paired_score_worker.py']
    assert sha(bound['diff_path'])==bound['diff_sha256']
    legacy_support=bound['legacy_support_score_source_hashes']
    inputs = [cp,gate,proof,pp,bp,Path('docs/v26/prereg/K1plus.md'),Path('docs/v26/prereg/K1PLUS_SCALE_IMPLEMENTATION.md'),Path('docs/v28/REQUEST_v28a.md')]
    parts=[];refs=[];seen=set();bindings=set();runtimes=[];loads=[];walls=[];score_bindings=[];inference_binding=None
    for phase in ['pilot','scale-p0','scale-p1','scale-p2']:
        ip,im,ir = verified(f'v26-k1plus-inference-{phase}-r1','k1plus-inference/result.json')
        expected_ids=ids[:16] if phase=='pilot' else ids[16+16*int(phase[-1]):32+16*int(phase[-1])]
        assert ir['cohort_sha256']==sha(cp) and set(ir['source_ids'])==set(expected_ids) and im['account']=='aajayagh'
        bound={k:v for k,v in im['source_hashes'].items() if k!='k1plus_inference_worker.py'}
        if inference_binding is None:inference_binding=bound
        assert bound==inference_binding
        inputs.append(ip);loads.extend(ir['model_load_s_by_worker']);walls.append(ir['wall_s'])
        for row in ir['rows']:
            runtimes.append(dict(source_id=row['source_id'],arms={a:row['arms'][a]['record']['pipeline_s_including_export'] for a in ['S_on','S_off','S_fix']}))
        for part in range(4):
            p,m,r=verified(f'v26-k1plus-score-{phase}-p{part}-r1','paired-score/result.json')
            assert r['status']=='COMPLETE_FRESH_PAIRED_SCORE_PART' and r['n_sources']==4 and r['item']=='k1plus'
            assert m['account']=='aajayagh' and r['cohort_sha256']==sha(cp) and set(r['source_ids'])==set(expected_ids[part::4])
            profile=r.get('scoring_profile','position');assert profile in accepted
            expected_hashes=legacy_support if profile=='position' and phase!='pilot' else accepted[profile]
            assert m['source_hashes']==expected_hashes, 'Only exact source maps bound by parity and retained-kernel audit may mix'
            for pin in m['outputs']:assert sha(pin['path'])==pin['sha256']
            runtime=p.parent/'runtime.json'
            assert any(x['path']==str(runtime) and x['sha256']==sha(runtime) for x in m['outputs'])
            assert json.loads(runtime.read_text())['source_hashes']==m['source_hashes']
            assert not seen.intersection(r['source_ids']);seen.update(r['source_ids']);bindings.add(r['evaluator_binding'])
            parts.append(dict(ref=m['kernel_ref'],sha256=sha(p)));refs.append(m['kernel_ref']);inputs.append(p)
            score_bindings.append(dict(ref=m['kernel_ref'],profile=profile,source_hashes=m['source_hashes']))
    assert seen==set(ids) and bindings=={pr['evaluator_binding']} and len(runtimes)==64
    old=unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'))
    fad=unpack(Path('outputs/v25/jobs/a-analysis-joint-reference16-r1/run.py'))
    files={n:old['files'][n] for n in ['offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json']}
    files['pinned_fad.py']=fad['files']['pinned_fad.py']
    assert hashlib.sha256(files['pinned_fad.py'].encode()).hexdigest()==fm['source_hashes']['pinned_fad.py']
    for n in ['pilot_aggregate.py','pilot_contract.py','scale_contract.py','scale_finish_worker.py']:
        files[n]=Path('scripts/v26',n).read_text()
    files['test_pilot_decision.py']=Path('tests/v26/test_pilot_decision.py').read_text()
    files['k1plus_owner_aggregate.py']=Path('scripts/v28/k1plus_owner_aggregate.py').read_text()
    spec=dict(item='k1plus',phase='scale',cohort=cohort,cohort_sha256=sha(cp),parts=parts,
              arms=['C','X','S_on','S_off','S_fix'],contrasts=[['S_on','S_off'],['S_fix','S_off']],
              primary_arm='S_on',baseline_arm='S_off',analysis_source_ids=ids,source_ids=ids,
              analysis_regions=['head','tail','whole'],output_root='scale-descriptive',
              decision_override=dict(next_action='AWAIT_PINNED_FAD_CI',confirmatory_WIN=False),
              inference_runtime=dict(arms=['S_on','S_off','S_fix'],rows=runtimes,model_load_s_by_worker=loads,worker_wall_s=sum(walls)),
              contract_sha256=sha('scripts/v26/scale_contract.py'),pinned_fad_sha256=fm['source_hashes']['pinned_fad.py'],
              parity_proof=dict(path=str(pp),sha256=sha(pp)),score_bindings=score_bindings)
    p=package('v26-k1plus-owner-aggregate-r1','aajayagh',files,spec,inputs,'owner-aggregate',refs)
    p['manifest']['collect_roots'] += ['scale-descriptive','scale-finish']
    folder=Path('outputs/v25/jobs')/p['job'];folder.mkdir(exist_ok=False)
    (folder/'run.py').write_text(p['code'])
    for name,key in [('manifest.json','manifest'),('kernel-metadata.json','metadata')]:
        (folder/name).write_text(json.dumps(p[key],indent=2)+'\n')
    print(json.dumps(dict(job=p['job'],sources=64,owner='aajayagh',embedding_transport=False,submitted=False)))


if __name__=='__main__':main()
