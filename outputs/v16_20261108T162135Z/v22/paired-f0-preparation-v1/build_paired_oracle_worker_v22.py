"""Extend the preserved v21 worker into a separately versioned paired template."""
from pathlib import Path
import subprocess

old = Path('outputs/v16_20261108T162135Z/v21/fgd-f0-preparation-v2/fgd_oracle_worker_v2.py')
assert subprocess.check_output(['git', 'show', 'HEAD:'+str(old)]) == old.read_bytes()
source = old.read_text()


def replace(before, after):
    global source
    assert source.count(before) == 1, before[:100]
    source = source.replace(before, after)


replace('"""Prospective F0 worker. Missing bindings fail before model load or GPU use."""',
        '"""Paired v22 F0 template; actual training remains gated by immutable bindings."""')
replace("'runtime_bootstrap', 'vae_weights', 'vae_config', 'execution_feasibility']",
        "'runtime_bootstrap', 'vae_weights', 'vae_config', 'execution_feasibility', 'matched_plans', 'source_hashes']")
replace("    if bootstrap['status'] != 'PASS_SYNTHETIC_CONTRACTS' or bootstrap['implementation_sha256'] != spec['implementation_sha256']:\n        raise RuntimeError('Pinned runtime contracts absent or stale')\n    from sonic_panel.fgd_budget import validate_f0_budget, validate_f0_devices, training_step_fits\n    budget = validate_f0_budget(feasibility, spec['execution'], spec['training'])",
    "    if (bootstrap['status'] != 'PASS_SYNTHETIC_PAIRED_F0_CONTRACTS'\n        or bootstrap['source_hashes'] != spec['source_hashes']):\n        raise RuntimeError('Pinned paired runtime contracts absent or stale')\n"
    "    for path, digest in spec['source_hashes'].items():\n        if sha256_file(path) != digest:\n            raise RuntimeError('Paired worker source changed')\n"
    "    from sonic_panel.fgd_budget import validate_f0_devices, training_step_fits\n"
    "    from sonic_panel.paired_decoder_training import validate_matched_plans\n"
    "    arm = spec['arm']\n    plans = pinned_json(spec['matched_plans'])\n    budget = validate_matched_plans(plans)[arm]\n"
    "    current = plans[arm]\n    if current['feasibility'] != feasibility or current['execution'] != spec['execution'] or current['training'] != spec['training']:\n        raise RuntimeError('Worker differs from the matched execution plan')\n"
    "    for field, key in [('train_manifest_sha256','train_manifest'), ('dev_manifest_sha256','dev_manifest'),\n                       ('select_manifest_sha256','select_manifest'), ('sigma_receipt_sha256','sigma_receipt'),\n                       ('vae_weights_sha256','vae_weights'), ('phase_r_analysis_sha256','phase_r_analysis')]:\n        if current[field] != spec[key]['sha256']:\n            raise RuntimeError('Matched provenance differs from worker: '+field)\n"
    "    if current['metric_binding'] != spec['metric_binding'] or spec['training']['target'] != 'C':\n        raise RuntimeError('Metric runtime or clean training target changed')")
replace('    from sonic_panel.fgd_training import RestorationLoss, condition_augmentation, perturbed_clean_latents',
    '    from sonic_panel.fgd_training import RestorationLoss\n'
    '    from sonic_panel.dft import DFTDecoder\n'
    '    from sonic_panel.paired_decoder_training import window_schedule, oracle_latents, fgd_condition, forward_arm')
replace("    generator = torch.Generator(device='cuda').manual_seed(config['seed'])\n    selection = np.random.default_rng(config['seed'])\n", '')
replace("    model = FGDDecoder(vae.decoder, PromptRouter(gate_table), width=config['adapter_width']).to('cuda').train()",
    "    # Reset initialization after loading the common frozen decoder.\n    torch.manual_seed(config['seed'])\n"
    "    if arm == 'FGD':\n        model = FGDDecoder(vae.decoder, PromptRouter(gate_table), width=config['adapter_width'])\n"
    "    else:\n        model = DFTDecoder(vae.decoder, width=config['adapter_width'], gate_groups=19)\n"
    "    model = model.to('cuda').train()\n"
    "    if sum(p.numel() for p in model.parameters() if p.requires_grad) != current['trainable_parameters']:\n        raise RuntimeError('Actual trainable capacity differs from matched plan')")
replace("    output = Path('fgd-f0')", "    output = Path(arm.lower()+'-f0')")
replace("        torch.save(dict(optimizer=optimizer.state_dict(), selection_rng=selection.bit_generator.state,\n                        cuda_generator=generator.get_state(), torch_rng=torch.get_rng_state(),",
    "        torch.save(dict(optimizer=optimizer.state_dict(), paired_rng='step-and-domain-sha256-v1',\n                        seed=config['seed'], arm=arm, torch_rng=torch.get_rng_state(),")
replace("            config_sha256=sha256_file(output/'config.json'), training_target='C', phase='F0-oracle')",
    "            config_sha256=sha256_file(output/'config.json'), training_target='C', phase='F0-oracle', arm=arm,\n            matched_plans_sha256=spec['matched_plans']['sha256'])")
replace("    record(dict(event='start', seed=config['seed'], hyperparameters=config, sigma=sigma,",
    "    record(dict(event='start', arm=arm, seed=config['seed'], hyperparameters=config, sigma=sigma,")
replace("            for _ in range(config['batch_size']):\n                sid = sources[int(selection.integers(len(sources)))]\n                row = groups[sid][int(selection.integers(7))]",
    "            scheduled = window_schedule(manifest['rows'], config['seed'], step, config['batch_size'], 645, config['latent_window'])\n"
    "            for window in scheduled:\n                row = actual[window['sample_id']]")
replace("                offset = int(selection.integers(latent.shape[-1]-config['latent_window']+1))", "                offset = window['offset']")
replace("            modes = torch.from_numpy(selection.choice(3, size=config['batch_size'], p=config['condition_probabilities'])).to('cuda')\n            conditioned = condition_augmentation(x, clean, modes, generator)\n            noisy_z = perturbed_clean_latents(z, sigma, generator)\n            optimizer.zero_grad(set_to_none=True)\n            prediction = model(noisy_z, conditioned, prompts, strength=1)",
    "            noisy_z = oracle_latents(z, sigma, config['seed'], step)\n"
    "            optimizer.zero_grad(set_to_none=True)\n"
    "            modes = None\n"
    "            if arm == 'FGD':\n                conditioned, modes = fgd_condition(x, clean, config['condition_probabilities'], config['seed'], step)\n"
    "                prediction = forward_arm(arm, model, noisy_z, condition=conditioned, prompts=prompts)\n"
    "            else:\n                prediction = forward_arm(arm, model, noisy_z)")
replace("            record(dict(event='step', step=step, seed=config['seed'], samples=sample_ids,\n                modes=modes.tolist(), loss=float(loss.detach()), losses={k:float(v.detach()) for k,v in parts.items()},",
    "            record(dict(event='step', arm=arm, step=step, seed=config['seed'], samples=sample_ids, windows=scheduled,\n"
    "                modes=None if modes is None else modes.tolist(), loss=float(loss.detach()), losses={k:float(v.detach()) for k,v in parts.items()},")
replace("        result = dict(status='TRAINED_PENDING_F0_DEV_GATE', steps=step, wall_seconds=time.monotonic()-start,",
    "        complete = step == config['max_steps'] and not Path('STOP').exists()\n"
    "        result = dict(status='TRAINED_PENDING_F0_DEV_GATE' if complete else 'INCOMPLETE_PRESERVE_CHECKPOINT',\n"
    "            arm=arm, fixed_steps_complete=complete, steps=step, wall_seconds=time.monotonic()-start,")
target = Path('.qa/v21/scripts/paired_oracle_worker_v22.py')
assert not target.exists(), 'Preserve previous worker evidence'
with target.open('x') as stream:
    stream.write(source)
subprocess.run(['python3', '-m', 'py_compile', str(target)], check=True)
print(str(target))
