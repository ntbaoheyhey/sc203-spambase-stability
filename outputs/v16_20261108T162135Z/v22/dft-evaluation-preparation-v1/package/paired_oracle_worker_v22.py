"""Paired v22 F0 template; actual training remains gated by immutable bindings."""
from pathlib import Path
import json
import math
import time


def main(spec, session_started_monotonic=None):
    from sonic_panel.fgd_contracts import pinned_json, require_codec_branch, sha256_file
    required = ['phase_r_audit', 'phase_r_analysis', 'sigma_receipt', 'train_cache',
                'runtime_bootstrap', 'vae_weights', 'vae_config', 'execution_feasibility', 'matched_plans', 'source_hashes']
    if any(not spec.get(name) for name in required):
        raise RuntimeError('F0 remains gated: prerequisite bindings must be committed in a new immutable launch bundle')
    if Path('STOP').exists():
        raise RuntimeError('Root STOP')
    require_codec_branch(spec['phase_r_audit'], spec['phase_r_analysis'])
    sigma_receipt = pinned_json(spec['sigma_receipt'])
    feasibility = pinned_json(spec['execution_feasibility'])
    bootstrap = pinned_json(spec['runtime_bootstrap'])
    cache = pinned_json(spec['train_cache'])
    manifest = pinned_json(spec['train_manifest'])
    gate_table = pinned_json(spec['gate_table'])
    if (bootstrap['status'] != 'PASS_SYNTHETIC_PAIRED_F0_CONTRACTS'
        or bootstrap['source_hashes'] != spec['source_hashes']):
        raise RuntimeError('Pinned paired runtime contracts absent or stale')
    for path, digest in spec['source_hashes'].items():
        if sha256_file(path) != digest:
            raise RuntimeError('Paired worker source changed')
    from sonic_panel.fgd_budget import validate_f0_devices, training_step_fits
    from sonic_panel.paired_decoder_training import validate_matched_plans
    arm = spec['arm']
    plans = pinned_json(spec['matched_plans'])
    budget = validate_matched_plans(plans)[arm]
    current = plans[arm]
    if current['feasibility'] != feasibility or current['execution'] != spec['execution'] or current['training'] != spec['training']:
        raise RuntimeError('Worker differs from the matched execution plan')
    for field, key in [('train_manifest_sha256','train_manifest'), ('dev_manifest_sha256','dev_manifest'),
                       ('select_manifest_sha256','select_manifest'), ('sigma_receipt_sha256','sigma_receipt'),
                       ('vae_weights_sha256','vae_weights'), ('phase_r_analysis_sha256','phase_r_analysis')]:
        if current[field] != spec[key]['sha256']:
            raise RuntimeError('Matched provenance differs from worker: '+field)
    if current['metric_binding'] != spec['metric_binding'] or spec['training']['target'] != 'C':
        raise RuntimeError('Metric runtime or clean training target changed')
    if (not isinstance(session_started_monotonic, (int, float))
        or isinstance(session_started_monotonic, bool)
        or not math.isfinite(session_started_monotonic)
        or not 0 <= time.monotonic()-session_started_monotonic <= budget['setup_seconds_bound']):
        raise RuntimeError('Bind a pre-bootstrap session clock and a measured setup envelope')
    if (sigma_receipt['status'] != 'VERIFIED_TRAIN_LATENT_RMS'
        or sigma_receipt['source_analysis_sha256'] != spec['phase_r_analysis']['sha256']):
        raise RuntimeError('Sigma must come from the audited train latent evidence')
    sigma = float(sigma_receipt['sigma'])
    if not math.isfinite(sigma) or sigma < 0:
        raise ValueError('Invalid sigma')
    if (cache['status'] != 'VERIFIED_TRAIN_AUDIO_AND_EC'
        or cache['manifest_sha256'] != spec['train_manifest']['sha256']
        or manifest['role'] != 'fgd-train' or manifest['sources'] != 570):
        raise RuntimeError('Train-only verified audio/latent cache required')
    expected = {row['id']: row for row in manifest['rows']}
    actual = {row['id']: row for row in cache['rows']}
    if len(actual) != len(cache['rows']) or set(actual) != set(expected):
        raise RuntimeError('Training cache support differs from committed manifest')
    for sample_id, row in actual.items():
        meta = expected[sample_id]
        if row['source_id'] != meta['source_id'] or meta['official_split'] != 'train' or row['role'] != 'fgd-train':
            raise RuntimeError('Training cache source/split mismatch')
        for key in ['X', 'C', 'EC', 'first_seen_X', 'first_seen_C', 'stored_shard_receipt']:
            pin = row[key]
            if sha256_file(pin['path']) != pin['sha256']:
                raise RuntimeError('Training asset/receipt hash mismatch')
        receipt = pinned_json(row['stored_shard_receipt'])
        if receipt['status'] != 'VERIFIED_LFS_BYTES' or receipt['expected_manifest_sha256'] != spec['lfs_manifest']['sha256']:
            raise RuntimeError('Training audio lacks the pinned stored-shard provenance')
    for name in ['vae_weights', 'vae_config']:
        if sha256_file(spec[name]['path']) != spec[name]['sha256']:
            raise RuntimeError('Frozen model pin mismatch')

    # Every guard above precedes any GPU allocation.
    import collections
    import hashlib
    import random
    import numpy as np
    import soundfile as sf
    import torch
    from diffusers import AutoencoderOobleck
    from safetensors.torch import load_file, save_file
    from sonic_panel.fgd import FGDDecoder, PromptRouter
    from sonic_panel.fgd_training import RestorationLoss
    from sonic_panel.dft import DFTDecoder
    from sonic_panel.paired_decoder_training import window_schedule, oracle_latents, fgd_condition, forward_arm
    from sonic_panel.fgd_contracts import decoded_audio_digest

    config = spec['training']
    if not torch.cuda.is_available():
        raise RuntimeError('Profiled T4 allocation absent')
    allocation = validate_f0_devices(budget, [torch.cuda.get_device_name(i)
        for i in range(torch.cuda.device_count())])
    random.seed(config['seed'])
    np.random.seed(config['seed'])
    torch.manual_seed(config['seed'])
    torch.cuda.manual_seed_all(config['seed'])
    torch.backends.cudnn.benchmark = False
    vae = AutoencoderOobleck.from_config(pinned_json(spec['vae_config'])).eval()
    vae.load_state_dict(load_file(spec['vae_weights']['path']), strict=True)
    # Reset initialization after loading the common frozen decoder.
    torch.manual_seed(config['seed'])
    if arm == 'FGD':
        model = FGDDecoder(vae.decoder, PromptRouter(gate_table), width=config['adapter_width'])
    else:
        model = DFTDecoder(vae.decoder, width=config['adapter_width'], gate_groups=19)
    model = model.to('cuda').train()
    if sum(p.numel() for p in model.parameters() if p.requires_grad) != current['trainable_parameters']:
        raise RuntimeError('Actual trainable capacity differs from matched plan')
    optimizer = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad],
        lr=config['learning_rate'], betas=tuple(config['betas']), weight_decay=config['weight_decay'])
    criterion = RestorationLoss(epsilon=config['loss_epsilon']).to('cuda')
    groups = collections.defaultdict(list)
    for row in cache['rows']:
        groups[row['source_id']].append(row)
    sources = sorted(groups)
    if any(len(group) != 7 for group in groups.values()):
        raise ValueError('Training source clusters must retain all seven variants')
    output = Path(arm.lower()+'-f0')
    output.mkdir(exist_ok=False)
    (output/'config.json').write_text(json.dumps(spec, indent=2)+'\n')
    log = (output/'runs.jsonl').open('x')
    start = last_checkpoint = time.monotonic()
    if start-session_started_monotonic > budget['setup_seconds_bound']:
        raise RuntimeError('Actual setup exceeded the profiled full-session envelope')
    frames = config['latent_window'] * 2048
    latest = None

    def record(value):
        log.write(json.dumps(value, allow_nan=False)+'\n')
        log.flush()

    def save_checkpoint(step, elapsed):
        folder = output/f'checkpoint-{step:06d}'
        folder.mkdir(exist_ok=False)
        state = {k: v.detach().cpu().contiguous() for k,v in model.adapter_state_dict().items()}
        save_file(state, folder/'adapter.safetensors')
        torch.save(dict(optimizer=optimizer.state_dict(), paired_rng='step-and-domain-sha256-v1',
                        seed=config['seed'], arm=arm, torch_rng=torch.get_rng_state(),
                        cuda_rng=torch.cuda.get_rng_state_all(), step=step, elapsed_seconds=elapsed), folder/'resume.pt')
        receipt = dict(step=step, elapsed_seconds=elapsed,
            adapter_sha256=sha256_file(folder/'adapter.safetensors'), resume_sha256=sha256_file(folder/'resume.pt'),
            config_sha256=sha256_file(output/'config.json'), training_target='C', phase='F0-oracle', arm=arm,
            matched_plans_sha256=spec['matched_plans']['sha256'])
        (folder/'receipt.json').write_text(json.dumps(receipt, indent=2)+'\n')
        record(dict(event='checkpoint', **receipt))
        return folder

    record(dict(event='start', arm=arm, seed=config['seed'], hyperparameters=config, sigma=sigma,
                phase_r_analysis_sha256=spec['phase_r_analysis']['sha256'], t4_count=allocation,
                conservative_budget=budget, setup_seconds=start-session_started_monotonic))
    step = 0
    try:
        for step in range(1, config['max_steps']+1):
            if (not training_step_fits(budget, time.monotonic()-session_started_monotonic,
                    time.monotonic()-start) or Path('STOP').exists()):
                step -= 1
                break
            batch_x, batch_c, batch_z, prompts, sample_ids = [], [], [], [], []
            scheduled = window_schedule(manifest['rows'], config['seed'], step, config['batch_size'], 645, config['latent_window'])
            for window in scheduled:
                row = actual[window['sample_id']]
                loaded = {}
                for key in ['X', 'C']:
                    pin = row[key]
                    if sha256_file(pin['path']) != pin['sha256']:
                        raise RuntimeError('Training audio changed on reuse')
                    wave, rate = sf.read(pin['path'], dtype='float32', always_2d=True)
                    if decoded_audio_digest(wave, rate) != pinned_json(row['first_seen_'+key])['decoded']:
                        raise RuntimeError('Decoded audio differs from first-seen identity')
                    loaded[key] = wave.T
                pin = row['EC']
                if sha256_file(pin['path']) != pin['sha256']:
                    raise RuntimeError('Clean latent changed on reuse')
                latent = np.load(pin['path'], allow_pickle=False)
                if latent.ndim == 3 and latent.shape[0] == 1:
                    latent = latent[0]
                if latent.shape != (64, 645) or loaded['X'].shape != loaded['C'].shape or loaded['X'].shape[1] < 645*2048:
                    raise RuntimeError('Pinned 30-second latent/audio alignment mismatch')
                offset = window['offset']
                batch_z.append(latent[:, offset:offset+config['latent_window']].astype('float32'))
                for key, batch in [('X', batch_x), ('C', batch_c)]:
                    batch.append(loaded[key][:, offset*2048:offset*2048+frames])
                prompts.append(expected[row['id']]['prompt'])
                sample_ids.append(row['id'])
            x, clean, z = [torch.from_numpy(np.stack(batch)).to('cuda') for batch in [batch_x, batch_c, batch_z]]
            noisy_z = oracle_latents(z, sigma, config['seed'], step)
            optimizer.zero_grad(set_to_none=True)
            modes = None
            if arm == 'FGD':
                conditioned, modes = fgd_condition(x, clean, config['condition_probabilities'], config['seed'], step)
                prediction = forward_arm(arm, model, noisy_z, condition=conditioned, prompts=prompts)
            else:
                prediction = forward_arm(arm, model, noisy_z)
            loss, parts = criterion(prediction, clean)
            if not torch.isfinite(loss):
                raise RuntimeError('Nonfinite F0 training loss')
            loss.backward()
            norm = torch.nn.utils.clip_grad_norm_([p for p in model.parameters() if p.requires_grad],
                                                  config['gradient_clip'], error_if_nonfinite=True)
            optimizer.step()
            elapsed = time.monotonic()-start
            record(dict(event='step', arm=arm, step=step, seed=config['seed'], samples=sample_ids, windows=scheduled,
                modes=None if modes is None else modes.tolist(), loss=float(loss.detach()), losses={k:float(v.detach()) for k,v in parts.items()},
                gradient_norm=float(norm), wall_seconds=elapsed, learning_rate=optimizer.param_groups[0]['lr']))
            if time.monotonic()-last_checkpoint >= config['checkpoint_seconds']:
                latest = save_checkpoint(step, elapsed)
                last_checkpoint = time.monotonic()
        if latest is None or latest.name != f'checkpoint-{step:06d}':
            latest = save_checkpoint(step, time.monotonic()-start)
        complete = step == config['max_steps'] and not Path('STOP').exists()
        result = dict(status='TRAINED_PENDING_F0_DEV_GATE' if complete else 'INCOMPLETE_PRESERVE_CHECKPOINT',
            arm=arm, fixed_steps_complete=complete, steps=step, wall_seconds=time.monotonic()-start,
            checkpoint=str(latest), fresh_test_scored=False, metric_calls=0, t4_count=allocation,
            session_wall_seconds=time.monotonic()-session_started_monotonic,
            conservative_budget=budget, accounting_basis='allocated devices; reconcile final remote session log',
            training_target='C', root_stop_observed=Path('STOP').exists())
        (output/'result.json').write_text(json.dumps(result, indent=2)+'\n')
    finally:
        log.close()
