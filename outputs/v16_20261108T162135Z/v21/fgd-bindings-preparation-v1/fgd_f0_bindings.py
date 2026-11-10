"""Prospective F0 evaluation provenance; no inference or metric entry point."""
from collections import Counter
import json
import math
from pathlib import Path

from sonic_panel.fgd_contracts import pinned_json, require_codec_branch, sha256_file
from sonic_panel.fgd_f0_evaluation import NOISE_RECIPE, inherited_clean_rows
from sonic_panel.fgd_f0_gates import CONTRACT


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_baseline_owner(owner):
    """Verify original collection, result/lock/audit and every sealed request."""
    from audit_metric_cache import snapshot
    collection = pinned_json(owner['collection'])
    require(collection['status'] == 'COMPLETE' and collection['files'], 'Complete original baseline collection required')
    pins = collection['files']
    identities = {(item['path'], item['sha256']) for item in pins}
    require(len(identities) == len(pins) and len({item['path'] for item in pins}) == len(pins),
            'Duplicate collected path')
    for item in pins:
        require(sha256_file(item['path']) == item['sha256'], 'Changed collected baseline evidence')
    for name in ('result', 'run_lock', 'metric_audit'):
        pin = owner[name]
        require((pin['path'], pin['sha256']) in identities, 'Baseline binding absent from original collection')
    result, lock, audit = [pinned_json(owner[name]) for name in ('result', 'run_lock', 'metric_audit')]
    require(result['metric_audit_sha256'] == owner['metric_audit']['sha256'], 'Baseline metric audit binding changed')
    require(audit['status'] == 'PASS' and audit['pending_intents'] == 0
            and audit['changed_imported_results'] == 0, 'Baseline metric audit failed')
    result_path = Path(owner['result']['path'])
    require(result_path.parent.name == 'fgd-baseline-scored', 'Unexpected original baseline result layout')
    root = result_path.parent.parent
    sealed = snapshot(root)
    require(len(sealed) == audit['sealed_requests']
            and audit['sealed_requests'] == audit['imported_requests'] + audit['new_requests'],
            'Baseline seal count mismatch')
    new = audit['new_request_results']
    require(len(new) == audit['new_requests'] and all(sealed.get(key) == digest for key, digest in new.items()),
            'Baseline new-request seals changed')
    for key in sealed:
        for filename in ('intent.json', 'result.json', 'complete.json'):
            path = root/key/filename
            require((str(path), sha256_file(path)) in identities, 'Metric seal absent from original collection')
    return result, lock, new


def verify_f0_evaluation_bindings(spec):
    """Return verified immutable inputs; this function never runs a model/metric."""
    needed = ('phase_r_audit', 'phase_r_analysis', 'manifest', 'rows', 'sigma_receipt',
              'training_result', 'training_config', 'checkpoint', 'checkpoint_receipt',
              'evaluation_spec', 'baseline_owners')
    require(all(spec.get(name) for name in needed), 'F0 evaluation remains gated: missing immutable bindings')
    require(not Path('STOP').exists(), 'Root STOP')
    require_codec_branch(spec['phase_r_audit'], spec['phase_r_analysis'])
    manifest, sigma, training, config, checkpoint, evaluation = [pinned_json(spec[name]) for name in
        ('manifest', 'sigma_receipt', 'training_result', 'training_config', 'checkpoint_receipt', 'evaluation_spec')]
    require(manifest['role'] == 'fgd-dev' and manifest['sources'] == 64, 'Full fgd-dev manifest required')
    expected = {row['id']: row for row in manifest['rows']}
    counts = Counter(row['source_id'] for row in manifest['rows'])
    require(len(expected) == len(manifest['rows']) == 448 and len(counts) == 64
            and set(counts.values()) == {7}, 'Invalid full dev source support')
    require(all(row['official_split'] == 'train' and row['role'] == 'fgd-dev'
                for row in expected.values()), 'Official train dev only')
    rows = spec['rows']
    require(len({row['id'] for row in rows}) == len(rows)
            and all(expected.get(row['id']) == row for row in rows), 'Changed or duplicate evaluation row')
    selected = Counter(row['source_id'] for row in rows)
    require(selected and set(selected.values()) == {7}, 'Whole seven-variant evaluation sources required')
    require(sigma['status'] == 'VERIFIED_TRAIN_LATENT_RMS'
            and sigma['source_analysis_sha256'] == spec['phase_r_analysis']['sha256'], 'Sigma provenance mismatch')
    require(isinstance(sigma['sigma'], (int, float)) and not isinstance(sigma['sigma'], bool)
            and math.isfinite(sigma['sigma']) and sigma['sigma'] >= 0, 'Invalid calibrated sigma')
    require(training['status'] == 'TRAINED_PENDING_F0_DEV_GATE' and training['training_target'] == 'C'
            and training['steps'] > 0 and training['fresh_test_scored'] is False
            and training['root_stop_observed'] is False, 'Completed uninterrupted oracle training required')
    require(sha256_file(spec['checkpoint']['path']) == spec['checkpoint']['sha256'], 'Adapter bytes changed')
    require(checkpoint['step'] == training['steps'] and checkpoint['training_target'] == 'C'
            and checkpoint['phase'] == 'F0-oracle'
            and checkpoint['adapter_sha256'] == spec['checkpoint']['sha256']
            and checkpoint['config_sha256'] == spec['training_config']['sha256'],
            'Checkpoint is not the bound final oracle checkpoint')
    require(config['phase_r_analysis'] == spec['phase_r_analysis']
            and config['sigma_receipt'] == spec['sigma_receipt'], 'Training used different causal/sigma evidence')
    require(evaluation['contract'] == CONTRACT and evaluation['noise_recipe'] == NOISE_RECIPE
            and evaluation['checkpoint_choice'] == 'final_training_checkpoint', 'Evaluation recipe changed')
    for field, key in [('checkpoint_sha256','checkpoint'), ('training_result_sha256','training_result'),
                       ('sigma_receipt_sha256','sigma_receipt'), ('manifest_sha256','manifest'),
                       ('phase_r_analysis_sha256','phase_r_analysis')]:
        require(evaluation[field] == spec[key]['sha256'], 'Evaluation binding mismatch: '+field)
    require(evaluation['selection'] is False and evaluation['fresh_test'] is False,
            'Evaluation cannot select checkpoints or use fresh test')
    owners, requests = [], set()
    for owner in spec['baseline_owners']:
        result, lock, new = verify_baseline_owner(owner)
        require(not requests & set(new), 'Duplicate original baseline metric ownership')
        requests.update(new)
        owners.append((result, lock))
    clean_rows, binding = inherited_clean_rows(rows, owners, spec['manifest']['sha256'])
    require(binding == evaluation['metric_binding'], 'Evaluation and inherited Cv runtimes differ')
    return dict(status='VERIFIED_F0_EVALUATION_INPUT_BINDINGS', rows=rows, clean_rows=clean_rows,
        metric_binding=binding, sigma=float(sigma['sigma']), checkpoint_sha256=spec['checkpoint']['sha256'],
        evaluation_spec_sha256=spec['evaluation_spec']['sha256'],
        baseline_new_requests_verified=len(requests), metric_calls=0, model_calls=0,
        interpretation='Provenance only. Device/quota feasibility, mounted audio/latent bytes and executable worker remain separately required.')
