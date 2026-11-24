"""Independent DFT CPU render/score entry points using original dev evidence.

Every execution requires its own immutable causal, final-checkpoint, runtime
and session bindings. This module has no submission or download interface.
"""
from collections import Counter
import json
from pathlib import Path
import time

import numpy as np

from sonic_panel.dft_f0 import BINDINGS, CONTRACT, render_latent_only, verify_bindings
from sonic_panel.fgd_contracts import pinned_json, sha256_file
from sonic_panel.fgd_f0_assets import contained, locate, load_f0_reference, verify_f0_mounted_assets
from sonic_panel.fgd_f0_evaluation import NOISE_RECIPE, array_sha256
from sonic_panel.fgd_f0_gates import finite, require
from sonic_panel.fgd_f0_render import install_adapter, safe_name, write_json
from sonic_panel.fgd_f0_scoring import import_verified_cache, verified_cache_root, verify_collection


def binding_values(spec, verified):
    return {key: verified['metric_binding'] if key == 'metric_binding'
            else spec[key.removesuffix('_sha256')]['sha256'] for key in BINDINGS}


def verify_execution(spec, kind):
    require(kind in ('RENDER', 'SCORING'), 'Invalid DFT operation')
    require(not Path('STOP').exists(), 'Root STOP')
    require(all(spec.get(k) for k in ('execution_feasibility', 'runtime_bootstrap', 'source_hashes')),
            'DFT execution remains gated: runtime/session bindings missing')
    feasibility, bootstrap = map(pinned_json, (spec['execution_feasibility'], spec['runtime_bootstrap']))
    require(bootstrap['status'] == 'PASS_SYNTHETIC_DFT_RENDER_SCORE_CONTRACTS'
            and bootstrap['source_hashes'] == spec['source_hashes'], 'DFT runtime absent or stale')
    for path, digest in spec['source_hashes'].items():
        require(sha256_file(path) == digest, 'DFT execution source changed')
    execution = spec.get('execution', {})
    require(execution.get('device') == 'cpu' and execution.get('gpu') is False
            and execution.get('t4_count') == 0, 'DFT evaluation requires a profiled CPU allocation')
    require(feasibility['status'] == 'PASS_CPU_DFT_F0_'+kind
            and feasibility['samples'] == len(spec['rows'])
            and feasibility['device'] == 'cpu' and feasibility['t4_count'] == 0,
            'DFT session profile support differs')
    for key in ('session_limit_seconds', 'projected_session_seconds', 'setup_seconds_bound',
                'sample_seconds_bound', 'finalization_seconds_bound'):
        require(finite(feasibility[key]) > 0, 'Positive measured CPU bounds required')
    require(feasibility['setup_seconds_bound']+len(spec['rows'])*feasibility['sample_seconds_bound']
            <= feasibility['projected_session_seconds'], 'Sample bounds exceed session projection')
    require(feasibility['projected_session_seconds']+feasibility['finalization_seconds_bound']
            <= feasibility['session_limit_seconds'] <= 43200
            and execution.get('remote_timeout_seconds') == feasibility['session_limit_seconds'],
            'Complete DFT evaluation does not fit the bound session')
    return feasibility


def check_clock(started, feasibility, *, setup=False):
    require(type(started) in (int, float) and np.isfinite(started), 'Pre-bootstrap session clock required')
    elapsed = time.monotonic()-started
    require(elapsed >= 0 and elapsed < feasibility['projected_session_seconds'], 'DFT CPU envelope exhausted')
    if setup:
        require(elapsed <= feasibility['setup_seconds_bound'], 'DFT setup exceeded measured bound')
    else:
        require(elapsed+feasibility['sample_seconds_bound']+feasibility['finalization_seconds_bound']
                <= feasibility['session_limit_seconds'], 'Next sample cannot finish in this session')
    require(not Path('STOP').exists(), 'Root STOP')


def load_model(spec):
    require(all(spec.get(k) for k in ('vae_weights', 'vae_config', 'training_config', 'checkpoint')),
            'DFT frozen-model bindings missing')
    config = pinned_json(spec['training_config'])
    require(config['arm'] == 'DFT' and config['implementation_sha256'] ==
            spec['source_hashes'].get('sonic_panel/dft.py'), 'DFT architecture differs from training')
    for key in ('vae_weights', 'vae_config'):
        require(config[key]['sha256'] == spec[key]['sha256'], 'Frozen model differs from training')
    for key in ('vae_weights', 'vae_config', 'checkpoint'):
        require(sha256_file(spec[key]['path']) == spec[key]['sha256'], 'Model changed before load')
    import torch
    from diffusers import AutoencoderOobleck
    from safetensors.torch import load_file
    from sonic_panel.dft import DFTDecoder
    vae = AutoencoderOobleck.from_config(pinned_json(spec['vae_config'])).to('cpu').eval()
    vae.load_state_dict(load_file(spec['vae_weights']['path'], device='cpu'), strict=True)
    model = DFTDecoder(vae.decoder, width=config['training']['adapter_width'], gate_groups=19)
    model = model.to(device='cpu', dtype=torch.float32)
    install_adapter(model, load_file(spec['checkpoint']['path'], device='cpu'))
    return model.eval()


def render_partition(spec, verified, model, output, feasibility, started):
    import soundfile as sf
    require(not Path('STOP').exists(), 'Root STOP')
    selected = {row['id']: row for row in spec['rows']}
    counts = Counter(row['source_id'] for row in spec['rows'])
    require(len(selected) == len(spec['rows']) and set(selected) == set(verified['samples'])
            and counts and set(counts.values()) == {7}, 'Complete unique DFT source ownership required')
    for row in selected.values():
        safe_name(row['id']); safe_name(row['source_id'])
        require(row['role'] == 'fgd-dev' and row['official_split'] == 'train', 'Train-dev only')
    output = Path(output)
    output.mkdir(exist_ok=False)
    bindings = binding_values(spec, verified)
    write_json(output/'run-lock.json', dict(spec=spec, arm='DFT', contract=CONTRACT, **bindings))
    sigma = pinned_json(spec['sigma_receipt'])['sigma']
    rows, cleans = [], {}
    try:
        for sample, meta in sorted(selected.items()):
            check_clock(started, feasibility)
            original = verified['samples'][sample]
            require(original['metadata'] == meta, 'Original mounted metadata changed')
            ec, clean = load_f0_reference(original)
            folder = output/sample
            folder.mkdir(exist_ok=False)
            write_json(folder/'render-intent.json', dict(sample_id=sample, source_id=meta['source_id'],
                arm='DFT', model_inputs=['z'], checkpoint_sha256=spec['checkpoint']['sha256'],
                evaluation_spec_sha256=spec['evaluation_spec']['sha256'],
                latent_sha256=original['clean_latent']['sha256'], metric_calls=0))
            wave, pairing = render_latent_only(model, ec, sample, sigma, 'cpu')
            require(wave.shape == clean.shape and wave.dtype == np.float32 and np.isfinite(wave).all(),
                    'Invalid DFT rendered waveform')
            require(array_sha256(wave) == pairing['rendered_sha256'] and pairing['model_inputs'] == ['z'],
                    'DFT render identity/input boundary changed')
            reference = folder/'C.wav'
            with reference.open('xb') as stream:
                sf.write(stream, clean[0].T, 44100, format='WAV', subtype='PCM_16')
            digest = sha256_file(reference)
            source = meta['source_id']
            require(digest == original['clean_reference']['clean_sha256']
                    and (source not in cleans or cleans[source] == digest), 'Inherited Cv reference changed')
            cleans[source] = digest
            path = folder/'dft.wav'
            with path.open('xb') as stream:
                sf.write(stream, np.clip(wave[0].T, -1, 1), 44100, format='WAV', subtype='PCM_16')
            row = dict(sample_id=sample, source_id=source, role='fgd-dev', official_split='train',
                attributes=meta['specifics'], pairing=pairing, clean_sha256=digest,
                clean_path=str(reference.relative_to(output)), waves={'dft': dict(
                    path=str(path.relative_to(output)), sha256=sha256_file(path),
                    pre_export_array_sha256=pairing['rendered_sha256'], subtype='PCM_16', sample_rate=44100,
                    clipped_samples=int(np.count_nonzero(np.abs(wave) > 1)))})
            write_json(folder/'result.json', row)
            rows.append(row)
        result = dict(status='COMPLETE_DFT_F0_ORACLE_RENDER_PENDING_SCORE', arm='DFT', rows=rows,
            sources=len(counts), samples=len(rows), manifest_sha256=spec['manifest']['sha256'],
            **bindings, official_split='train', role='fgd-dev', selection=False, fresh_test_accessed=False,
            metric_calls=0, training_steps=0, gpu_hours=0, clean_latents_regenerated=0,
            clean_codec_generation_calls=0, model_calls=sum(r['pairing']['model_calls'] for r in rows))
        write_json(output/'result.json', result)
        return result
    except Exception as exc:
        write_json(output/'failure.json', dict(status='PARTIAL_DFT_RENDER_PRESERVED_NO_REPLAY',
            error_type=type(exc).__name__, completed_samples=len(rows), metric_calls=0))
        raise


def render_main(spec, input_root='/kaggle/input', output='dft-f0-rendered', session_started=None):
    verify_bindings(spec)
    feasibility = verify_execution(spec, 'RENDER')
    check_clock(session_started, feasibility, setup=True)
    require(not Path(output).exists(), 'Preserve existing DFT render evidence')
    verified = verify_f0_mounted_assets(spec, input_root, arm='DFT')
    model = load_model(spec)
    check_clock(session_started, feasibility, setup=True)
    return render_partition(spec, verified, model, output, feasibility, session_started)


def verify_render_owners(spec, input_root, verified):
    selected = {row['id']: row for row in spec['rows']}
    require(len(selected) == len(spec['rows']), 'Duplicate DFT scoring sample')
    cleans = {row['source_id']: row for row in verified['clean_rows']}
    bindings = binding_values(spec, verified)
    rendered = {}
    for owner in spec['render_owners']:
        data, identities = verify_collection(owner, ('result', 'run_lock'))
        result, lock = data['result'], data['run_lock']
        require(result['status'] == 'COMPLETE_DFT_F0_ORACLE_RENDER_PENDING_SCORE'
                and result['arm'] == lock['arm'] == 'DFT' and lock['contract'] == CONTRACT
                and result['official_split'] == 'train' and result['role'] == 'fgd-dev'
                and result['selection'] is result['fresh_test_accessed'] is False
                and result['metric_calls'] == result['training_steps'] == 0, 'Invalid DFT render owner')
        for field, value in bindings.items():
            require(result[field] == lock[field] == value, 'DFT render binding differs: '+field)
        require(result['manifest_sha256'] == lock['spec']['manifest']['sha256'] == spec['manifest']['sha256'],
                'DFT render manifest changed')
        rows = {row['sample_id']: row for row in result['rows']}
        counts = Counter(row['source_id'] for row in result['rows'])
        require(len(rows) == len(result['rows']) == result['samples'] and len(counts) == result['sources']
                and counts and set(counts.values()) == {7}, 'Incomplete DFT render ownership')
        subset = set(rows) & set(selected)
        require(subset and not subset & set(rendered), 'Missing or overlapping DFT render owner')
        mounted = locate(input_root, 'dft-f0-rendered/result.json', owner['result']['sha256'])
        require(sha256_file(mounted.parent/'run-lock.json') == owner['run_lock']['sha256'], 'Mounted lock changed')
        for sample in sorted(subset):
            row, meta = rows[sample], selected[sample]
            require(row['source_id'] == meta['source_id'] and row['attributes'] == meta['specifics']
                    and row['role'] == 'fgd-dev' and row['official_split'] == 'train', 'DFT sample identity changed')
            require(row['clean_sha256'] == cleans[meta['source_id']]['clean_sha256'], 'Inherited clean changed')
            pairing = row['pairing']
            require(pairing['sample_id'] == sample and pairing['arm'] == 'DFT' and pairing['model_inputs'] == ['z']
                    and pairing['noise_recipe'] == NOISE_RECIPE and pairing['sigma'] == verified['sigma']
                    and pairing['training_target'] == 'C' and pairing['checkpoint_selected_on_dev'] is False
                    and type(pairing['w0_bit_exact']) is bool, 'DFT latent-only pairing differs')
            original = Path(owner['result']['path']).parent/sample/'result.json'
            require((str(original), sha256_file(original)) in identities and json.loads(original.read_text()) == row,
                    'Original DFT render row not sealed in collection')
            require(sha256_file(contained(mounted.parent, sample)/'result.json') == sha256_file(original),
                    'Mounted DFT row changed')
            require(set(row['waves']) == {'dft'}, 'Unexpected DFT waveform arm')
            clean = contained(mounted.parent, row['clean_path'])
            pin = row['waves']['dft']
            path = contained(mounted.parent, pin['path'])
            require(sha256_file(clean) == row['clean_sha256'] and sha256_file(path) == pin['sha256']
                    and pin['sample_rate'] == 44100 and pin['subtype'] == 'PCM_16', 'Mounted waveform changed')
            rendered[sample] = dict(row=row, clean=clean, path=path)
    require(set(rendered) == set(selected), 'Missing DFT scoring support')
    return rendered


def score_sample(engine, extra, record):
    require(not Path('STOP').exists(), 'Root STOP')
    row = record['row']
    require(sha256_file(record['clean']) == row['clean_sha256']
            and sha256_file(record['path']) == row['waves']['dft']['sha256'], 'Waveform changed before score')
    cheap = engine.score(record['path'], record['clean'], row['attributes'], 'cheap')
    visqol = extra.visqol(record['path'], record['clean'])
    values = dict(ssim=finite(cheap['ssim']), visqol=finite(visqol['value']))
    return dict(sample_id=row['sample_id'], source_id=row['source_id'], role='fgd-dev', official_split='train',
        attributes=row['attributes'], clean_sha256=row['clean_sha256'], scores={'dft': values},
        render_pairing=row['pairing'], training_target='C', checkpoint_selected_on_dev=False)


def score_main(spec, input_root='/kaggle/input', output='dft-f0-scored', session_started=None):
    verified = verify_bindings(spec)
    feasibility = verify_execution(spec, 'SCORING')
    check_clock(session_started, feasibility, setup=True)
    require(spec.get('render_owners') and 'prior_dft_score_owners' in spec, 'DFT score ownership bindings missing')
    require(not Path(output).exists(), 'Preserve existing DFT score evidence')
    rendered = verify_render_owners(spec, input_root, verified)
    output = Path(output); output.mkdir(exist_ok=False)
    lock = dict(arm='DFT', contract=CONTRACT, **binding_values(spec, verified),
        manifest_sha256=spec['manifest']['sha256'], source_hashes=spec['source_hashes'],
        baseline_owners=spec['baseline_owners'], render_owners=spec['render_owners'])
    write_json(output/'run-lock.json', lock)
    rows = []
    try:
        for owner in spec['baseline_owners']:
            import_verified_cache(owner)
        for owner in spec['prior_dft_score_owners']:
            _, _, data = verified_cache_root(owner)
            previous = data['result']
            require(previous['status'] == 'COMPLETE_DFT_F0_ORACLE_DEV' and previous['arm'] == 'DFT',
                    'Invalid earlier DFT score owner')
            require(not {r['sample_id'] for r in previous['rows']} & set(rendered), 'DFT sample already scored')
            for field in (*BINDINGS, 'manifest_sha256'):
                require(previous[field] == lock[field], 'Earlier DFT score binding differs')
            import_verified_cache(owner)
        from audit_metric_cache import snapshot, closeout
        from metric_runtime import Metrics
        from ablation_metrics import Extras
        imported = snapshot()
        engine = Metrics(spec, learned=False)
        require(engine.binding == verified['metric_binding'], 'Actual DFT metric runtime differs from Cv')
        extra = Extras(engine, spec)
        check_clock(session_started, feasibility, setup=True)
        for sample, record in sorted(rendered.items()):
            check_clock(session_started, feasibility)
            folder = output/safe_name(sample); folder.mkdir(exist_ok=False)
            row = score_sample(engine, extra, record)
            write_json(folder/'result.json', row)
            rows.append(row)
        audit = closeout(imported)
        write_json(output/'metric-audit.json', audit)
        result = dict(lock, status='COMPLETE_DFT_F0_ORACLE_DEV', rows=rows, clean_rows=verified['clean_rows'],
            sources=len({r['source_id'] for r in rows}), samples=len(rows), official_split='train', role='fgd-dev',
            selection=False, fresh_test_accessed=False, metric_audit_sha256=sha256_file(output/'metric-audit.json'),
            clean_metric_calls=0, new_inference_calls=0, training_steps=0, gpu_hours=0)
        write_json(output/'result.json', result)
        return result
    except Exception as exc:
        write_json(output/'failure.json', dict(status='PARTIAL_DFT_SCORE_PRESERVED_NO_REPLAY',
            error_type=type(exc).__name__, completed_samples=len(rows)))
        raise
