"""Package full-cohort K7 aggregation on the pilot owner, without transport."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.path[:0] = ['scripts/v25', 'scripts/v26', 'scripts/v28']
from prepare_scale_analysis import package, unpack, verified
from k7_scale_plan import scale_plan


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def checked_sources():
    fixture, fm, result = verified('v26-k7-scale-stat-tests-r1', 'k7-scale-tests/result.json')
    assert result['status'] == 'COMPLETE_K7_SCALE_STAT_FIXTURES' and result['all_pass'] and result['tests'] == 13
    assert not result['project_audio_accessed'] and not result['model_weights_loaded']
    old = unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'))
    files = {n: old['files'][n] for n in ['offline_bootstrap_worker.py', 'kaggle_runtime.py', 'wheels-expected.json']}
    files['pinned_fad.py'] = unpack(Path('outputs/v25/jobs/a-analysis-joint-reference16-r1/run.py'))['files']['pinned_fad.py']
    paths = {n: Path('scripts/v26') / n for n in ['stitch_aggregate.py', 'stitch_contract.py',
        'pilot_contract.py', 'k4_contract.py', 'heldout_scale_contract.py', 'heldout_plan.py']}
    paths.update({n: Path('scripts/v28') / n for n in ['k7_scale_contract.py', 'k7_scale_plan.py',
        'k7_scale_scalar_worker.py', 'k7_scale_finish_worker.py']})
    files.update({n: p.read_text() for n, p in paths.items()})
    authority_path = Path('outputs/v29/provenance/k7_decision_source_bindings.json')
    authority = read(authority_path)
    assert authority['scientific_contracts_unchanged'] and not authority['new_fixture']
    assert sha(authority['authority']) == authority['authority_sha256']
    checked = unpack(Path('outputs/v25/jobs/v26-k7-scale-stat-tests-r1/run.py'))
    for name, source in files.items():
        digest = hashlib.sha256(source.encode()).hexdigest()
        if name != 'stitch_aggregate.py':
            assert digest == fm['source_hashes'][name], name
            continue
        assert digest == authority['current'][name]
        assert fm['source_hashes'][name] == authority['legacy'][name]
        previous = checked['files'][name]
        assert hashlib.sha256(previous.encode()).hexdigest() == fm['source_hashes'][name]
        # Source-only audit of the entry points used by the immutable scalar worker.
        for symbol in ['sha', 'dump', 'index_rows', 'delta_summary', 'METRICS']:
            parts = []
            for text in [previous, source]:
                nodes = [n for n in ast.parse(text).body if getattr(n, 'name', None) == symbol
                    or isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == symbol for t in n.targets)]
                assert len(nodes) == 1
                parts.append(ast.get_source_segment(text, nodes[0]))
            assert parts[0] == parts[1], symbol
    hashes = {n: hashlib.sha256(s.encode()).hexdigest() for n, s in files.items()}
    inputs = [fixture, authority_path, Path(authority['authority']), *paths.values()]
    return files, inputs, dict(fixture_sha256=sha(fixture), fixture_ref=fm['kernel_ref'],
        source_hashes=hashes, decision_profile_binding_sha256=sha(authority_path),
        statistical_sources_unchanged=True, metrics_recomputed_locally=False)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--latent', action='store_true')
    parser.add_argument('--check-sources', action='store_true')
    args = parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    files, inputs, acceptance = checked_sources()
    if args.check_sources:
        print(json.dumps(acceptance)); return
    prefix = 'v26-k7-latent' if args.latent else 'v26-k7'
    cp = Path('outputs/v26/cohorts/k7_train64.json'); cohort = read(cp); ids = cohort['source_ids']
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(cp)]) == cp.read_bytes()
    gp, gm, gr = verified(prefix + '-aggregate-pilot-r1',
        ('latent-aggregate' if args.latent else 'stitch-aggregate') + '/result.json')
    proof_path = Path('outputs/v29/provenance') / ('k7b_pilot_aggregate_verified.json' if args.latent else 'k7_pilot_aggregate_verified.json')
    proof = read(proof_path)
    assert proof['result_sha256'] == sha(gp) and proof['decision'] == gr['decision']
    assert proof['status'] == 'VERIFIED_FULL_PILOT_AGGREGATE'
    assert gr['cohort_sha256'] == sha(cp)
    plan = scale_plan(cohort, gr, 0); owner = gm['account']
    assert owner in ['lquangnhtt', 'aajayagh', 'tietietie']
    inputs += [cp, gp, proof_path, Path('docs/v26/prereg/K7.md'),
        Path('docs/v26/prereg/K7_SCALE_ANALYSIS.md'), Path('docs/v26/prereg/K7_SCALE_IMPLEMENTATION.md'),
        Path('docs/v26/prereg/K7_LATENT_IMPLEMENTATION.md' if args.latent else 'docs/v26/prereg/K7_WAVEFORM_IMPLEMENTATION.md'),
        Path('docs/v29/K7_SCALE_OWNER_ROUTING.md'), Path('docs/v29/K7_OWNER_SCALE_AGGREGATE.md')]
    selected, baseline = plan['chosen'], plan['baseline']
    parts, runtime, loads, walls = [], [], [], []
    seen, bindings, score_binding, inference_binding = set(), set(), None, None
    root = 'latent-inference' if args.latent else 'stitch-inference'
    for phase in ['pilot', 'scale-p0', 'scale-p1', 'scale-p2']:
        pilot = phase == 'pilot'
        expected_ids = ids[:16] if pilot else ids[16 + 16 * int(phase[-1]):32 + 16 * int(phase[-1])]
        ip, im, ir = verified(prefix + '-inference-' + phase + '-r1', root + '/result.json')
        status = 'COMPLETE_K7_' + ('LATENT' if args.latent else 'WAVEFORM') + ('_PILOT_INFERENCE' if pilot else '_SCALE_PART_INFERENCE')
        assert ir['status'] == status and ir['cohort_sha256'] == sha(cp)
        assert ir['source_ids'] == expected_ids and ir['n_sources'] == 16 and im['account'] == owner
        assert im['end_utc'] and im['private_verified']
        for pin in im['outputs']: assert sha(pin['path']) == pin['sha256']
        assert len(ir['identity_checks']) == 2 and all(x['all_pass'] for x in ir['identity_checks'])
        if not pilot:
            assert ir['plan'] == scale_plan(cohort, gr, int(phase[-1])) and ir['pilot_gate_sha256'] == sha(gp)
        bound = {k: v for k, v in im['source_hashes'].items() if k != 'k7_scale_plan.py'}
        if inference_binding is None: inference_binding = bound
        assert inference_binding == bound, 'Model/adapter/worker bytes must match pilot'
        inputs.append(ip); loads.extend(ir['model_load_s_by_worker']); walls.append(ir['wall_s'])
        for row in ir['rows']:
            runtime.append(dict(source_id=row['source_id'], input_assembly_s=row['input_assembly_s'],
                arms={a: row['arms'][a]['record']['pipeline_s_including_export'] for a in [selected, baseline]}))
        for part, sid in enumerate(expected_ids):
            job = f'{prefix}-score-{phase}-p{part:02d}-r1'
            p, m, r = verified(job, 'stitch-score/result.json')
            assert r['status'] == 'COMPLETE_K7_PAIRED_SCORE_PART' and r['source_ids'] == [sid]
            assert r['n_sources'] == 1 and r['support_frames'] == 3966960
            assert m['end_utc'] and m['private_verified']
            assert r['cohort_sha256'] == sha(cp) and m['account'] == owner and r['scoring_profile'] == 'decision'
            arms = ['C', 'W_grid', 'L_grid'] if args.latent else (['C', 'X', 'O', 'L10', 'E10', 'L5', 'L15', 'N10'] if pilot else ['C', baseline, selected])
            assert r['arms'] == arms and sid not in seen; seen.add(sid)
            if score_binding is None: score_binding = m['source_hashes']
            assert m['source_hashes'] == score_binding
            bindings.add(r['evaluator_binding'])
            for pin in m['outputs']: assert sha(pin['path']) == pin['sha256']
            rp = Path('outputs/v29/provenance/k7_collections') / (job + '.json'); audit = read(rp)
            assert audit['source_ids'] == [sid] and audit['result_sha256'] == sha(p)
            rt = p.parent / 'runtime.json'
            assert read(rt)['source_hashes'] == m['source_hashes']
            inputs.extend([p, rt, rp])
            parts.append(dict(ref=m['kernel_ref'], sha256=sha(p), source_id=sid, arms=arms,
                runtime_sha256=sha(rt)))
    assert seen == set(ids) and len(parts) == 64 and len(bindings) == 1
    assert len(runtime) == 64 and {r['source_id'] for r in runtime} == set(ids)
    worker = Path('scripts/v29/k7_owner_aggregate.py')
    contract_hashes = {n: hashlib.sha256(s.encode()).hexdigest() for n, s in files.items()}
    files[worker.name] = worker.read_text(); inputs.append(worker)
    spec = dict(item=plan['item'], cohort=cohort, cohort_sha256=sha(cp), pilot_gate=gr,
        pilot_gate_sha256=sha(gp), source_ids=plan['confirmation_source_ids'], pilot_owner=owner,
        scoring_profile='decision', evaluator_binding=next(iter(bindings)), parts=parts,
        score_source_hashes=score_binding, inference_source_hashes=inference_binding,
        source_acceptance=acceptance, contract_source_hashes=contract_hashes,
        inference_runtime=dict(rows=runtime, model_load_s_by_worker=loads, worker_wall_s_by_job=walls,
            scope='Full pipeline including export; E10 includes L10 plus restitch; latent shared initialization charged once per arm; setup separate'))
    # The direct64 latent package is immutable after its HTTP400. New waveform
    # aggregation requires the same-owner byte bundles, never another64 save.
    assert not args.latent, 'Use prepare_k7_owner_aggregate_remedy.py for rejected latent r1'
    from prepare_k7_score_bundles import routed_aggregate
    prepared = routed_aggregate(prefix + '-owner-aggregate-r1', owner, files, spec, inputs, False)
    prepared['manifest']['collect_roots'] += ['k7-scale-scalars', 'k7-scale-finish']
    folder = Path('outputs/v25/jobs') / prepared['job']; folder.mkdir(exist_ok=False)
    (folder / 'run.py').write_text(prepared['code'])
    for name, key in [('manifest.json', 'manifest'), ('kernel-metadata.json', 'metadata')]:
        (folder / name).write_text(json.dumps(prepared[key], indent=2) + '\n')
    print(json.dumps(dict(job=prepared['job'], owner=owner, confirmation_sources=56,
        score_mounts=4, original_scores=64, embedding_transport=False, submitted=False)))


if __name__ == '__main__':
    main()
