"""Final-only F0 checkpoint transport and whole-source execution planning.

No inference, metrics, credentials, download, or submission interface.
"""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path, PurePosixPath


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_pin(pin):
    require(sha(pin['path']) == pin['sha256'], 'Pinned evidence changed')
    return json.loads(Path(pin['path']).read_text())


def validate_final(arm, bindings):
    """Both arms independently require a complete fixed final step."""
    require(arm in ('FGD', 'DFT'), 'Unknown arm')
    needed = ('training_result', 'training_config', 'checkpoint_receipt', 'checkpoint', 'matched_plans')
    require(all(bindings.get(k) for k in needed), 'Final checkpoint bindings missing')
    result, config, receipt, plans = [read_pin(bindings[k]) for k in
        ('training_result', 'training_config', 'checkpoint_receipt', 'matched_plans')]
    require(result['status'] == 'TRAINED_PENDING_F0_DEV_GATE'
            and result['fixed_steps_complete'] is True
            and result['arm'] == config['arm'] == receipt['arm'] == arm,
            'Completed independent arm required')
    steps = config['training']['max_steps']
    require(type(steps) is int and steps > 0 and result['steps'] == receipt['step'] == steps,
            'Only the fixed final checkpoint is eligible')
    expected = arm.lower()+'-f0/checkpoint-'+format(steps, '06d')
    require(result['checkpoint'] == expected, 'Final checkpoint path differs')
    require(result['training_target'] == receipt['training_target'] == 'C'
            and result['root_stop_observed'] is result['fresh_test_scored'] is False
            and result['metric_calls'] == 0 and receipt['phase'] == 'F0-oracle',
            'Interrupted or non-oracle training is ineligible')
    require(receipt['config_sha256'] == bindings['training_config']['sha256']
            and receipt['adapter_sha256'] == bindings['checkpoint']['sha256']
            and sha(bindings['checkpoint']['path']) == receipt['adapter_sha256'],
            'Final config or adapter identity differs')
    require(config['matched_plans'] == bindings['matched_plans']
            and receipt['matched_plans_sha256'] == bindings['matched_plans']['sha256']
            and config['training'] == plans[arm]['training'], 'Matched training plan differs')
    return dict(status='VERIFIED_FIXED_FINAL_F0_CHECKPOINT', arm=arm, steps=steps,
                logical_checkpoint=expected, checkpoint_sha256=receipt['adapter_sha256'],
                model_calls=0, metric_calls=0, dev_selection=False)


def safe_relative(value):
    require(isinstance(value, str) and value, 'Missing relative path')
    path = PurePosixPath(value)
    require(not path.is_absolute() and '..' not in path.parts and '\\' not in value
            and str(path) == value, 'Unsafe evidence path')
    return path


def stage_final(owner_ref, arm, bindings, input_root, output_root):
    """Copy exact final files from a named native mount; never rewrite evidence."""
    from sonic_panel.fgd_f0_assets import locate
    require(not (Path(output_root)/'STOP').exists(), 'Root STOP')
    result = read_pin(bindings['training_result'])
    config = read_pin(bindings['training_config'])
    steps = config['training']['max_steps']
    require(type(steps) is int and steps > 0 and result['steps'] == steps
            and result['arm'] == arm, 'Final training step missing')
    checkpoint = arm.lower()+'-f0/checkpoint-'+format(steps, '06d')
    require(result['checkpoint'] == checkpoint, 'Final checkpoint path differs')
    names = dict(training_result=arm.lower()+'-f0/result.json',
                 training_config=arm.lower()+'-f0/config.json',
                 checkpoint_receipt=checkpoint+'/receipt.json',
                 checkpoint=checkpoint+'/adapter.safetensors')
    pending, targets = [], set()
    for key, logical in names.items():
        pin = bindings[key]
        target = Path(output_root)/safe_relative(pin['path'])
        require(target not in targets, 'Repeated evidence destination')
        targets.add(target)
        require(target.resolve().is_relative_to(Path(output_root).resolve()), 'Evidence escapes root')
        current = Path(output_root)
        for part in target.relative_to(output_root).parts:
            current = current/part
            require(not current.is_symlink(), 'Evidence destination symlink')
        source = locate(input_root, logical, pin['sha256'], owner_ref)
        require(not target.exists() or (target.is_file() and sha(target) == pin['sha256']),
                'Existing evidence differs; preserve it')
        pending.append((source, target, pin))
    created = reused = 0
    for source, target, pin in pending:
        require(not (Path(output_root)/'STOP').exists(), 'Root STOP')
        require(sha(source) == pin['sha256'], 'Mounted final evidence changed')
        if target.exists():
            require(sha(target) == pin['sha256'], 'Existing final evidence changed')
            reused += 1
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open('xb') as stream:
                stream.write(source.read_bytes())
            require(sha(target) == pin['sha256'], 'Staged final evidence changed')
            created += 1
    return dict(status='STAGED_ORIGINAL_FINAL_F0_FILES', files=4, created=created, reused=reused,
                model_calls=0, metric_calls=0, audio_files=0)


def partition_sources(manifest, original_owners, profile, *, max_sources=4,
                      setup_seconds=3600, final_seconds=900, session_seconds=43200):
    """Use metadata order and conservative original timing, never outcomes."""
    require(manifest['role'] == 'fgd-dev' and manifest['sources'] == 64, 'Full dev manifest required')
    rows = manifest['rows']
    counts = Counter(r['source_id'] for r in rows)
    require(len(rows) == len({r['id'] for r in rows}) == 448 and len(counts) == 64
            and set(counts.values()) == {7}
            and all(r['role'] == 'fgd-dev' and r['official_split'] == 'train' for r in rows),
            'Complete unique official-train source support required')
    require(type(max_sources) is int and max_sources > 0 and 0 < session_seconds <= 43200
            and setup_seconds > 0 and final_seconds > 0, 'Invalid CPU envelope')
    require(profile['status'] == 'PASS_SYNTHETIC_FULL_LENGTH_CPU_RENDER_PROFILE'
            and profile['real_audio'] is False and profile['training_steps'] == profile['metric_calls'] == 0,
            'Original synthetic render timing required')
    arm_profiles = {r['arm']: r for r in profile['arms']}
    require(len(profile['arms']) == 2 and set(arm_profiles) == {'FGD', 'DFT'}, 'Both CPU arms required')
    bounds = {}
    for arm, record in arm_profiles.items():
        seconds = record['seconds']
        require(type(seconds) in (int, float) and math.isfinite(seconds) and seconds > 0
                and record['cpu_threads'] == 2 and record['real_audio'] is False
                and record['optimizer_steps'] == 0, 'Invalid original timing')
        # Double observed decoder time plus explicit per-sample I/O headroom.
        bounds[arm] = math.ceil(2*seconds+30)
    seen, jobs = set(), []
    for owner in sorted(original_owners, key=lambda r: r['name']):
        owned = sorted(owner['sources'])
        require(owned and len(owned) == len(set(owned)) and not seen.intersection(owned)
                and set(owned) <= set(counts), 'Overlapping or unknown original source owner')
        seen.update(owned)
        for start in range(0, len(owned), max_sources):
            sources = owned[start:start+max_sources]
            selected = sorted(r['id'] for r in rows if r['source_id'] in sources)
            envelopes = {}
            for arm, bound in bounds.items():
                projected = setup_seconds+len(selected)*bound
                require(projected+final_seconds <= session_seconds, 'Complete source partition cannot fit')
                envelopes[arm] = dict(status='PROSPECTIVE_CPU_RENDER_BOUND', samples=len(selected),
                    setup_seconds_bound=setup_seconds, sample_seconds_bound=bound,
                    finalization_seconds_bound=final_seconds, projected_session_seconds=projected,
                    session_limit_seconds=session_seconds, device='cpu', t4_count=0,
                    real_mounted_setup_verified=False)
            jobs.append(dict(index=len(jobs)+1, source_ids=sources, sample_ids=selected,
                original_baseline_owner=owner['name'], preferred_account=owner['account'], envelopes=envelopes))
    require(seen == set(counts), 'Missing original source support')
    return dict(status='PLANNED_COMPLETE_SOURCE_F0_RENDER_OWNERS', sources=64, samples=448,
                jobs=jobs, arms=['FGD','DFT'], model_calls=0, metric_calls=0, gpu_hours=0,
                selection=False, fresh_test=False,
                launch_requires=['complete independently verified final checkpoint',
                    'pinned runtime certification', 'private native owner access',
                    'measured mounted input setup within the envelope'])
