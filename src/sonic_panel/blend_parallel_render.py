"""Render only the reserved blend suffix on Kaggle, with unchanged arithmetic."""
import json
from pathlib import Path
import shutil
import time

from sonic_panel.blend_request_plan import require, validate_render_reservation
from sonic_panel.fgd_contracts import pinned_json, sha256_file
from sonic_panel.fgd_f0_assets import contained
from sonic_panel.fgd_f0_scoring import write


def verify_partition(spec, manifest_rows):
    manifest = pinned_json(spec['manifest'])
    original = pinned_json(spec['ownership_plan'])
    reservation = pinned_json(spec['render_reservation'])
    require(reservation['original_plan'] == spec['ownership_plan']
            and reservation['manifest'] == spec['manifest'], 'Reservation ancestry differs')
    selected = validate_render_reservation(manifest, original, reservation, spec['render_owner'])
    require(manifest_rows == {r['id']: r for r in manifest['rows']}, 'Manifest mapping changed')
    require(selected == {r['id']: r for r in spec['rows']}, 'Render subset differs from reservation')


def verify_metadata_certificate(spec, proof):
    """Retain the certificate's original owner when routing exact bytes privately."""
    require(proof['status'] == 'PASS_PINNED_BINARY_EVIDENCE'
            and proof['account'] == spec.get('metadata_certificate_account', spec['account'])
            and proof['version'] == 1
            and proof['dataset'] == spec['metadata_dataset'], 'Original metadata certificate differs')


def stage_metadata(spec, input_root):
    from stage_original_metadata_v22 import restore, sha
    proof = pinned_json(spec['metadata_certification'])
    verify_metadata_certificate(spec, proof)
    pins = {p['name']: p for p in proof['files']}
    ap, lp = pins['baseline-original-metadata.bin'], pins['baseline-members.json']
    require(lp['sha256'] == spec['members_pin']['sha256'], 'Metadata inventory changed')
    matches = [p for p in Path(input_root).rglob(ap['name'])
               if p.is_file() and p.stat().st_size == ap['bytes'] and sha(p) == ap['sha256']]
    require(len(matches) == 1, 'Missing or ambiguous original metadata')
    result = restore(matches[0], ap, matches[0].parent / lp['name'], lp, Path('.'))
    require(result['files'] == proof['first']['baseline']['files'], 'Incomplete metadata restoration')
    return result


def main(spec, session_started, input_root='/kaggle/input', output='blend-parallel-render'):
    import sonic_panel.blend_frontier_execution as original
    require(not Path('STOP').exists() and not Path(output).exists(), 'STOP or prior render output')
    for name, wanted in {**spec['source_hashes'], **spec['parallel_source_hashes'],
                         **spec['entry_source_hashes']}.items():
        require(sha256_file(name) == wanted, 'Pinned original or parallel source changed')
    certificate = pinned_json(spec['parallel_certificate'])
    require(certificate['status'] == 'PASS_BLEND_PARALLEL_CONTRACTS'
            and certificate['parallel_source_hashes'] == spec['parallel_source_hashes'],
            'Parallel render contracts are absent or stale')
    bootstrap = json.loads(Path('offline-bootstrap/result.json').read_text())
    require(bootstrap['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP'
            and bootstrap['target_account'] == spec['account'], 'Pinned bootstrap required')
    staging = stage_metadata(spec, input_root)
    # Replace only ownership validation with a stricter frozen suffix reservation.
    # Waveform loading, blending, PCM export, baseline seals and metadata stay original.
    old = original.verify_owner_order
    try:
        original.verify_owner_order = verify_partition
        verified = original.verify_inputs(spec)
    finally:
        original.verify_owner_order = old
    samples = original.mounted_samples(verified, input_root)
    require(len(samples) <= 28, 'Render shard exceeds four-source bound')
    require(time.monotonic() - session_started < 1800, 'Render setup exceeded bound')
    output = Path(output)
    output.mkdir(exist_ok=False)
    write(output / 'run-lock.json', dict(owner=spec['render_owner'], reservation=spec['render_reservation'],
          manifest=spec['manifest'], runtime=verified['metric_binding'], visqol=verified['visqol'],
          parallel_source_hashes=spec['parallel_source_hashes'], original_source_hashes=spec['source_hashes'],
          metadata_staging=staging, metric_calls=0))
    rows = []
    try:
        for sample, record in sorted(samples.items()):
            require(not Path('STOP').exists(), 'Root STOP')
            require(time.monotonic() - session_started < 6000, 'Render session bound exhausted')
            folder = contained(output, sample)
            folder.mkdir(exist_ok=False)
            write(folder / 'render-intent.json', dict(sample_id=sample, endpoint_owner=record['owner']['result'],
                  alpha_indices=list(original.INTERIOR), metric_calls=0))
            reference = contained(output, record['metadata']['source_id']) / 'C.wav'
            reference.parent.mkdir(parents=True, exist_ok=True)
            if not reference.exists():
                shutil.copyfile(record['paths']['clean'], reference)
            require(sha256_file(reference) == record['row']['clean_sha256'], 'Original clean reference changed')
            waves = {}
            for index in original.INTERIOR:
                path = folder / ('alpha-' + str(index) + '.wav')
                waves[str(index)] = original.render_interior(record, index, path)
            row = dict(sample_id=sample, source_id=record['metadata']['source_id'], role='fgd-dev',
                       official_split='train', attributes=record['row']['attributes'],
                       clean_sha256=record['row']['clean_sha256'], waves=waves,
                       endpoint_owner=record['owner']['result'], endpoints=record['endpoints'],
                       inherited_arms=record['arms'])
            write(folder / 'result.json', row)
            rows.append(row)
            print(json.dumps(dict(phase='UNSCORED_BLEND_RENDER', completed=len(rows), expected=len(samples))), flush=True)
        size = sum(p.stat().st_size for p in output.rglob('*') if p.is_file())
        require(size < 2_000_000_000, 'Render output exceeded conservative storage bound')
        result = dict(status='COMPLETE_UNSCORED_BLEND_RENDER', owner=spec['render_owner'],
                      reservation=spec['render_reservation'], manifest=spec['manifest'], rows=rows,
                      runtime=verified['metric_binding'], visqol=verified['visqol'],
                      sources=len({r['source_id'] for r in rows}), samples=len(rows), output_bytes=size,
                      metric_calls=0, endpoint_render_calls=0, model_calls=0, training_steps=0, gpu_hours=0,
                      wall_seconds=time.monotonic() - session_started)
        write(output / 'result.json', result)
        return result
    except Exception as exc:
        write(output / 'failure.json', dict(status='PARTIAL_UNSCORED_RENDER_PRESERVED',
              error_type=type(exc).__name__, completed_samples=len(rows), metric_calls=0))
        raise
