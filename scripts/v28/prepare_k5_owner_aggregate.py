"""Package K2/K5 beside complete scores with an accepted parity authority."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
sys.path[:0] = ['scripts/v25', 'scripts/v26']
from prepare_scale_analysis import package, unpack, verified
from heldout_plan import scale_plan
from decision_parity_acceptance import accepted_parity, proof_arguments


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def prepare(parity_job=None, ruling_path=None, item='k5'):
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    assert item in ['k2', 'k5']
    boundary = item == 'k2'
    owner = 'aajayagh' if boundary else 'lquangnhtt'
    cp = Path(f'outputs/v26/cohorts/{item}_train64.json')
    cohort = json.loads(cp.read_text())
    ids = cohort['source_ids']
    gp, _, gr = verified(f'v26-{item}-aggregate-pilot-r1',
                        ('boundary-aggregate' if boundary else 'pilot-aggregate')+'/result.json')
    assert gr['cohort_sha256'] == sha(cp)
    plan = scale_plan(cohort, gr, 0)
    fp, fm, fr = verified('v26-heldout-stat-tests-r1', 'heldout-stat-tests/result.json')
    assert fr['all_pass'] and fr['tests'] == 20
    for name, path in [('heldout_scale_contract.py', 'scripts/v26/heldout_scale_contract.py'),
                       ('heldout_plan.py', 'scripts/v26/heldout_plan.py'),
                       ('test_heldout_scale_contract.py', 'tests/v26/test_heldout_scale_contract.py')]:
        assert sha(path) == fm['source_hashes'][name]
    pp, pm, pr = accepted_parity(parity_job, ruling_path)
    for pin in pm['outputs']:
        assert sha(pin['path']) == pin['sha256']
    bp = Path('outputs/v28/provenance/v28a_profile_source_bindings.json')
    binding = json.loads(bp.read_text())
    assert binding['region_body_exact'] and sha(binding['diff_path']) == binding['diff_sha256']
    assert binding['historical_score_source_hashes'] == pr['historical_score_source_hashes']
    assert binding['decision_worker_sha256'] == pr['decision_score_source_hashes']['paired_score_worker.py']
    score_root = 'boundary-score' if boundary else 'paired-score'
    _, pilot_manifest, _ = verified(f'v26-{item}-score-pilot-p0-r1', score_root+'/result.json')
    historical = pilot_manifest['source_hashes']
    common = binding['legacy_support_score_source_hashes']
    assert {name: historical[name] for name in common} == common
    expected_decision = dict(historical, **{'paired_score_worker.py': binding['decision_worker_sha256']})
    assert {name: expected_decision[name] for name in pr['decision_score_source_hashes']} == pr['decision_score_source_hashes']
    inputs = [cp, gp, fp, pp, bp, Path(f'docs/v26/prereg/{item.upper()}.md'),
              Path('docs/v26/prereg/HELDOUT_SCALE_IMPLEMENTATION.md'),
              Path('docs/v28/REQUEST_v28a.md'), Path(f'docs/v28/{item.upper()}_OWNER_AGGREGATE.md')]
    parts, refs, score_bindings, runtime_rows, loads, walls = [], [], [], [], [], []
    seen, evaluators, inference_binding = set(), set(), None
    for phase in ['pilot', 'scale-p0', 'scale-p1', 'scale-p2']:
        pilot = phase == 'pilot'
        root = ('boundary-inference' if boundary else 'schedule-inference') if pilot else 'heldout-inference'
        ip, im, ir = verified(f'v26-{item}-inference-{phase}-r1', root+'/result.json')
        expected_ids = ids[:16] if pilot else ids[16+16*int(phase[-1]):32+16*int(phase[-1])]
        assert im['account'] == owner and ir['cohort_sha256'] == sha(cp)
        assert ir['source_ids'] == expected_ids and ir['n_sources'] == 16
        if not pilot:
            assert ir['pilot_gate_sha256'] == sha(gp)
            assert ir['plan'] == scale_plan(cohort, gr, int(phase[-1]))
        adapter_names = ['boundary_adapters.py'] if boundary else ['schedule_adapter.py', 'scheduled_flow_source.txt']
        current = {name: im['source_hashes'][name] for name in [
            'core.py', 'model.py', 'utils.py', 'configs/tangoflux_config.yaml', *adapter_names]}
        if inference_binding is None:
            inference_binding = current
        assert current == inference_binding
        assert len(ir['identity_checks']) == 2 and all(row['all_pass'] for row in ir['identity_checks'])
        inputs.append(ip)
        loads.extend(ir['model_load_s_by_worker'])
        walls.append(ir['wall_s'])
        runtime_rows.extend(dict(source_id=row['source_id'], arms={
            arm: row['arms'][arm]['record']['pipeline_s_including_export']
            for arm in [plan['chosen'], plan['baseline']]}) for row in ir['rows'])
        for part in range(4):
            p, m, r = verified(f'v26-{item}-score-{phase}-p{part}-r1', score_root+'/result.json')
            if boundary:
                assert r['status'] == 'COMPLETE_BOUNDARY_PILOT_SCORE_PART'
                assert r['item'] == item and r['source_ids'] == expected_ids[part::4]
                assert r['cohort_sha256'] == sha(cp)
                assert len(r['supports']) == 1 and r['supports'][0]['support_id'] == 'common'
                pin = r['supports'][0]
                inputs.append(p)
                p = p.parent / pin['result_path']
                assert sha(p) == pin['sha256']
                assert any(o['path'] == str(p) and o['sha256'] == sha(p) for o in m['outputs'])
                r = json.loads(p.read_text())
            assert m['account'] == owner and r['item'] == item and r['support_id'] == 'common'
            assert r['status'] == 'COMPLETE_FRESH_PAIRED_SCORE_PART' and r['n_sources'] == 4
            assert r['cohort_sha256'] == sha(cp) and r['source_ids'] == expected_ids[part::4]
            profile = m.get('scoring_profile', 'position')
            assert profile in ['position', 'decision']
            if not pilot: assert profile == 'decision'
            assert r.get('scoring_profile', 'position') == profile
            assert m['source_hashes'] == (historical if profile == 'position' else expected_decision)
            for pin in m['outputs']:
                assert sha(pin['path']) == pin['sha256']
            runtime = p.parent/'runtime.json'
            assert any(pin['path'] == str(runtime) and pin['sha256'] == sha(runtime) for pin in m['outputs'])
            assert json.loads(runtime.read_text())['source_hashes'] == m['source_hashes']
            assert not seen.intersection(r['source_ids'])
            seen.update(r['source_ids'])
            evaluators.add(r['evaluator_binding'])
            relative = 'boundary-score/common/result.json' if boundary else 'paired-score/result.json'
            assert p.as_posix().endswith('/collected/'+relative)
            parts.append(dict(ref=m['kernel_ref'], sha256=sha(p), result_path=relative))
            refs.append(m['kernel_ref'])
            inputs.extend([p, runtime])
            score_bindings.append(dict(ref=m['kernel_ref'], profile=profile,
                source_hashes=m['source_hashes'], runtime_sha256=sha(runtime)))
    assert seen == set(ids) and evaluators == {pr['evaluator_binding']}
    assert len(runtime_rows) == 64 and {row['source_id'] for row in runtime_rows} == set(ids)
    old = unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'))
    fad = unpack(Path('outputs/v25/jobs/a-analysis-joint-reference16-r1/run.py'))
    files = {name: old['files'][name] for name in [
        'offline_bootstrap_worker.py', 'kaggle_runtime.py', 'wheels-expected.json']}
    files['pinned_fad.py'] = fad['files']['pinned_fad.py']
    assert hashlib.sha256(files['pinned_fad.py'].encode()).hexdigest() == fm['source_hashes']['pinned_fad.py']
    contracts = ['pilot_aggregate.py', 'pilot_contract.py', 'heldout_plan.py',
                 'heldout_scalar_worker.py', 'heldout_scale_contract.py', 'heldout_finish_worker.py']
    for name in contracts:
        path = Path('scripts/v26')/name
        files[name] = path.read_text()
        inputs.append(path)
    files['test_pilot_decision.py'] = Path('tests/v26/test_pilot_decision.py').read_text()
    files['heldout_owner_aggregate.py'] = Path('scripts/v28/heldout_owner_aggregate.py').read_text()
    spec = dict(item=item, phase='scale', cohort=cohort, cohort_sha256=sha(cp),
        pilot_gate=gr, pilot_gate_sha256=sha(gp), parts_by_support={'common': parts},
        analysis_source_ids=ids, source_ids=plan['confirmation_source_ids'],
        analysis_regions=['head', 'tail', 'whole'], evaluator_binding=pr['evaluator_binding'],
        inference_runtime=dict(arms=[plan['chosen'], plan['baseline']], rows=runtime_rows,
            model_load_s_by_worker=loads, worker_wall_s_by_job=walls, worker_wall_s=sum(walls)),
        parity_proof=dict(path=str(pp), sha256=sha(pp)), score_bindings=score_bindings,
        contract_source_hashes={name: hashlib.sha256(files[name].encode()).hexdigest()
                               for name in [*contracts, 'pinned_fad.py']})
    prepared = package(f'v26-{item}-owner-aggregate-r1', owner, files, spec, inputs,
                       'heldout-owner-aggregate', refs)
    prepared['manifest']['collect_roots'] += ['heldout-scalars', 'heldout-finish']
    folder = Path('outputs/v25/jobs')/prepared['job']
    folder.mkdir(exist_ok=False)
    (folder/'run.py').write_text(prepared['code'])
    for name, key in [('manifest.json', 'manifest'), ('kernel-metadata.json', 'metadata')]:
        (folder/name).write_text(json.dumps(prepared[key], indent=2)+'\n')
    print(json.dumps(dict(job=prepared['job'], owner=owner, confirmation_sources=56,
                         embedding_transport=False, submitted=False)))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--item', choices=['k2', 'k5'], default='k5')
    proof_arguments(parser)
    args = parser.parse_args()
    prepare(args.parity_job, args.ruling, args.item)


if __name__ == '__main__':
    main()
