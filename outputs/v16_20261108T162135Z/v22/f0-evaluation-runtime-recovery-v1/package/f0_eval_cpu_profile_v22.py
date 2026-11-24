"""Full-length synthetic CPU render timing; no scientific audio or metrics."""
import gc
import json
from pathlib import Path
import resource
import time


def main(spec, session_started):
    from sonic_panel.fgd_contracts import pinned_json, require_codec_branch, sha256_file
    from stage_original_metadata_v22 import restore
    from train_ec_owner_v22 import unique_pin, check_runtime
    out = Path('f0-eval-cpu-profile')
    out.mkdir(exist_ok=False)

    def write(name, value):
        with (out / name).open('x') as stream:
            json.dump(value, stream, indent=2, allow_nan=False)
            stream.write('\n')

    def headroom():
        if Path('STOP').exists() or time.monotonic() - session_started >= spec['worker_deadline_seconds']:
            raise RuntimeError('STOP or bounded CPU profile deadline')

    headroom()
    for name, digest in spec['source_hashes'].items():
        if sha256_file(name) != digest:
            raise ValueError('Synthetic CPU profile source changed')
    runtime = json.loads(Path('offline-bootstrap/result.json').read_text())
    check_runtime(runtime, spec['account'])
    ap, lp = spec['gate_archive'], spec['gate_members']
    staging = restore(unique_pin('/kaggle/input', ap['name'], ap), ap,
        unique_pin('/kaggle/input', lp['name'], lp), lp, Path.cwd())
    require_codec_branch(spec['phase_r_audit'], spec['phase_r_analysis'])
    models = {key: dict(path=str(unique_pin('/kaggle/input', pin['name'], pin)), sha256=pin['sha256'])
              for key, pin in spec['model_files'].items()}
    import numpy as np
    import torch
    from diffusers import AutoencoderOobleck
    from safetensors.torch import load_file
    from sonic_panel.fgd import FGDDecoder, PromptRouter
    from sonic_panel.dft import DFTDecoder
    from sonic_panel.fgd_f0_evaluation import render_fixed_arms
    from sonic_panel.dft_f0 import render_latent_only
    if torch.cuda.is_available():
        raise RuntimeError('CPU-only profile requires zero allocated GPU')
    torch.set_num_threads(2)
    torch.backends.cudnn.benchmark = False
    table = pinned_json(spec['gate_table'])
    prompt = sorted(table['clauses'])[0]
    seed = spec['training']['seed']
    rng = np.random.default_rng(seed)
    # Match the existing 30-second renderer's full latent/waveform shapes.
    latent = rng.standard_normal((1, 64, 645)).astype(np.float32)
    clean = (0.1 * rng.standard_normal((1, 2, 645 * 2048))).astype(np.float32)
    degraded = (0.1 * rng.standard_normal(clean.shape)).astype(np.float32)
    write('intent.json', dict(status='SYNTHETIC_FULL_LENGTH_CPU_PROFILE_INTENT', spec=spec,
        runtime=runtime, staging=staging, latent_shape=list(latent.shape), waveform_shape=list(clean.shape),
        scientific_training_steps=0, real_audio=False, metric_calls=0, gpu_hours=0))
    records = []
    try:
        for arm in ('FGD', 'DFT'):
            headroom()
            torch.manual_seed(seed)
            tick = time.monotonic()
            vae = AutoencoderOobleck.from_config(pinned_json(models['vae_config'])).eval()
            vae.load_state_dict(load_file(models['vae_weights']['path']), strict=True)
            torch.manual_seed(seed)
            model = (FGDDecoder(vae.decoder, PromptRouter(table), width=spec['training']['adapter_width'])
                if arm == 'FGD' else DFTDecoder(vae.decoder, width=spec['training']['adapter_width'], gate_groups=19))
            model = model.to(device='cpu', dtype=torch.float32).eval()
            if sum(p.numel() for p in model.parameters() if p.requires_grad) != 182099:
                raise ValueError('Matched adapter capacity changed')
            load_seconds = time.monotonic() - tick
            tick = time.monotonic()
            if arm == 'FGD':
                rendered, pairing = render_fixed_arms(model, latent, degraded, clean,
                    'synthetic-cpu-profile', prompt, spec['sigma'], 'cpu')
                shapes = {key: list(value.shape) for key, value in rendered.items()}
            else:
                rendered, pairing = render_latent_only(model, latent, 'synthetic-cpu-profile', spec['sigma'], 'cpu')
                shapes = dict(dft=list(rendered.shape))
            seconds = time.monotonic() - tick
            if not pairing['w0_bit_exact'] or any(shape != list(clean.shape) for shape in shapes.values()):
                raise ValueError('Full-length synthetic renderer shape or exact-off contract failed')
            row = dict(arm=arm, seconds=seconds, load_seconds=load_seconds, shapes=shapes,
                model_calls=pairing['model_calls'], pairing=pairing,
                peak_process_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                cpu_threads=torch.get_num_threads(), real_audio=False, optimizer_steps=0)
            records.append(row)
            write(arm.lower() + '.json', row)
            print(json.dumps(dict(event='synthetic_cpu_render_profile', arm=arm, seconds=seconds)), flush=True)
            del model, vae, rendered
            gc.collect()
        write('result.json', dict(status='PASS_SYNTHETIC_FULL_LENGTH_CPU_RENDER_PROFILE', arms=records,
            runtime=runtime['runtime'], source_hashes=spec['source_hashes'],
            session_wall_seconds=time.monotonic() - session_started,
            real_audio=False, training_steps=0, metric_calls=0, gpu_hours=0,
            synthetic_weights_saved=False, scientific_gate_result=None,
            limitation='Synthetic decoder compute only; real mounted input/setup and scoring bounds remain separate prerequisites.'))
    except BaseException as error:
        write('failure.json', dict(status='PARKED_SYNTHETIC_CPU_PROFILE', error_type=type(error).__name__,
            arms_completed=[row['arm'] for row in records], real_audio=False, metric_calls=0, gpu_hours=0))
        raise
