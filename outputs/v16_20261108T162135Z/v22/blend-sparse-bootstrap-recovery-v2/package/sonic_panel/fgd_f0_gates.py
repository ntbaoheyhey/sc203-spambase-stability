"""Prospective F0 decision from complete, audited stored train-dev scores only."""
from collections import Counter, defaultdict
import math
import numpy as np


ARMS = ('oracle', 'clean_condition', 'noise_condition')
SEED = 20261111
RESAMPLES = 10000
CONTRACT = {
    'primary_delta_min': 0.05,
    'primary_ci_low_strictly_greater_than': 0.0,
    'visqol_delta_min': 0.0,
    'clean_condition_ssim_min': 0.90,
    'noise_minus_cv_ssim_min': -0.01,
    'w0_bit_exact_required': True,
    'source_count': 64,
    'variants_per_source': 7,
    'bootstrap_seed': SEED,
    'bootstrap_resamples': RESAMPLES,
    'bootstrap_unit': 'source',
    'bootstrap_interval': 'two-sided percentile 95%',
    'aggregation': 'equal seven-variant means within each source, then equal sources',
    'multiplicity': 'conjunctive F0 feasibility and sanity gates; no selection or p-value search',
    'evaluation_latent': 'one fixed independent Gaussian perturbation of EC per sample, shared across all three arms',
    'noise_condition': 'independent stereo white noise matched to X RMS per sample; unchanged prompt',
    'cv_reference': 'D(EC), one immutable clean-codec score per source in the same metric runtime',
    'w0_reference': 'D(z) for the identical perturbed z; bitwise equality checked without another metric request',
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def finite(value):
    require(isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(value), 'Finite numeric score required')
    return float(value)


def validate_support(manifest, results, manifest_sha256):
    """All ownership and arm checks precede any aggregation or gate decision."""
    require(manifest['role'] == 'fgd-dev', 'F0 evaluation uses fgd-dev only')
    expected = {row['id']: row for row in manifest['rows']}
    require(len(expected) == len(manifest['rows']), 'Duplicate manifest sample')
    require(all(row['role'] == 'fgd-dev' and row['official_split'] == 'train'
                for row in expected.values()), 'Official train-only support required')
    counts = Counter(row['source_id'] for row in expected.values())
    require(len(counts) == manifest['sources'] and set(counts.values()) == {7},
            'All seven variants of every source are required')
    rows, clean_rows, seen_sources, bindings = {}, {}, set(), set()
    for result in results:
        require(result['status'] == 'COMPLETE_F0_ORACLE_DEV', 'Incomplete F0 score owner')
        require(result['official_split'] == 'train' and result['role'] == 'fgd-dev'
                and result['selection'] is False and result['fresh_test_accessed'] is False,
                'Invalid F0 split or selection use')
        require(result['manifest_sha256'] == manifest_sha256, 'Manifest binding mismatch')
        require(result['contract'] == CONTRACT, 'F0 evaluation contract changed')
        binding = tuple(result[key] for key in ('metric_binding', 'checkpoint_sha256',
                        'sigma_receipt_sha256', 'phase_r_analysis_sha256', 'evaluation_spec_sha256'))
        require(all(isinstance(value, str) and len(value) == 64
                    and set(value) <= set('0123456789abcdef') for value in binding),
                'Missing hash binding for frozen model/runtime/evaluation prerequisites')
        bindings.add(binding)
        owned = {row['source_id'] for row in result['rows']}
        require(len(owned) == result['sources'] and not owned & seen_sources,
                'Overlapping or inconsistent source owners')
        seen_sources |= owned
        require(result['samples'] == len(result['rows']), 'Sample count mismatch')
        clean = {row['source_id']: row for row in result['clean_rows']}
        require(len(clean) == len(result['clean_rows']) and set(clean) == owned,
                'One clean-codec reference per owned source required')
        for source, record in clean.items():
            require(record['official_split'] == 'train' and set(record['scores']) == {'Cv'},
                    'Invalid clean-codec reference')
            for metric in ('ssim', 'visqol'):
                finite(record['scores']['Cv'][metric])
            clean_rows[source] = record
        for row in result['rows']:
            sample = row['sample_id']
            require(sample in expected and sample not in rows, 'Unexpected or duplicate sample')
            meta = expected[sample]
            require(row['source_id'] == meta['source_id'] and row['official_split'] == 'train'
                    and row['role'] == 'fgd-dev', 'Sample source/split mismatch')
            require(row['attributes'] == meta['specifics'], 'Degradation labels changed')
            require(row['prompt'] == meta['prompt'], 'Prompt changed between evaluation arms')
            require(row['clean_sha256'] == clean[row['source_id']]['clean_sha256'],
                    'Clean reference identity mismatch')
            require(row['training_target'] == 'C' and row['checkpoint_selected_on_dev'] is False,
                    'Invalid training target or dev-based checkpoint selection')
            require(set(row['scores']) == set(ARMS), 'Missing or unexpected F0 arm')
            require(row['shared_perturbed_latent'] is True and row['noise_rms_matched_to_X'] is True,
                    'Sanity arms differ from the fixed evaluation contract')
            require(isinstance(row['w0_bit_exact'], bool), 'Missing exact-off measurement')
            for score in row['scores'].values():
                for metric in ('ssim', 'visqol'):
                    finite(score[metric])
            rows[sample] = row
    require(set(rows) == set(expected) and set(clean_rows) == set(counts),
            'Complete manifest support required before statistics')
    require(len(bindings) == 1, 'Mixed checkpoints, metric runtimes, or evaluation specs')
    return [rows[sample] for sample in sorted(rows)], clean_rows, next(iter(bindings))


def source_estimate(source_ids, values):
    require(len(source_ids) == len(values) and bool(source_ids), 'Invalid paired lengths')
    groups = defaultdict(list)
    for source, value in zip(source_ids, values):
        groups[source].append(finite(value))
    means = np.asarray([np.mean(groups[source]) for source in sorted(groups)])
    require(len(means) >= 2, 'At least two source clusters needed for an interval')
    draws = np.random.default_rng(SEED).integers(len(means), size=(RESAMPLES, len(means)))
    lo, hi = np.quantile(means[draws].mean(axis=1), [.025, .975])
    return dict(mean=float(means.mean()), ci_low=float(lo), ci_high=float(hi),
                sources=len(means), samples=len(values))


def gate_verdict(primary, visqol, clean_condition, noise_delta, w0_bit_exact):
    """Thresholds are the user's inclusive point gates and strict positive CI."""
    tests = dict(
        oracle_ssim_gain=finite(primary['mean']) >= CONTRACT['primary_delta_min'],
        oracle_ssim_positive_ci=finite(primary['ci_low']) > 0,
        oracle_visqol_noninferior=finite(visqol['mean']) >= CONTRACT['visqol_delta_min'],
        clean_condition_sanity=finite(clean_condition['mean']) >= CONTRACT['clean_condition_ssim_min'],
        noise_condition_sanity=finite(noise_delta['mean']) >= CONTRACT['noise_minus_cv_ssim_min'],
        w0_bit_exact=w0_bit_exact is True,
    )
    oracle = all(tests[key] for key in ('oracle_ssim_gain', 'oracle_ssim_positive_ci', 'oracle_visqol_noninferior'))
    sanity = all(tests[key] for key in ('clean_condition_sanity', 'noise_condition_sanity', 'w0_bit_exact'))
    return dict(f0_1='PASS' if oracle else 'FAIL', f0_2='PASS' if sanity else 'FAIL',
                f1_allowed=oracle and sanity, gate_checks=tests,
                failed_checks=[key for key, value in tests.items() if not value])


def analyze_f0(manifest, results, manifest_sha256):
    rows, cleans, binding = validate_support(manifest, results, manifest_sha256)
    require(manifest['sources'] == 64 and len(rows) == 448, 'F0 requires full 64-source dev')
    sources = [row['source_id'] for row in rows]
    table, delta = {}, {}
    for arm in ARMS:
        table[arm], delta[arm] = {}, {}
        for metric in ('ssim', 'visqol'):
            values = [row['scores'][arm][metric] for row in rows]
            refs = [cleans[row['source_id']]['scores']['Cv'][metric] for row in rows]
            table[arm][metric] = source_estimate(sources, values)
            delta[arm][metric] = source_estimate(sources, [a-b for a,b in zip(values, refs)])
    w0 = all(row['w0_bit_exact'] for row in rows)
    verdict = gate_verdict(delta['oracle']['ssim'], delta['oracle']['visqol'],
                           table['clean_condition']['ssim'], delta['noise_condition']['ssim'], w0)
    return dict(status='COMPLETE_F0_ORACLE_DEV_GATE', sources=64, samples=448,
                manifest_sha256=manifest_sha256, frozen_binding=list(binding), contract=CONTRACT,
                table=table, paired_delta_vs_cv=delta, **verdict,
                metric_calls=0, inference_calls=0, gpu_hours=0, fresh_test_accessed=False,
                interpretation='Feasibility on train dev only; not F1 restored-latent quality or a human listening verdict')


def run_f0_gate(spec):
    """File entry point: refuse unbound prerequisites and verify all sealed bytes."""
    from pathlib import Path
    import json
    from sonic_panel.fgd_contracts import pinned_json, require_codec_branch, sha256_file
    required = ('phase_r_audit', 'phase_r_analysis', 'manifest', 'sigma_receipt',
                'training_result', 'checkpoint', 'evaluation_spec', 'score_owners', 'output')
    require(all(spec.get(key) for key in required), 'F0 analysis remains gated: missing immutable prerequisites')
    require(not Path('STOP').exists(), 'Root STOP')
    require(not Path(spec['output']).exists(), 'Preserve the original F0 analysis; never overwrite')
    require_codec_branch(spec['phase_r_audit'], spec['phase_r_analysis'])
    manifest, sigma, training, evaluation = [pinned_json(spec[name]) for name in
        ('manifest', 'sigma_receipt', 'training_result', 'evaluation_spec')]
    require(sigma['status'] == 'VERIFIED_TRAIN_LATENT_RMS'
            and sigma['source_analysis_sha256'] == spec['phase_r_analysis']['sha256'],
            'Sigma must be bound to the complete audited codec branch')
    require(training['status'] == 'TRAINED_PENDING_F0_DEV_GATE' and training['training_target'] == 'C'
            and training['steps'] > 0 and training['fresh_test_scored'] is False,
            'Completed oracle-only training receipt required')
    require(sha256_file(spec['checkpoint']['path']) == spec['checkpoint']['sha256'], 'Adapter hash mismatch')
    require(evaluation['contract'] == CONTRACT and evaluation['checkpoint_choice'] == 'final_training_checkpoint'
            and evaluation['checkpoint_sha256'] == spec['checkpoint']['sha256']
            and evaluation['training_result_sha256'] == spec['training_result']['sha256']
            and evaluation['sigma_receipt_sha256'] == spec['sigma_receipt']['sha256'],
            'Evaluation must use the fixed final oracle checkpoint and noise contract')
    # The immutable execution bundle must bind this spec before any dev score.
    results, evidence, requests = [], [], set()
    for owner in spec['score_owners']:
        collection = pinned_json(owner['collection'])
        require(collection['status'] == 'COMPLETE' and bool(collection['files']), 'Terminal collection required')
        collected = set()
        for pin in collection['files']:
            require(sha256_file(pin['path']) == pin['sha256'], 'Collected sealed evidence changed')
            collected.add((pin['path'], pin['sha256']))
        for key in ('result', 'metric_audit', 'run_lock'):
            pin = owner[key]
            require((pin['path'], pin['sha256']) in collected, 'Result/audit/lock absent from original collection')
        # Verify actual request keys, result digests and complete.json seals too.
        # A summary audit alone cannot certify all underlying metric bytes.
        from sonic_panel.fgd_f0_scoring import verified_cache_root
        _, verified_seals, verified_owner = verified_cache_root(owner)
        result, audit, lock = [verified_owner[name] for name in ('result', 'metric_audit', 'run_lock')]
        require(audit['status'] == 'PASS' and audit['pending_intents'] == 0
                and audit['changed_imported_results'] == 0, 'Metric seals are incomplete or changed')
        new = set(audit['new_request_results'])
        require(len(new) == audit['new_requests'] and not new & requests,
                'A new metric request has more than one owner')
        require(audit['sealed_requests'] == audit['imported_requests'] + len(new), 'Metric audit count mismatch')
        requests |= new
        require(result['metric_audit_sha256'] == owner['metric_audit']['sha256'], 'Metric audit binding changed')
        for field, expected in dict(checkpoint_sha256=spec['checkpoint']['sha256'],
                sigma_receipt_sha256=spec['sigma_receipt']['sha256'],
                phase_r_analysis_sha256=spec['phase_r_analysis']['sha256'],
                evaluation_spec_sha256=spec['evaluation_spec']['sha256'],
                manifest_sha256=spec['manifest']['sha256']).items():
            require(result[field] == lock[field] == expected, 'Score execution provenance mismatch: '+field)
        require(result['metric_binding'] == lock['metric_binding'] == evaluation['metric_binding'],
                'Mixed metric runtime binding')
        require(lock['contract'] == CONTRACT and lock['checkpoint_selected_on_dev'] is False,
                'Scoring lock changed the evaluation contract')
        results.append(result)
        evidence.append(owner)
    result = analyze_f0(manifest, results, spec['manifest']['sha256'])
    result.update(evidence=evidence, phase_r_analysis=spec['phase_r_analysis'],
                  training_result=spec['training_result'], evaluation_spec=spec['evaluation_spec'])
    with Path(spec['output']).open('x') as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write('\n')
    return result
