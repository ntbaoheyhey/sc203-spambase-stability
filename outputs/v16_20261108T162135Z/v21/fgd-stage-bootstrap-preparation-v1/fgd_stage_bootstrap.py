"""Test new staging contracts and original train metadata in the pinned CPU runtime."""
import hashlib
import io
import json
from pathlib import Path
import unittest


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main(spec):
    assert spec['purpose'] == 'ORIGINAL_TRAIN_METADATA_STAGING_ONLY'
    assert spec['metric_calls'] == spec['model_calls'] == spec['gpu_hours'] == 0
    for name,digest in spec['source_hashes'].items():
        assert sha(name) == digest, 'Prepared source changed'
    runtime = json.loads(Path('offline-bootstrap/result.json').read_text())
    assert runtime['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP'
    assert runtime['target_account'] == spec['account']
    assert not Path('STOP').exists()
    out = Path('fgd-stage-bootstrap'); out.mkdir(exist_ok=False)
    try:
        log = io.StringIO()
        suite = unittest.TestLoader().discover('tests/v21',pattern='test_fgd_evidence_stage.py')
        tested = unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
        (out/'tests.log').write_text(log.getvalue())
        assert tested.wasSuccessful() and tested.testsRun == 8, 'Preserve synthetic failure'
        from sonic_panel.fgd_evidence_stage import stage_evidence
        plan = json.loads(Path('stage-plan.json').read_text())
        stage = Path('fgd-stage-root'); stage.mkdir(exist_ok=False)
        first = stage_evidence(plan,Path('.'),Path('/kaggle/input'),stage)
        assert first['files'] == spec['expected_staged_files']
        mtimes = {name:(stage/name).stat().st_mtime_ns for name in first['hashes']}
        second = stage_evidence(plan,Path('.'),Path('/kaggle/input'),stage)
        assert second['hashes'] == first['hashes'] and not second['created']
        assert len(second['reused']) == first['files']
        assert all((stage/name).stat().st_mtime_ns == stamp for name,stamp in mtimes.items())
        receipt = dict(status='PASS_PINNED_ORIGINAL_METADATA_STAGING',tests=tested.testsRun,
            test_log_sha256=sha(out/'tests.log'),plan_sha256=sha('stage-plan.json'),
            runtime=runtime['runtime'],runtime_receipt_sha256=sha('offline-bootstrap/result.json'),
            source_hashes=spec['source_hashes'],original_collection=spec['original_collection'],
            first=first,reuse=second,original_evidence_rewritten=False,
            scientific_metric_calls=0,model_calls=0,audio_files=0,gpu_hours=0,training_gate_opened=False)
        with (out/'result.json').open('x') as stream:
            json.dump(receipt,stream,indent=2);stream.write('\n')
        print(json.dumps(dict(status=receipt['status'],tests=tested.testsRun,files=first['files'],metric_calls=0)),flush=True)
    except Exception as exc:
        with (out/'failure.json').open('x') as stream:
            json.dump(dict(status='STAGING_FAILURE_PRESERVED',error_type=type(exc).__name__,
                metric_calls=0,model_calls=0,audio_files=0,gpu_hours=0),stream,indent=2)
        raise
