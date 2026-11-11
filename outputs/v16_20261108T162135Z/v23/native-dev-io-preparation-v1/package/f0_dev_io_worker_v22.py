"""Original train-dev I/O timing only; no checkpoint, model or metric calls."""
from collections import Counter
import json
from pathlib import Path
import time


def verify_profile_metadata(spec):
    from sonic_panel.fgd_contracts import pinned_json, require_codec_branch
    from sonic_panel.fgd_f0_assets import require
    from sonic_panel.fgd_f0_bindings import verify_baseline_owner
    require(not Path('STOP').exists(), 'Root STOP')
    require(spec['model_calls'] == spec['metric_calls'] == spec['training_steps'] == 0
            and spec['fresh_test'] is spec['selection'] is False, 'I/O-only profile required')
    require_codec_branch(spec['phase_r_audit'], spec['phase_r_analysis'])
    manifest = pinned_json(spec['manifest'])
    rows = manifest['rows']
    by_id = {row['id']: row for row in rows}
    counts = Counter(row['source_id'] for row in rows)
    require(manifest['role'] == 'fgd-dev' and manifest['sources'] == len(counts) == 64
            and len(rows) == len(by_id) == 448 and set(counts.values()) == {7}
            and all(row['role'] == 'fgd-dev' and row['official_split'] == 'train' for row in rows),
            'Complete original train-dev manifest required')
    plan = pinned_json(spec['whole_source_plan'])
    require(plan['manifest'] == spec['manifest'] and len(plan['jobs']) == len(spec['groups']),
            'Original whole-source plan differs')
    seen = set()
    for group, job in zip(spec['groups'], plan['jobs']):
        selected = group['rows']
        ids = {row['id'] for row in selected}
        require(group['index'] == job['index'] and ids == set(job['sample_ids'])
                and len(ids) == len(selected) and not seen.intersection(ids)
                and all(by_id.get(row['id']) == row for row in selected)
                and set(Counter(row['source_id'] for row in selected).values()) == {7},
                'Changed or incomplete profile partition')
        seen.update(ids)
    require(seen == set(by_id), 'Missing profile source support')
    owners, requests = [], set()
    for owner in spec['baseline_owners']:
        result, lock, new = verify_baseline_owner(owner)
        require(not requests.intersection(new), 'Duplicate original metric ownership')
        requests.update(new)
        owners.append((result, lock))
    return owners


def main(spec, session_started):
    import numpy as np
    import torch
    from sonic_panel.fgd_contracts import pinned_json, sha256_file
    from sonic_panel.fgd_f0_assets import _verify_original_dev_assets, load_f0_sample
    from sonic_panel.fgd_f0_evaluation import inherited_clean_rows, array_sha256
    from stage_original_metadata_v22 import restore
    from train_ec_owner_v22 import unique_pin, check_runtime

    out = Path('f0-dev-io-profile')
    out.mkdir(exist_ok=False)

    def write(name, value):
        with (out / name).open('x') as stream:
            json.dump(value, stream, indent=2, allow_nan=False)
            stream.write('\n')

    def headroom():
        if Path('STOP').exists() or time.monotonic() - session_started >= spec['deadline_seconds']:
            raise RuntimeError('Root STOP or measured CPU I/O bound exhausted')

    headroom()
    for name, digest in spec['source_hashes'].items():
        if sha256_file(name) != digest:
            raise ValueError('I/O profile source changed')
    runtime = json.loads(Path('offline-bootstrap/result.json').read_text())
    check_runtime(runtime, spec['account'])
    if torch.cuda.is_available():
        raise ValueError('CPU-only diagnostic')
    torch.set_num_threads(2)
    proof = pinned_json(spec['metadata_certification'])
    assert proof['status'] == 'PASS_PINNED_BINARY_EVIDENCE' and proof['account'] == spec['account']
    pins = {p['name']: p for p in proof['files']}
    tick = time.monotonic()
    staging = {}
    for label, archive, members in [('baseline', 'baseline-original-metadata.bin', 'baseline-members.json'),
                                     ('f0', 'f0-gate-evidence.bin', 'f0-members.json')]:
        ap, lp = pins[archive], pins[members]
        staging[label] = restore(unique_pin('/kaggle/input', ap['name'], ap), ap,
                                 unique_pin('/kaggle/input', lp['name'], lp), lp, Path.cwd())
        assert staging[label]['files'] == proof['first'][label]['files']
    staging_seconds = time.monotonic() - tick
    headroom()
    tick = time.monotonic()
    owners = verify_profile_metadata(spec)
    metadata_verification_seconds = time.monotonic() - tick
    tick = time.monotonic()
    models = {key: dict(path=str(unique_pin('/kaggle/input', pin['name'], pin)), sha256=pin['sha256'])
              for key, pin in spec['model_files'].items()}
    model_hash_seconds = time.monotonic() - tick
    setup_seconds = time.monotonic() - session_started
    write('intent.json', dict(status='ORIGINAL_DEV_IO_ONLY', manifest=spec['manifest'],
          whole_source_plan=spec['whole_source_plan'], source_hashes=spec['source_hashes'],
          model_pins=models, model_calls=0, metric_calls=0, training_steps=0, gpu_hours=0))
    results = []
    for group in spec['groups']:
        headroom()
        child = dict(spec, **group)
        clean, binding = inherited_clean_rows(child['rows'], owners, spec['manifest']['sha256'])
        tick = time.monotonic()
        verified = _verify_original_dev_assets(child, '/kaggle/input', dict(clean_rows=clean, metric_binding=binding))
        verify_seconds = time.monotonic() - tick
        loads = []
        for sample, record in sorted(verified['samples'].items()):
            headroom()
            tick = time.monotonic()
            latent, x, c = load_f0_sample(record)
            loads.append(dict(sample_id=sample, seconds=time.monotonic() - tick,
                              latent_sha256=array_sha256(latent),
                              waveform_shapes=[list(x.shape), list(c.shape)]))
            del latent, x, c
        row = dict(index=group['index'], samples=len(loads), sources=len(clean),
                   verified_stored_shards=verified['verified_stored_shards'],
                   verification_seconds=verify_seconds, load_seconds=[r['seconds'] for r in loads],
                   metric_binding=binding, loads=loads)
        write('partition-' + format(group['index'], '02d') + '.json', row)
        results.append(row)
        print(json.dumps(dict(event='original_dev_io_partition', index=group['index'],
                              samples=len(loads), verification_seconds=verify_seconds)), flush=True)
    result = dict(status='PASS_ORIGINAL_DEV_NATIVE_IO_PROFILE', sources=64, samples=448,
                  groups=results, source_hashes=spec['source_hashes'], tests=spec['expected_tests'],
                  runtime=runtime['runtime'], metadata_stage_seconds=staging_seconds,
                  metadata_verification_seconds=metadata_verification_seconds,
                  model_hash_seconds=model_hash_seconds, bootstrap_and_setup_seconds=setup_seconds,
                  session_wall_seconds=time.monotonic() - session_started,
                  whole_source_plan=spec['whole_source_plan'], manifest=spec['manifest'],
                  original_cpu_evaluation_certificate=spec['original_cpu_evaluation_certificate'],
                  model_calls=0, metric_calls=0, training_steps=0, audio_downloads=0, gpu_hours=0,
                  scientific_gate_result=None,
                  limitation='Byte verification and I/O only; final checkpoint and scientific render guards remain mandatory.')
    write('result.json', result)
    print(json.dumps(dict(status=result['status'], sources=64, samples=448)), flush=True)

