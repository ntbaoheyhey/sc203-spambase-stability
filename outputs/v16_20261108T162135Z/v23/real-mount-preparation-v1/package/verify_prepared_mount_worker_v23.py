"""Verify the existing private W.2 cache inside a Kaggle CPU session."""
import hashlib
import json
from pathlib import Path
import time


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def main(spec):
    started = time.monotonic()
    out = Path('prepared-mount-verification')
    out.mkdir(exist_ok=False)
    for name, digest in spec['source_hashes'].items():
        assert sha(name) == digest, 'Worker source changed'
    runtime = json.loads(Path('offline-bootstrap/result.json').read_text())
    assert runtime['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP'
    assert runtime['target_account'] == spec['account']
    stage = 'find_original_package'
    try:
        candidates = [p for p in Path('/kaggle/input').rglob('package-manifest.json')
                      if p.is_file() and not p.is_symlink()
                      and p.stat().st_size == spec['package_bytes']
                      and sha(p) == spec['package_sha256']]
        assert len(candidates) == 1, 'Exactly one pinned prepared dataset mount required'
        package_path = candidates[0]
        package = json.loads(package_path.read_text())
        assert package['archive'] == spec['archive']
        assert package['original_kernel'] == spec['original_kernel']
        from sonic_panel.f0_prepared_cache import unpack_verified_cache, PreparedF0Windows
        stage = 'verify_all_archive_and_member_bytes'
        destination = Path('verified-f0-cache')
        mounted = unpack_verified_cache(package_path.parent / spec['archive']['name'],
            package_path, spec['package_sha256'], destination)
        assert mounted['members'] == spec['member_count']
        stage = 'verify_original_consumer_bindings'
        cache = PreparedF0Windows(destination,
            prepared_manifest_sha256=spec['prepared_manifest_sha256'],
            replay_path=spec['replay']['path'], replay_sha256=spec['replay']['sha256'],
            bindings=spec['bindings'], train_manifest_path=spec['train_manifest']['path'])
        probes = []
        for step, index in ((1, 0), (77, 3)):
            values = cache.load(step, index)
            probes.append(dict(step=step, index=index, shapes=[list(v.shape) for v in values],
                               dtype=[str(v.dtype) for v in values]))
        result = dict(status='PASS_REAL_PRIVATE_PREPARED_F0_MOUNT', dataset=spec['dataset'],
            dataset_id=spec['dataset_id'], dataset_version=spec['dataset_version'],
            package_sha256=spec['package_sha256'], source_hashes=spec['source_hashes'],
            mounted=mounted, consumer_probes=probes, runtime=runtime['runtime'],
            original_sampler_replayed=False, new_encodings=0, model_calls=0, metric_calls=0,
            training_steps=0, gpu_hours=0, mac_audio_bytes=0, wall_seconds=time.monotonic()-started)
        (out / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
        print(json.dumps(dict(status=result['status'], members=mounted['members'],
                             seconds=result['wall_seconds'])), flush=True)
    except BaseException as exc:
        (out / 'failure.json').write_text(json.dumps(dict(status='PARKED_REAL_PREPARED_MOUNT',
            stage=stage, error_type=type(exc).__name__,
            guard=str(exc) if isinstance(exc, (AssertionError, ValueError)) else None,
            model_calls=0, metric_calls=0, training_steps=0, gpu_hours=0), indent=2) + '\n')
        raise
