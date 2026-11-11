"""Independent no-X F0 evaluation using the unchanged source-bootstrap gate.

The pure helpers below do not authorize inference or score data. The file gate
requires complete original collections and immutable causal/training bindings.
"""
from collections import Counter
import json
import math
from pathlib import Path

import numpy as np

from sonic_panel.fgd_contracts import pinned_json, require_codec_branch, sha256_file
from sonic_panel.fgd_f0_evaluation import NOISE_RECIPE, array_sha256, inherited_clean_rows, sample_rng
from sonic_panel.fgd_f0_gates import CONTRACT as FGD_CONTRACT, finite, require, source_estimate

CONTRACT = {key: FGD_CONTRACT[key] for key in (
    'primary_delta_min', 'primary_ci_low_strictly_greater_than', 'visqol_delta_min',
    'source_count', 'variants_per_source', 'bootstrap_seed', 'bootstrap_resamples',
    'bootstrap_unit', 'bootstrap_interval', 'aggregation', 'cv_reference')}
CONTRACT.update(arm='DFT', model_inputs=['z'],
    evaluation_latent='same sample-addressed EC perturbation as the FGD oracle',
    multiplicity='conjunctive F0.1 feasibility; no selection or p-value search',
    f0_2='NOT_APPLICABLE_NO_X', checkpoint_choice='final_training_checkpoint')
BINDINGS = ('metric_binding', 'checkpoint_sha256', 'sigma_receipt_sha256',
            'phase_r_analysis_sha256', 'evaluation_spec_sha256', 'matched_plans_sha256')


def valid_hash(value):
    return isinstance(value, str) and len(value) == 64 and set(value) <= set('0123456789abcdef')


def oracle_latent(clean_latent, sample_id, sigma):
    """Use the original FGD evaluation RNG without accepting X, C or prompts."""
    ec = np.asarray(clean_latent)
    require(type(sigma) in (int, float) and math.isfinite(sigma) and sigma >= 0,
            'Finite nonnegative calibrated sigma required')
    require(ec.ndim == 3 and ec.shape[:2] == (1, 64) and ec.shape[2] > 0
            and ec.dtype == np.float32 and np.isfinite(ec).all(), 'Finite float32 EC required')
    noise = sample_rng(sample_id, NOISE_RECIPE['latent_domain']).standard_normal(ec.shape).astype('<f4')
    z = ec + np.float32(sigma) * noise
    require(np.isfinite(z).all(), 'Nonfinite perturbed latent')
    return z, dict(sample_id=sample_id, sigma=float(sigma), noise_recipe=NOISE_RECIPE,
        clean_latent_sha256=array_sha256(ec), latent_noise_sha256=array_sha256(noise),
        shared_perturbed_latent_sha256=array_sha256(z), model_inputs=['z'])


def render_latent_only(model, clean_latent, sample_id, sigma, device):
    """Call only after causal, runtime, mounted-asset and session checks."""
    import torch
    require(not model.training, 'Evaluation requires model.eval()')
    values, receipt = oracle_latent(clean_latent, sample_id, sigma)
    z = torch.from_numpy(values).to(device)
    with torch.inference_mode():
        reference = model.decoder(z)
        off = model(z, strength=0)
        wave = model(z, strength=1)
        require(reference.ndim == 3 and reference.shape[:2] == (1, 2)
                and reference.shape[2] > 0 and off.shape == wave.shape == reference.shape,
                'Invalid stereo decode shape')
        require(all(v.dtype == torch.float32 and torch.isfinite(v).all().item()
                    for v in (reference, off, wave)), 'Invalid decoder waveform')
        receipt['w0_bit_exact'] = bool(torch.equal(off.contiguous().view(torch.int32),
                                                  reference.contiguous().view(torch.int32)))
        result = wave.detach().cpu().numpy().copy()
        receipt.update(arm='DFT', rendered_sha256=array_sha256(result),
            w0_reference_sha256=array_sha256(reference.detach().cpu().numpy()),
            training_target='C', checkpoint_selected_on_dev=False,
            model_calls=3, metric_calls=0, clean_codec_generation_calls=0)
    return result, receipt


def verdict(primary, visqol):
    checks = dict(oracle_ssim_gain=finite(primary['mean']) >= CONTRACT['primary_delta_min'],
        oracle_ssim_positive_ci=finite(primary['ci_low']) > CONTRACT['primary_ci_low_strictly_greater_than'],
        oracle_visqol_noninferior=finite(visqol['mean']) >= CONTRACT['visqol_delta_min'])
    passed = all(checks.values())
    return dict(f0_1='PASS' if passed else 'FAIL', f0_2='NOT_APPLICABLE_NO_X',
        dft_f1_allowed=passed, fgd_gate_opened=False, main_method_switched=False,
        gate_checks=checks, failed_checks=[key for key, value in checks.items() if not value])


def validate_support(manifest, results, manifest_sha256):
    require(valid_hash(manifest_sha256), 'Invalid manifest digest')
    require(manifest['role'] == 'fgd-dev' and manifest['sources'] == 64, 'Full fgd-dev required')
    expected = {row['id']: row for row in manifest['rows']}
    counts = Counter(row['source_id'] for row in manifest['rows'])
    require(len(expected) == len(manifest['rows']) == 448 and len(counts) == 64
            and set(counts.values()) == {7}, 'Full 64-source seven-variant support required')
    require(all(r['role'] == 'fgd-dev' and r['official_split'] == 'train' for r in expected.values()),
            'Official train dev only')
    rows, cleans, seen_sources, bindings, sigmas = {}, {}, set(), set(), set()
    for result in results:
        require(result['status'] == 'COMPLETE_DFT_F0_ORACLE_DEV' and result['arm'] == 'DFT',
                'Complete DFT oracle scores required')
        require(result['official_split'] == 'train' and result['role'] == 'fgd-dev'
                and result['selection'] is False and result['fresh_test_accessed'] is False,
                'Invalid split or selection use')
        require(result['manifest_sha256'] == manifest_sha256 and result['contract'] == CONTRACT,
                'DFT manifest or evaluation contract changed')
        binding = tuple(result[key] for key in BINDINGS)
        require(all(valid_hash(value) for value in binding), 'Invalid provenance digest')
        bindings.add(binding)
        owned = Counter(row['source_id'] for row in result['rows'])
        require(owned and set(owned.values()) == {7} and len(owned) == result['sources']
                and len(result['rows']) == result['samples'] and not seen_sources & set(owned),
                'Partial or overlapping source ownership')
        seen_sources.update(owned)
        clean = {row['source_id']: row for row in result['clean_rows']}
        require(len(clean) == len(result['clean_rows']) and set(clean) == set(owned),
                'Unique inherited Cv references required')
        for source, record in clean.items():
            require(record['official_split'] == 'train' and set(record['scores']) == {'Cv'}
                    and record['reused_sealed_reference'] is True and record['new_clean_metric_calls'] == 0,
                    'Only original sealed Cv references may be used')
            for metric in ('ssim', 'visqol'):
                finite(record['scores']['Cv'][metric])
            cleans[source] = record
        for row in result['rows']:
            sample = row['sample_id']
            require(sample in expected and sample not in rows, 'Unexpected or duplicate sample')
            meta = expected[sample]
            require(row['source_id'] == meta['source_id'] and row['official_split'] == 'train'
                    and row['role'] == 'fgd-dev' and row['attributes'] == meta['specifics'],
                    'Sample source, split or labels changed')
            require(row['clean_sha256'] == clean[meta['source_id']]['clean_sha256'],
                    'Clean reference identity changed')
            require(row['training_target'] == 'C' and row['checkpoint_selected_on_dev'] is False,
                    'Invalid training target or dev-selected checkpoint')
            require(set(row['scores']) == {'dft'}, 'Only the DFT score belongs to this gate')
            for metric in ('ssim', 'visqol'):
                finite(row['scores']['dft'][metric])
            pairing = row['render_pairing']
            require(pairing['sample_id'] == sample and pairing['arm'] == 'DFT'
                    and pairing['model_inputs'] == ['z'] and pairing['noise_recipe'] == NOISE_RECIPE
                    and pairing['training_target'] == 'C' and pairing['checkpoint_selected_on_dev'] is False,
                    'DFT input boundary or paired noise recipe changed')
            require(type(pairing['w0_bit_exact']) is bool, 'Exact-off observation missing')
            for name in ('clean_latent_sha256', 'latent_noise_sha256', 'shared_perturbed_latent_sha256'):
                require(valid_hash(pairing[name]), 'Latent pairing identity missing')
            sigma = finite(pairing['sigma'])
            require(sigma >= 0, 'Invalid sigma')
            sigmas.add(sigma)
            rows[sample] = row
    require(set(rows) == set(expected) and set(cleans) == set(counts), 'Missing full dev support')
    require(len(bindings) == len(sigmas) == 1, 'Mixed checkpoint, runtime, plan or sigma')
    return [rows[sample] for sample in sorted(rows)], cleans, next(iter(bindings))


def analyze(manifest, results, manifest_sha256):
    rows, cleans, binding = validate_support(manifest, results, manifest_sha256)
    sources = [row['source_id'] for row in rows]
    table, delta = {}, {}
    for metric in ('ssim', 'visqol'):
        values = [row['scores']['dft'][metric] for row in rows]
        refs = [cleans[row['source_id']]['scores']['Cv'][metric] for row in rows]
        table[metric] = source_estimate(sources, values)
        delta[metric] = source_estimate(sources, [a-b for a, b in zip(values, refs)])
    return dict(status='COMPLETE_DFT_F0_ORACLE_DEV_GATE', arm='DFT', sources=64, samples=448,
        manifest_sha256=manifest_sha256, frozen_binding=dict(zip(BINDINGS, binding)), contract=CONTRACT,
        table=table, paired_delta_vs_cv=delta, **verdict(delta['ssim'], delta['visqol']),
        w0_bit_exact_observed=all(row['render_pairing']['w0_bit_exact'] for row in rows),
        metric_calls=0, inference_calls=0, gpu_hours=0, fresh_test_accessed=False,
        interpretation='Independent no-X oracle feasibility only; no FGD gate or V.6 direction switch')


def verify_bindings(spec):
    required = ('phase_r_audit', 'phase_r_analysis', 'manifest', 'sigma_receipt', 'training_result',
                'training_config', 'checkpoint', 'checkpoint_receipt', 'evaluation_spec', 'matched_plans',
                'baseline_owners', 'rows')
    require(all(spec.get(key) for key in required), 'DFT F0 remains gated: immutable bindings missing')
    require(spec.get('arm') == 'DFT' and not Path('STOP').exists(), 'DFT arm required; honor root STOP')
    require_codec_branch(spec['phase_r_audit'], spec['phase_r_analysis'])
    manifest, sigma, training, config, checkpoint, evaluation, plans = [pinned_json(spec[name]) for name in
        ('manifest', 'sigma_receipt', 'training_result', 'training_config', 'checkpoint_receipt', 'evaluation_spec', 'matched_plans')]
    from sonic_panel.f0_plan_validation import validate_evaluation_training_plans
    validate_evaluation_training_plans(plans)
    require(config['arm'] == training['arm'] == checkpoint['arm'] == evaluation['arm'] == 'DFT',
            'Cannot inherit another arm training result')
    require(config['matched_plans'] == spec['matched_plans']
            and checkpoint['matched_plans_sha256'] == spec['matched_plans']['sha256']
            and config['training'] == plans['DFT']['training'], 'Matched plan or training recipe changed')
    for field, key in [('dev_manifest_sha256', 'manifest'), ('sigma_receipt_sha256', 'sigma_receipt'),
                       ('phase_r_analysis_sha256', 'phase_r_analysis')]:
        require(plans['DFT'][field] == spec[key]['sha256'], 'Matched plan provenance differs: '+field)
    require(training['status'] == 'TRAINED_PENDING_F0_DEV_GATE' and training['fixed_steps_complete'] is True
            and training['steps'] == checkpoint['step'] == config['training']['max_steps'] > 0
            and training['training_target'] == checkpoint['training_target'] == 'C'
            and training['root_stop_observed'] is training['fresh_test_scored'] is False,
            'Completed uninterrupted final oracle checkpoint required')
    require(checkpoint['phase'] == 'F0-oracle' and checkpoint['config_sha256'] == spec['training_config']['sha256']
            and checkpoint['adapter_sha256'] == spec['checkpoint']['sha256']
            and sha256_file(spec['checkpoint']['path']) == spec['checkpoint']['sha256'], 'Final checkpoint bytes differ')
    require(config['phase_r_analysis'] == spec['phase_r_analysis'] and config['sigma_receipt'] == spec['sigma_receipt']
            and config['dev_manifest'] == spec['manifest'], 'Training causal/sigma/dev provenance differs')
    require(sigma['status'] == 'VERIFIED_TRAIN_LATENT_RMS'
            and sigma['source_analysis_sha256'] == spec['phase_r_analysis']['sha256']
            and finite(sigma['sigma']) >= 0, 'Calibrated training sigma required')
    require(evaluation['contract'] == CONTRACT and evaluation['noise_recipe'] == NOISE_RECIPE
            and evaluation['checkpoint_choice'] == 'final_training_checkpoint'
            and evaluation['selection'] is evaluation['fresh_test'] is False, 'Locked DFT evaluation required')
    for field, key in [('checkpoint_sha256', 'checkpoint'), ('training_result_sha256', 'training_result'),
                       ('sigma_receipt_sha256', 'sigma_receipt'), ('manifest_sha256', 'manifest'),
                       ('phase_r_analysis_sha256', 'phase_r_analysis'), ('matched_plans_sha256', 'matched_plans')]:
        require(evaluation[field] == spec[key]['sha256'], 'Evaluation binding changed: '+field)
    expected = {row['id']: row for row in manifest['rows']}
    require(manifest['role'] == 'fgd-dev' and manifest['sources'] == 64 and len(expected) == len(manifest['rows']) == 448
            and len({r['source_id'] for r in manifest['rows']}) == 64
            and set(Counter(r['source_id'] for r in manifest['rows']).values()) == {7}
            and all(r['role'] == 'fgd-dev' and r['official_split'] == 'train' for r in manifest['rows']),
            'Complete official-train dev manifest required')
    require(len({r['id'] for r in spec['rows']}) == len(spec['rows'])
            and all(expected.get(r['id']) == r for r in spec['rows']), 'Evaluation rows changed')
    from sonic_panel.fgd_f0_bindings import verify_baseline_owner
    owners, requests = [], set()
    for owner in spec['baseline_owners']:
        result, lock, new = verify_baseline_owner(owner)
        require(not requests & set(new), 'Duplicate original baseline metric owner')
        requests.update(new)
        owners.append((result, lock))
    cleans, binding = inherited_clean_rows(spec['rows'], owners, spec['manifest']['sha256'])
    require(binding == evaluation['metric_binding'] == plans['DFT']['metric_binding'], 'Pinned Cv runtime differs')
    return dict(manifest=manifest, clean_rows=cleans, metric_binding=binding, sigma=float(sigma['sigma']))


def run_gate(spec):
    """Verify original seals and immutable bindings before independent statistics."""
    require(spec.get('score_owners') and spec.get('output'), 'DFT F0 remains gated: score owners missing')
    require(not Path(spec['output']).exists(), 'Preserve original gate evidence')
    verified = verify_bindings(spec)
    expected = {r['source_id']: r for r in verified['clean_rows']}
    results, requests = [], set()
    from sonic_panel.fgd_f0_scoring import verified_cache_root
    for owner in spec['score_owners']:
        _, _, data = verified_cache_root(owner)
        result, lock, audit = (data[key] for key in ('result', 'run_lock', 'metric_audit'))
        new = set(audit['new_request_results'])
        require(not new & requests, 'Duplicate DFT metric ownership')
        requests.update(new)
        require(result['contract'] == lock['contract'] == CONTRACT, 'DFT score contract differs')
        for field in BINDINGS:
            key = field.removesuffix('_sha256')
            value = verified['metric_binding'] if field == 'metric_binding' else spec[key]['sha256']
            require(result[field] == lock[field] == value, 'DFT score binding differs: '+field)
        require(result['manifest_sha256'] == lock['manifest_sha256'] == spec['manifest']['sha256'], 'Manifest changed')
        require(all(row == expected.get(row['source_id']) for row in result['clean_rows']), 'Original Cv values changed')
        require(all(row['render_pairing']['sigma'] == verified['sigma'] for row in result['rows']), 'Sigma differs')
        results.append(result)
    result = analyze(verified['manifest'], results, spec['manifest']['sha256'])
    result.update(evidence=spec['score_owners'], training_result=spec['training_result'],
                  phase_r_analysis=spec['phase_r_analysis'], evaluation_spec=spec['evaluation_spec'])
    with Path(spec['output']).open('x') as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write('\n')
    return result
