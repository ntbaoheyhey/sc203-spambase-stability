"""Prospective paired F0 evaluation primitives; no launch or metric calculation."""
import hashlib
import json
import math

import numpy as np

SEED = 20261111
NOISE_RECIPE = {
    'seed': SEED,
    'rng': 'numpy Generator PCG64, normal draws cast to little-endian float32',
    'sample_seed': 'first 128 bits of SHA256 of compact JSON [seed, sample_id, domain]',
    'latent_domain': 'F0-independent-dev-latent-noise-v1',
    'condition_domain': 'F0-independent-dev-condition-noise-v1',
    'noise_rms': 'one stereo RMS per sample, float64 accumulation, no mean subtraction',
    'latent_pairing': 'one EC perturbation shared unchanged by all three arms',
    'partition_independent': True,
    'cv_reference': 'reuse original fixed-baseline clean-codec scores and seals only',
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def array_sha256(value):
    array = np.ascontiguousarray(value, dtype='<f4')
    header = json.dumps({'dtype': '<f4', 'shape': list(array.shape)},
                        sort_keys=True, separators=(',', ':')).encode()
    return hashlib.sha256(header + b'\n' + array.tobytes()).hexdigest()


def sample_rng(sample_id, domain):
    require(isinstance(sample_id, str) and bool(sample_id), 'Nonempty sample identity required')
    require(domain in (NOISE_RECIPE['latent_domain'], NOISE_RECIPE['condition_domain']),
            'Unknown evaluation noise domain')
    message = json.dumps([SEED, sample_id, domain], separators=(',', ':')).encode()
    seed = int.from_bytes(hashlib.sha256(message).digest()[:16], 'big')
    return np.random.Generator(np.random.PCG64(seed))


def paired_conditions(clean_latent, degraded, clean, sample_id, sigma):
    require(isinstance(sigma, (int, float)) and not isinstance(sigma, bool)
            and math.isfinite(sigma) and sigma >= 0, 'Measured finite nonnegative sigma required')
    arrays = [np.asarray(value) for value in (clean_latent, degraded, clean)]
    ec, x, c = arrays
    require(ec.ndim == 3 and ec.shape[0] == 1 and ec.shape[1] == 64 and ec.shape[2] > 0,
            'One 64-channel clean latent required')
    require(x.shape == c.shape and x.ndim == 3 and x.shape[:2] == (1, 2)
            and x.shape[2] > 0, 'Equal one-sample stereo conditions required')
    require(all(value.dtype == np.float32 and np.isfinite(value).all() for value in arrays),
            'Finite float32 inputs required; no implicit dtype conversion')
    latent_noise = sample_rng(sample_id, NOISE_RECIPE['latent_domain']).standard_normal(ec.shape).astype('<f4')
    z = ec + np.float32(sigma) * latent_noise
    require(np.isfinite(z).all(), 'Perturbation produced nonfinite values')
    noise = sample_rng(sample_id, NOISE_RECIPE['condition_domain']).standard_normal(x.shape).astype('<f4')
    rms_x = float(np.sqrt(np.mean(np.square(x, dtype=np.float64))))
    rms_n = float(np.sqrt(np.mean(np.square(noise, dtype=np.float64))))
    require(rms_n > 0 and math.isfinite(rms_n), 'Invalid sampled noise RMS')
    noise = (noise * (rms_x / rms_n)).astype('<f4')
    measured = float(np.sqrt(np.mean(np.square(noise, dtype=np.float64))))
    require(math.isclose(measured, rms_x, rel_tol=1e-6, abs_tol=1e-10), 'Condition noise RMS mismatch')
    receipt = dict(sample_id=sample_id, seed=SEED, sigma=float(sigma), noise_recipe=NOISE_RECIPE,
        clean_latent_sha256=array_sha256(ec), shared_perturbed_latent_sha256=array_sha256(z),
        latent_noise_sha256=array_sha256(latent_noise), input_sha256=array_sha256(x),
        clean_condition_sha256=array_sha256(c), noise_condition_sha256=array_sha256(noise),
        input_rms=rms_x, noise_condition_rms=measured, shared_perturbed_latent=True,
        noise_rms_matched_to_X=True, metric_calls=0)
    return z, {'oracle': x, 'clean_condition': c, 'noise_condition': noise}, receipt


def render_fixed_arms(model, clean_latent, degraded, clean, sample_id, prompt, sigma, device):
    """Call only after launch guards; every arm uses the same latent and prompt."""
    import torch
    require(isinstance(prompt, str), 'Unchanged manifest prompt required')
    require(not model.training, 'Evaluation requires model.eval()')
    z_array, conditions, receipt = paired_conditions(clean_latent, degraded, clean, sample_id, sigma)
    z = torch.from_numpy(z_array).to(device)
    with torch.inference_mode():
        reference = model.decoder(z)
        off = model(z, None, None, strength=0)
        require(reference.shape == degraded.shape and reference.dtype == torch.float32
                and off.dtype == torch.float32 and torch.isfinite(reference).all().item(),
                'Frozen decode length or finite-value contract failed')
        receipt['w0_bit_exact'] = bool(torch.equal(off.contiguous().view(torch.int32),
                                                  reference.contiguous().view(torch.int32)))
        receipt['w0_reference_sha256'] = array_sha256(reference.detach().cpu().numpy())
        # False off-path equality is retained as a failed sanity observation.
        rendered = {}
        for arm, condition in conditions.items():
            wave = model(z, torch.from_numpy(condition).to(device), [prompt], strength=1)
            require(wave.shape == reference.shape and wave.dtype == torch.float32
                    and torch.isfinite(wave).all().item(),
                    'Invalid adapter waveform')
            rendered[arm] = wave.detach().cpu().numpy().copy()
    receipt.update(prompt=prompt, rendered_hashes={k: array_sha256(v) for k,v in rendered.items()},
        training_target='C', checkpoint_selected_on_dev=False, model_calls=5,
        clean_codec_generation_calls=0)
    return rendered, receipt


def inherited_clean_rows(manifest_rows, baseline_results, manifest_sha256):
    """Consume existing clean-codec observations, without calling any metric."""
    expected = {}
    for row in manifest_rows:
        require(row['official_split'] == 'train' and row['role'] == 'fgd-dev', 'Official train dev only')
        require(row['id'] not in expected, 'Duplicate requested sample')
        expected[row['id']] = row
    require(expected, 'Nonempty complete-source support required')
    source_counts = {}
    for row in expected.values():
        source_counts[row['source_id']] = source_counts.get(row['source_id'], 0) + 1
    require(set(source_counts.values()) == {7}, 'Whole seven-variant source clusters required')
    rows, cleans, bindings, seen_sources = {}, {}, set(), set()
    for result, lock in baseline_results:
        require(result['status'] == 'COMPLETE_FIXED_TRAIN_DEV_BASELINES'
                and result['official_split'] == 'train' and result['role'] == 'fgd-dev'
                and result['selection'] is False and result['fresh_test_accessed'] is False,
                'Invalid original baseline owner')
        require(result['manifest_sha256'] == lock['manifest_sha256'] == manifest_sha256,
                'Baseline manifest mismatch')
        binding = lock['metric_binding']
        require(isinstance(binding, str) and len(binding) == 64
                and set(binding) <= set('0123456789abcdef'), 'Invalid metric binding')
        bindings.add(binding)
        owner_rows = {r['sample_id']: r for r in result['rows']}
        require(len(owner_rows) == len(result['rows']) == result['samples'], 'Duplicate original baseline sample')
        owner_cleans = {r['source_id']: r for r in result['clean_rows']}
        require(len(owner_cleans) == len(result['clean_rows']) == result['sources'], 'Duplicate clean-codec owner')
        owner_counts = {}
        for row in owner_rows.values():
            owner_counts[row['source_id']] = owner_counts.get(row['source_id'], 0) + 1
        require(set(owner_counts) == set(owner_cleans) and set(owner_counts.values()) == {7},
                'Original baseline owner lacks whole source clusters')
        selected_sources = set(owner_counts) & set(source_counts)
        require(not selected_sources & seen_sources, 'Overlapping baseline source owners')
        seen_sources |= selected_sources
        for sample, meta in expected.items():
            if sample not in owner_rows:
                continue
            record = owner_rows[sample]
            require(sample not in rows and record['source_id'] == meta['source_id']
                    and record['official_split'] == 'train' and record['role'] == 'fgd-dev',
                    'Overlapping baseline ownership or source mismatch')
            require(record['attributes'] == meta['specifics'], 'Baseline labels changed')
            clean = owner_cleans[meta['source_id']]
            require(clean['official_split'] == 'train'
                    and clean['audio_hashes']['clean'] == record['clean_sha256'], 'Baseline clean identity mismatch')
            scores = clean['scores']['Cv']
            value = scores['visqol']['value']
            require(all(isinstance(v, (int,float)) and not isinstance(v,bool) and math.isfinite(v)
                        for v in [scores['ssim'],value]), 'Nonfinite inherited clean-codec score')
            converted = dict(source_id=meta['source_id'],official_split='train',
                clean_sha256=record['clean_sha256'],cv_sha256=clean['audio_hashes']['Cv'],
                scores={'Cv': {'ssim':float(scores['ssim']),'visqol':float(value)}},
                reused_sealed_reference=True,new_clean_metric_calls=0)
            if meta['source_id'] in cleans:
                require(cleans[meta['source_id']] == converted, 'Inconsistent clean-codec identity')
            cleans[meta['source_id']] = converted
            rows[sample] = record
    require(set(rows) == set(expected) and set(cleans) == set(source_counts), 'Missing original baseline support')
    require(len(bindings) == 1, 'Mixed baseline metric runtimes')
    return [cleans[s] for s in sorted(cleans)], next(iter(bindings))
