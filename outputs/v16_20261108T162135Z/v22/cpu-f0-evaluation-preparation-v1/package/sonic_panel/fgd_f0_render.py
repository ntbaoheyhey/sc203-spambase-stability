"""Gated F0 CPU rendering preparation; no metric, download, or launch API."""
from collections import Counter
import json
from pathlib import Path
import time

import numpy as np

from sonic_panel.fgd_contracts import pinned_json, sha256_file
from sonic_panel.fgd_f0_assets import verify_f0_mounted_assets, load_f0_sample
from sonic_panel.fgd_f0_evaluation import render_fixed_arms, array_sha256
from sonic_panel.fgd_f0_gates import ARMS


def require(condition, message):
    if not condition:
        raise ValueError(message)


def write_json(path, value):
    with Path(path).open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write('\n')


def safe_name(value):
    require(isinstance(value, str) and value not in ('', '.', '..')
            and Path(value).name == value and '/' not in value and '\\' not in value,
            'Unsafe source/sample identity')
    return value


def verify_cpu_render_execution(spec):
    """Check a separately profiled CPU plan before any audio/model access."""
    needed = ('execution_feasibility', 'runtime_bootstrap', 'training_config',
              'vae_weights', 'vae_config', 'gate_table', 'source_hashes')
    require(all(spec.get(name) for name in needed), 'F0 render remains gated: execution bindings missing')
    require(not Path('STOP').exists(), 'Root STOP')
    feasibility, bootstrap, config = [pinned_json(spec[name]) for name in
        ('execution_feasibility', 'runtime_bootstrap', 'training_config')]
    execution = spec.get('execution', {})
    require(execution.get('device') == 'cpu' and execution.get('gpu') is False
            and execution.get('t4_count') == 0, 'This renderer supports a profiled CPU allocation only')
    require(feasibility['status'] == 'PASS_CPU_F0_RENDER'
            and feasibility['device'] == 'cpu' and feasibility['t4_count'] == 0
            and feasibility['samples'] == len(spec['rows']), 'CPU feasibility support mismatch')
    for name in ('session_limit_seconds', 'projected_session_seconds', 'finalization_seconds_bound',
                 'setup_seconds_bound', 'sample_seconds_bound'):
        value = feasibility[name]
        require(type(value) in (int, float) and np.isfinite(value) and value > 0,
                'Finite positive CPU feasibility envelope required')
    require(feasibility['projected_session_seconds'] + feasibility['finalization_seconds_bound']
            <= feasibility['session_limit_seconds'] <= 43200,
            'Complete CPU rendering does not fit the session')
    require(feasibility['setup_seconds_bound'] + len(spec['rows']) * feasibility['sample_seconds_bound']
            <= feasibility['projected_session_seconds'], 'CPU sample bounds exceed projected session')
    require(execution.get('remote_timeout_seconds') == feasibility['session_limit_seconds'],
            'CPU hard timeout differs from the committed plan')
    require(bootstrap['status'] == 'PASS_SYNTHETIC_F0_RENDER_CONTRACTS'
            and bootstrap['source_hashes'] == spec['source_hashes'], 'CPU runtime contracts absent or stale')
    for path, digest in spec['source_hashes'].items():
        require(sha256_file(path) == digest, 'Render implementation bytes changed')
    for name in ('vae_weights', 'vae_config', 'gate_table'):
        require(config[name]['sha256'] == spec[name]['sha256']
                and sha256_file(spec[name]['path']) == spec[name]['sha256'],
                'Render and training frozen model/gate pins differ')
    require(config['implementation_sha256'] == spec['source_hashes'].get('sonic_panel/fgd.py'),
            'Adapter architecture differs from training')
    return feasibility, config


def install_adapter(model, state):
    """Reject partial, nonfinite or base-overwriting checkpoints before loading."""
    import torch
    expected = model.adapter_state_dict()
    require(set(state) == set(expected) and not any(key.startswith('decoder.') for key in state),
            'Adapter checkpoint must contain exactly the trainable keys')
    for key, value in state.items():
        require(isinstance(value, torch.Tensor) and value.shape == expected[key].shape
                and value.dtype == expected[key].dtype == torch.float32
                and torch.isfinite(value).all().item(), 'Invalid adapter tensor: '+key)
    result = model.load_state_dict(state, strict=False)
    require(not result.unexpected_keys and set(result.missing_keys) ==
            {key for key in model.state_dict() if key.startswith('decoder.')},
            'Frozen decoder checkpoint boundary changed')


def load_cpu_model(spec, config):
    import torch
    from diffusers import AutoencoderOobleck
    from safetensors.torch import load_file
    from sonic_panel.fgd import FGDDecoder, PromptRouter
    # Recheck before use, including the adapter already verified by the causal binding.
    for name in ('vae_weights', 'vae_config', 'gate_table', 'checkpoint'):
        require(sha256_file(spec[name]['path']) == spec[name]['sha256'], 'Model bytes changed on use')
    vae = AutoencoderOobleck.from_config(pinned_json(spec['vae_config'])).to('cpu').eval()
    vae.load_state_dict(load_file(spec['vae_weights']['path'], device='cpu'), strict=True)
    model = FGDDecoder(vae.decoder, PromptRouter(pinned_json(spec['gate_table'])),
                       width=config['training']['adapter_width']).to(device='cpu', dtype=torch.float32)
    install_adapter(model, load_file(spec['checkpoint']['path'], device='cpu'))
    return model.eval()


def render_partition(spec, verified, model, output, feasibility, session_started):
    """Persist one intent before each render; never replay a partial directory."""
    import soundfile as sf
    require(not Path('STOP').exists(), 'Root STOP')
    selected = {row['id']: row for row in spec['rows']}
    require(len(selected) == len(spec['rows']) and set(selected) == set(verified['samples']),
            'Render source ownership differs from verified mounts')
    counts = Counter(row['source_id'] for row in selected.values())
    require(counts and set(counts.values()) == {7}, 'Whole seven-variant source clusters required')
    for row in selected.values():
        safe_name(row['id']); safe_name(row['source_id'])
        require(row['role'] == 'fgd-dev' and row['official_split'] == 'train', 'Official train dev only')
    output = Path(output)
    output.mkdir(exist_ok=False)
    write_json(output/'run-lock.json', dict(spec=spec, metric_binding=verified['metric_binding'],
        execution_device='cpu', t4_count=0, metric_calls=0, clean_latents_regenerated=0))
    sigma = pinned_json(spec['sigma_receipt'])['sigma']
    records, clean_hashes = [], {}
    try:
        for sample, meta in sorted(selected.items()):
            require(not Path('STOP').exists(), 'Root STOP')
            require(time.monotonic() - session_started < feasibility['projected_session_seconds'],
                    'CPU render envelope exhausted; preserve partial evidence')
            require(time.monotonic() - session_started + feasibility['sample_seconds_bound']
                    + feasibility['finalization_seconds_bound'] <= feasibility['session_limit_seconds'],
                    'CPU sample and finalization do not fit remaining session')
            original = verified['samples'][sample]
            require(original['metadata'] == meta, 'Mounted sample metadata changed')
            ec, x, c = load_f0_sample(original)
            folder = output/safe_name(sample)
            folder.mkdir(exist_ok=False)
            write_json(folder/'render-intent.json', dict(sample_id=sample, source_id=meta['source_id'],
                checkpoint_sha256=spec['checkpoint']['sha256'],
                evaluation_spec_sha256=spec['evaluation_spec']['sha256'],
                audio_receipt_sha256=original['audio_receipt']['sha256'],
                latent_sha256=original['clean_latent']['sha256'], prompt=meta['prompt'],
                arms=list(ARMS), metric_calls=0))
            rendered, pairing = render_fixed_arms(model, ec, x, c, sample, meta['prompt'], sigma, 'cpu')
            require(set(rendered) == set(ARMS), 'Missing/extra F0 arm')
            require(pairing['sample_id'] == sample and pairing['prompt'] == meta['prompt'],
                    'Render pairing identity differs')
            reference = folder/'C.wav'
            with reference.open('xb') as stream:
                sf.write(stream, c[0].T, 44100, format='WAV', subtype='PCM_16')
            clean_hash = sha256_file(reference)
            require(clean_hash == original['clean_reference']['clean_sha256'],
                    'Render reference differs from inherited Cv score')
            source = meta['source_id']
            require(source not in clean_hashes or clean_hashes[source] == clean_hash,
                    'Clean reference changes across source variants')
            clean_hashes[source] = clean_hash
            waves = {}
            for arm in ARMS:
                wave = rendered[arm]
                require(wave.shape == c.shape and wave.dtype == np.float32 and np.isfinite(wave).all(),
                        'Invalid rendered audio')
                require(array_sha256(wave) == pairing['rendered_hashes'][arm], 'Rendered array digest differs')
                path = folder/(arm+'.wav')
                with path.open('xb') as stream:
                    sf.write(stream, np.clip(wave[0].T, -1, 1), 44100, format='WAV', subtype='PCM_16')
                waves[arm] = dict(path=str(path.relative_to(output)), sha256=sha256_file(path),
                    pre_export_array_sha256=pairing['rendered_hashes'][arm],
                    clipped_samples=int(np.count_nonzero(np.abs(wave) > 1)),
                    subtype='PCM_16', sample_rate=44100)
            record = dict(sample_id=sample, source_id=source, role='fgd-dev', official_split='train',
                attributes=meta['specifics'], prompt=meta['prompt'], pairing=pairing,
                waves=waves, clean_sha256=clean_hash, clean_path=str(reference.relative_to(output)),
                metric_calls=0, clean_latents_regenerated=0, clean_codec_generation_calls=0)
            write_json(folder/'result.json', record)
            records.append(record)
        result = dict(status='COMPLETE_F0_ORACLE_RENDER_PENDING_SCORE', rows=records,
            samples=len(records), sources=len(counts), clean_rows=verified['inherited_clean_rows'],
            manifest_sha256=spec['manifest']['sha256'], checkpoint_sha256=spec['checkpoint']['sha256'],
            evaluation_spec_sha256=spec['evaluation_spec']['sha256'],
            sigma_receipt_sha256=spec['sigma_receipt']['sha256'],
            phase_r_analysis_sha256=spec['phase_r_analysis']['sha256'],
            metric_binding=verified['metric_binding'], official_split='train', role='fgd-dev',
            selection=False, fresh_test_accessed=False, metric_calls=0, training_steps=0,
            gpu_hours=0, model_calls=sum(row['pairing']['model_calls'] for row in records),
            clean_latents_regenerated=0, clean_codec_generation_calls=0)
        write_json(output/'result.json', result)
        return result
    except Exception as exc:
        write_json(output/'failure.json', dict(status='PARTIAL_RENDER_PRESERVED_NO_REPLAY',
            error_type=type(exc).__name__, completed_samples=len(records), metric_calls=0))
        raise


def main(spec, input_root='/kaggle/input', output='fgd-f0-rendered', session_started=None):
    # Scientific gate precedes mount reads; execution checks precede model load.
    feasibility, config = verify_cpu_render_execution(spec)
    require(type(session_started) in (int, float) and np.isfinite(session_started)
            and 0 <= time.monotonic() - session_started <= feasibility['setup_seconds_bound'],
            'Bind the pre-bootstrap CPU session clock')
    start = session_started
    verified = verify_f0_mounted_assets(spec, input_root)
    require(not Path(output).exists(), 'Existing render evidence must not be replayed')
    require(time.monotonic() - start < feasibility['projected_session_seconds'], 'CPU setup exhausted envelope')
    model = load_cpu_model(spec, config)
    return render_partition(spec, verified, model, output, feasibility, start)
