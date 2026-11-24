"""Certify sparse original metric provenance in the pinned CPU runtime."""
import io
import json
from pathlib import Path
import time
import unittest


def validate_bootstrap(runtime, expected, account):
    assert runtime['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP'
    assert runtime['target_account'] == account == 'lquangnhtt'
    assert runtime['runtime'] == expected['runtime']


def main(spec, session_started):
    from stage_original_metadata_v22 import restore, sha
    from sonic_panel.fgd_contracts import pinned_json
    from blend_sparse_cache_v22 import verified_cache_root
    assert not Path('STOP').exists()
    for name, digest in spec['sparse_source_hashes'].items():
        assert sha(name) == digest
    expected = pinned_json(spec['runtime_bootstrap'])
    runtime = json.loads(Path('offline-bootstrap/result.json').read_text())
    validate_bootstrap(runtime, expected, spec['account'])
    proof = pinned_json(spec['metadata_certification'])
    assert proof['status'] == 'PASS_PINNED_BINARY_EVIDENCE'
    assert proof['account'] == spec['account'] and proof['dataset'] == spec['metadata_dataset']
    pins = {p['name']: p for p in proof['files']}
    ap, lp = pins['baseline-original-metadata.bin'], pins['baseline-members.json']
    candidates = [p for p in Path('/kaggle/input').rglob(ap['name'])
        if p.is_file() and p.stat().st_size == ap['bytes'] and sha(p) == ap['sha256']]
    assert len(candidates) == 1
    staging = restore(candidates[0], ap, candidates[0].parent / lp['name'], lp, Path('.'))
    assert staging['files'] == proof['first']['baseline']['files']
    out = Path('sparse-blend-bootstrap')
    out.mkdir(exist_ok=False)
    suite = unittest.defaultTestLoader.loadTestsFromName('test_blend_sparse_cache_v22')
    log = io.StringIO()
    tested = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
    (out / 'tests.log').write_text(log.getvalue())
    assert tested.wasSuccessful() and tested.testsRun == 12
    _, seals, values = verified_cache_root(spec['original_sparse_owner'])
    wanted = pinned_json(spec['original_sparse_audit'])
    assert wanted['status'] == 'PASS_ORIGINAL_SPARSE_BLEND_SEALS'
    assert wanted['owner'] == spec['original_sparse_owner']
    assert len(seals) == wanted['sealed_requests']
    assert values['metric_audit']['new_requests'] == wanted['new_requests']
    assert values['metric_audit']['imported_requests'] == wanted['imported_requests']
    result = dict(status='PASS_PINNED_SPARSE_BLEND_PREDECESSOR', account=spec['account'],
        tests=tested.testsRun, runtime=runtime['runtime'], source_hashes=spec['sparse_source_hashes'],
        original_sparse_owner=spec['original_sparse_owner'], original_sparse_audit=spec['original_sparse_audit'],
        sealed_requests=len(seals), new_owned_requests=wanted['new_requests'],
        inherited_requests=wanted['imported_requests'], staged_original_files=staging['files'],
        wall_seconds=time.monotonic() - session_started, model_calls=0, metric_calls=0,
        new_metric_requests=0, audio_downloads=0, training_steps=0, gpu_hours=0)
    with (out / 'result.json').open('x') as stream:
        json.dump(result, stream, indent=2)
        stream.write('\n')
    print(json.dumps(dict(status=result['status'], tests=result['tests'], sealed_requests=len(seals))), flush=True)
