"""Verify a full K7 pilot aggregate; never calculate local quality statistics."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.path[:0] = ['scripts/v25', 'scripts/v24']
from prepare_t0 import unpack
from verify_heldout_aggregate import read, sha


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--latent', action='store_true')
    args = parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    prefix = 'v26-k7-latent' if args.latent else 'v26-k7'
    item = 'k7b' if args.latent else 'k7'
    folder = Path('outputs/v25/jobs') / (prefix + '-aggregate-pilot-r1')
    manifest = read(folder / 'manifest.json')
    assert manifest['status'] == 'COMPLETE' and manifest['end_utc'] and manifest['private_verified']
    assert sha(folder / 'run.py') == manifest['script_sha256']
    launch = subprocess.check_output(['git', 'show', manifest['submission_commit'] + ':' + str(folder / 'run.py')])
    assert hashlib.sha256(launch).hexdigest() == manifest['script_sha256']
    bundle = unpack(folder / 'run.py'); spec = bundle['spec']
    assert spec['item'] == item and spec['account'] == manifest['account']
    assert spec['scoring_profile'] == 'decision'
    assert {n: hashlib.sha256(v.encode()).hexdigest() for n, v in bundle['files'].items()} == manifest['source_hashes']
    for pin in manifest['inputs']:
        path = Path(pin['ref'])
        if path.exists() and sha(path) == pin['sha256']:
            continue
        prior = subprocess.check_output(['git', 'show', manifest['submission_commit'] + ':' + str(path)])
        assert hashlib.sha256(prior).hexdigest() == pin['sha256'], str(path)
    for pin in manifest['outputs']:
        assert sha(pin['path']) == pin['sha256'] and Path(pin['path']).stat().st_size == pin['bytes']
    cp = Path('outputs/v26/cohorts/k7_train64.json'); cohort = read(cp); ids = cohort['pilot_source_ids']
    assert len(ids) == len(set(ids)) == 16 and spec['cohort_sha256'] == sha(cp)
    seen = set(); bindings = set()
    for part, sid in enumerate(ids):
        score = Path('outputs/v25/jobs') / f'{prefix}-score-pilot-p{part:02d}-r1'
        sm = read(score / 'manifest.json')
        result_path = score / 'collected' / sm['result_path']
        receipt = read(Path('outputs/v29/provenance/k7_collections') / (score.name + '.json'))
        assert sm['status'] == 'COMPLETE' and sm['end_utc'] and sm['account'] == manifest['account']
        assert receipt['result_sha256'] == sha(result_path) and receipt['source_ids'] == [sid]
        assert spec['parts'][part] == dict(ref=sm['kernel_ref'], sha256=sha(result_path))
        score_result = read(result_path)
        assert score_result['scoring_profile'] == 'decision' and score_result['cohort_sha256'] == sha(cp)
        assert score_result['source_ids'] == [sid] and sid not in seen
        seen.add(sid); bindings.add(score_result['evaluator_binding'])
    assert seen == set(ids) and len(spec['parts']) == 16 and len(bindings) == 1
    result_path = folder / 'collected' / manifest['result_path']; result = read(result_path)
    assert any(p['path'] == str(result_path) for p in manifest['outputs'])
    checked, remote_plots = 0, []
    for pin in result['files']:
        path = result_path.parent / pin['path']
        if not path.exists():
            assert path.suffix == '.png', str(path)
            remote_plots.append(pin)
            continue
        assert sha(path) == pin['sha256'] and path.stat().st_size == pin['bytes']
        checked += 1
    assert result['status'] == ('COMPLETE_K7_LATENT_PILOT_AGGREGATE' if args.latent else 'COMPLETE_K7_PILOT_AGGREGATE')
    assert result['item'] == item and result['cohort_sha256'] == sha(cp)
    assert result['source_ids'] == ids and result['n_sources'] == 16
    assert result['bootstrap_draws'] == 10000 and result['seed'] == 20261117
    assert result['evaluator_binding'] in bindings
    assert result['natural_contiguous_90s'] is False and result['fresh_test_accessed'] is False
    assert result['confirmatory_WIN'] is False and result['verdict'] != 'WIN'
    decision = result['decision']
    assert read(result_path.parent / 'pilot-decision.json') == decision
    assert result['next_action'] == decision['next_action']
    assert decision['next_action'] in ['SCALE_TO_64', 'KILL', 'INCONCLUSIVE_MISSING_PRIMARY']
    assert decision['confirmation_sources'] == ids[8:] and decision['raw']
    assert decision['confirmatory_WIN'] is False and decision['natural_contiguous_90s'] is False
    if args.latent:
        assert decision['first8_sources'] == ids[:8] and decision['variant_selection'] is False
        assert decision['baseline'] == 'W_grid' and decision['primary'] == 'L_grid'
        summaries = read(result_path.parent / 'target-contrasts.json')
        assert len(summaries) == 4
    else:
        assert decision['selection_sources'] == ids[:8] and decision['baseline'] == 'L10'
        assert result['scoring_profile'] == 'decision'
        assert result['exploratory_position_status'] == 'NOT_RUN_DECISION_PROFILE'
        assert read(result_path.parent / 'phase-summary.json') == []
        summaries = [json.loads(line) for line in (result_path.parent / 'mechanism-contrasts.jsonl').read_text().splitlines()]
    for row in summaries:
        assert row['bootstrap_draws'] == 10000 and row['seed'] == 20261117 and row['unit'] == 'source'
        assert 0 <= row['n'] <= 16 and row['n'] + len(row['missing_sources']) == 16
    fad = read(result_path.parent / 'fad-points.json')
    assert all(row['ci95'] is None for row in fad['rows'])
    runtime = read(result_path.parent / 'inference-runtime.json')
    expected_arms = ['W_grid', 'L_grid'] if args.latent else ['O', 'L10', 'E10', 'L5', 'L15', 'N10']
    assert set(runtime['per_arm']) == set(expected_arms)
    assert all(row['n'] == 16 for row in runtime['per_arm'].values())
    receipt = dict(utc=datetime.now(timezone.utc).isoformat(), status='VERIFIED_FULL_PILOT_AGGREGATE',
        job=folder.name, ref=manifest['kernel_ref'], submission_commit=manifest['submission_commit'],
        result_sha256=sha(result_path), output_hashes=len(manifest['outputs']), result_file_hashes=checked,
        uncollected_plot_pins=remote_plots,
        source_ids=ids, cohort_sha256=sha(cp), source_hashes=manifest['source_hashes'], decision=decision,
        verdict=result['verdict'], next_action=result['next_action'], runtime=runtime,
        scientific_compute_local=False, bootstrap_recomputed=False, confirmatory_WIN=False,
        claim_scope='Locked concatenation proxy only; not natural full-song generality')
    path = Path('outputs/v29/provenance') / (item + '_pilot_aggregate_verified.json')
    assert not path.exists(), 'Keep the existing independent receipt'
    path.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(dict(receipt=str(path), next_action=result['next_action'], output_hashes=len(manifest['outputs']))))


if __name__ == '__main__':
    main()
