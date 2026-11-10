"""Calibrate F0 noise using original hash-pinned R7/EC arrays, never new inference."""
from collections import defaultdict
from pathlib import Path
import hashlib
import json
import math

import numpy as np


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_latent(pin, shape):
    path = Path(pin['path'])
    if sha(path) != pin['sha256']:
        raise ValueError('Stored latent hash differs from original generation receipt')
    value = np.load(path, allow_pickle=False)
    if value.shape != tuple(shape) or value.dtype != np.dtype('float32') or not np.isfinite(value).all():
        raise ValueError('Stored latent shape, float32 dtype or finite-value contract failed')
    return value.astype(np.float64)


def calibrate_sigma(pairs, expected, shape=(1, 64, 645)):
    """Square before averaging: E||sigma*epsilon||² matches E||Zhat-EC||²."""
    required = {row['id']: row['source_id'] for row in expected}
    if len(required) != len(expected) or any(row['official_split'] != 'train' for row in expected):
        raise ValueError('Calibration manifest must be unique official train only')
    expected_counts = defaultdict(int)
    for source in required.values():
        expected_counts[source] += 1
    if not expected_counts or set(expected_counts.values()) != {7}:
        raise ValueError('Calibration requires complete seven-variant source clusters')
    actual = {row['sample_id']: row for row in pairs}
    if len(actual) != len(pairs) or set(actual) != set(required):
        raise ValueError('Missing or duplicate R7 source/variant ownership')
    groups, receipts, clean_pins = defaultdict(list), [], {}
    for sample in sorted(actual):
        row = actual[sample]
        source = required[sample]
        if row['source_id'] != source or row['official_split'] != 'train' or row['row'] != 'R7':
            raise ValueError('Calibration cannot use another row, source or split')
        if source in clean_pins and clean_pins[source] != row['EC']['sha256']:
            raise ValueError('A source has inconsistent clean latent identities')
        clean_pins[source] = row['EC']['sha256']
        z, ec = load_latent(row['Z'], shape), load_latent(row['EC'], shape)
        difference = z-ec
        l2 = float(np.linalg.norm(difference.ravel()))
        if not math.isclose(l2, float(row['audited_l2']), rel_tol=1e-10, abs_tol=1e-10):
            raise ValueError('Stored arrays do not reproduce the already-audited latent distance')
        mse = float(np.mean(difference*difference))
        groups[source].append(mse)
        receipts.append(dict(source_id=source, sample_id=sample, shape=list(shape),
            Z_sha256=row['Z']['sha256'], EC_sha256=row['EC']['sha256'], l2=l2, coordinate_mse=mse))
    source_mse = {source: float(np.mean(values)) for source, values in sorted(groups.items())}
    sigma = math.sqrt(float(np.mean(list(source_mse.values()))))
    return dict(status='VERIFIED_TRAIN_LATENT_RMS', sigma=sigma, sources=len(groups), samples=len(pairs),
        shape=list(shape), coordinate_count=int(np.prod(shape)), source_mean_squared_errors=source_mse,
        estimator='sqrt(equal-source mean of seven-variant mean squared coordinate error Zhat minus EC)',
        assumption='An isotropic Gaussian matches error energy, not the observed structured error distribution',
        rows=receipts, metric_calls=0, new_inference_calls=0, gpu_hours=0, official_split='train')


def main(spec):
    from sonic_panel.fgd_contracts import pinned_json, require_codec_branch
    if not all(spec.get(key) for key in ['phase_r_audit', 'phase_r_analysis', 'manifest', 'generation_results']):
        raise RuntimeError('Calibration remains gated: missing immutable Phase R and stored-generation bindings')
    if Path('STOP').exists():
        raise RuntimeError('Root STOP')
    require_codec_branch(spec['phase_r_audit'], spec['phase_r_analysis'])
    audit, analysis = pinned_json(spec['phase_r_audit']), pinned_json(spec['phase_r_analysis'])
    manifest = pinned_json(spec['manifest'])
    if spec['manifest']['sha256'] != audit['manifest_sha256'] or set(manifest['sources']) != set(analysis['sources']):
        raise ValueError('Calibration support differs from audited Phase R')
    distances = {}
    for pin in analysis['evidence']:
        result = pinned_json(pin)
        for row in result['latents']:
            if row['row'] == 'R7':
                key = (row['source_id'], row['key'])
                if key in distances:
                    raise ValueError('Duplicate audited R7 distance')
                distances[key] = row['z_vs_ec']['l2']
    pairs, seen_sources = [], set()
    for pin in spec['generation_results']:
        generated = pinned_json(pin)
        if generated['status'] != 'COMPLETE' or generated['official_split'] != 'train' or generated['metric_calls'] != 0:
            raise ValueError('Original complete train-only generation receipt required')
        sources = {row['source_id']: row for row in generated['sources']}
        if len(sources) != len(generated['sources']) or set(sources) & seen_sources:
            raise ValueError('Duplicate generation source ownership')
        seen_sources |= set(sources)
        root = Path(pin['path']).parent
        for row in generated['rows']:
            if row['row'] != 'R7':
                continue
            source, key = row['source_id'], row['key']
            if not source.isdigit() or key != 'R7-'+row['sample_id'] or not row['sample_id'].startswith(source+'_deg'):
                raise ValueError('Unexpected latent path/source identity')
            if not row['pcm16_bit_identical']:
                raise ValueError('Original restoration identity was not preserved')
            pairs.append(dict(source_id=source, sample_id=row['sample_id'], row='R7', official_split='train',
                EC=dict(path=str(root/source/'EC.npy'), sha256=sources[source]['latent_sha256']),
                Z=dict(path=str(root/source/key/'Z.npy'), sha256=row['hashes']['Z.npy']),
                audited_l2=distances[(source, key)]))
    if seen_sources != set(manifest['sources']):
        raise ValueError('Stored generation support must cover the full audited train cohort')
    result = calibrate_sigma(pairs, manifest['rows'])
    result.update(source_analysis_sha256=spec['phase_r_analysis']['sha256'],
        manifest_sha256=spec['manifest']['sha256'], generation_receipts=spec['generation_results'])
    with Path(spec['output']).open('x') as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
    return result
