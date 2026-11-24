"""Synthetic matched decoder memory/time profiling; no scientific training result."""
import gc
import json
from pathlib import Path
import time


def main(spec, session_started):
    from sonic_panel.fgd_contracts import pinned_json, sha256_file, require_codec_branch
    from stage_original_metadata_v22 import restore
    from train_ec_owner_v22 import unique_pin, check_runtime
    out = Path('f0-profile')
    out.mkdir(exist_ok=False)
    def write(name, value):
        with (out / name).open('x') as stream:
            json.dump(value, stream, indent=2, allow_nan=False)
            stream.write('\n')
    runtime = json.loads(Path('offline-bootstrap/result.json').read_text())
    check_runtime(runtime, spec['account'])
    assert not Path('STOP').exists()
    for name, digest in spec['source_hashes'].items():
        assert sha256_file(name) == digest, 'Changed profile source'
    ap, lp = spec['gate_archive'], spec['gate_members']
    archive = unique_pin('/kaggle/input', ap['name'], ap)
    listing = unique_pin('/kaggle/input', lp['name'], lp)
    stage = restore(archive, ap, listing, lp, Path.cwd())
    require_codec_branch(spec['phase_r_audit'], spec['phase_r_analysis'])
    models = {}
    for key, pin in spec['model_files'].items():
        path = unique_pin('/kaggle/input', pin['name'], pin)
        models[key] = dict(path=str(path), sha256=pin['sha256'])
    from sonic_panel.fgd import FGDDecoder, PromptRouter
    from sonic_panel.dft import DFTDecoder
    from sonic_panel.fgd_training import RestorationLoss
    from sonic_panel.paired_decoder_training import oracle_latents, fgd_condition, forward_arm
    import torch
    from diffusers import AutoencoderOobleck
    from safetensors.torch import load_file, save_file
    assert torch.cuda.is_available(), 'No CUDA allocation'
    devices = [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())]
    assert len(devices) in (1, 2) and all('T4' in name for name in devices)
    torch.set_num_threads(2)
    torch.backends.cudnn.benchmark = False
    config = spec['training']
    assert config['batch_size'] == 4 and config['latent_window'] == 64 and config['target'] == 'C'
    table = pinned_json(spec['gate_table'])
    prompt = sorted(table['clauses'])[0]
    write('intent.json', dict(status='SYNTHETIC_MATCHED_PROFILE_INTENT', spec=spec, runtime=runtime,
                             stage=stage, devices=devices, real_audio=False, metric_calls=0,
                             scientific_training_steps=0, synthetic_weights_usable_for_training=False))
    records = []
    try:
        for arm in ('FGD', 'DFT'):
            assert not Path('STOP').exists()
            assert time.monotonic() - session_started < spec['worker_deadline_seconds'] - 180
            torch.manual_seed(config['seed'])
            torch.cuda.manual_seed_all(config['seed'])
            tick = time.monotonic()
            vae = AutoencoderOobleck.from_config(pinned_json(models['vae_config'])).eval()
            vae.load_state_dict(load_file(models['vae_weights']['path']), strict=True)
            torch.manual_seed(config['seed'])
            model = (FGDDecoder(vae.decoder, PromptRouter(table), width=config['adapter_width'])
                     if arm == 'FGD' else DFTDecoder(vae.decoder, width=config['adapter_width'], gate_groups=19))
            model = model.to('cuda').train()
            params = [p for p in model.parameters() if p.requires_grad]
            assert sum(p.numel() for p in params) == 182099
            optimizer = torch.optim.AdamW(params, lr=config['learning_rate'], betas=tuple(config['betas']),
                                         weight_decay=config['weight_decay'])
            criterion = RestorationLoss(epsilon=config['loss_epsilon']).to('cuda')
            torch.cuda.synchronize()
            load_seconds = time.monotonic() - tick
            generator = torch.Generator(device='cpu').manual_seed(config['seed'])
            batch, window = config['batch_size'], config['latent_window']
            clean = (0.1 * torch.randn(batch, 2, window * 2048, generator=generator)).to('cuda')
            x = (0.1 * torch.randn(batch, 2, window * 2048, generator=generator)).to('cuda')
            latent = torch.randn(batch, 64, window, generator=generator).to('cuda')
            torch.cuda.reset_peak_memory_stats()
            times = []
            for step in range(1, 6):
                assert not Path('STOP').exists()
                assert time.monotonic() - session_started < spec['worker_deadline_seconds'] - 120
                torch.cuda.synchronize()
                tick = time.monotonic()
                noisy = oracle_latents(latent, spec['sigma'], config['seed'], step)
                optimizer.zero_grad(set_to_none=True)
                if arm == 'FGD':
                    condition, modes = fgd_condition(x, clean, config['condition_probabilities'], config['seed'], step)
                    prediction = forward_arm(arm, model, noisy, condition=condition, prompts=[prompt] * batch)
                else:
                    prediction = forward_arm(arm, model, noisy)
                loss, _ = criterion(prediction, clean)
                assert bool(torch.isfinite(loss)), 'Nonfinite synthetic loss'
                loss.backward()
                torch.nn.utils.clip_grad_norm_(params, config['gradient_clip'], error_if_nonfinite=True)
                optimizer.step()
                torch.cuda.synchronize()
                times.append(time.monotonic() - tick)
            tick = time.monotonic()
            state = {k: v.detach().cpu().contiguous() for k, v in model.adapter_state_dict().items()}
            save_file(state, out / (arm.lower() + '-synthetic-only.safetensors'))
            torch.save(dict(optimizer=optimizer.state_dict(), synthetic_only=True), out / (arm.lower() + '-synthetic-resume.pt'))
            checkpoint_seconds = time.monotonic() - tick
            record = dict(arm=arm, batch_size=batch, latent_window=window, synthetic_optimizer_steps=5,
                          step_seconds=times, load_seconds=load_seconds, checkpoint_seconds=checkpoint_seconds,
                          max_memory_allocated=torch.cuda.max_memory_allocated(),
                          max_memory_reserved=torch.cuda.max_memory_reserved(),
                          device_total_memory=torch.cuda.get_device_properties(0).total_memory,
                          synthetic_checkpoint_sha256=sha256_file(out / (arm.lower() + '-synthetic-only.safetensors')))
            records.append(record)
            write(arm.lower() + '.json', record)
            del model, vae, optimizer, criterion, params, state, clean, x, latent, noisy, prediction, loss
            if arm == 'FGD':
                del condition, modes
            gc.collect()
            torch.cuda.empty_cache()
        write('result.json', dict(status='PASS_SYNTHETIC_MATCHED_DEVICE_PROFILE', arms=records, devices=devices,
                                 setup_seconds=records[0]['load_seconds'], session_wall_seconds=time.monotonic() - session_started,
                                 source_hashes=spec['source_hashes'], runtime=runtime['runtime'],
                                 metric_calls=0, real_audio=False, scientific_training_steps=0,
                                 budget_rule='Charge this entire allocated session conservatively to each F0 arm; reconcile terminal ledger before training',
                                 requires_real_cache_io_profile=True))
    except BaseException as exc:
        write('failure.json', dict(status='PARKED_PROFILE_NO_SCIENTIFIC_RESULT', error_type=type(exc).__name__,
                                  arms_completed=[r['arm'] for r in records],
                                  elapsed_seconds=time.monotonic() - session_started, real_audio=False, metric_calls=0))
        raise
