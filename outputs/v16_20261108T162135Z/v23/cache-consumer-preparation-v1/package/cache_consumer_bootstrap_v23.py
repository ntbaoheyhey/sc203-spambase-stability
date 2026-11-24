import hashlib,io,json,time,unittest
from pathlib import Path

def main(spec):
    started=time.monotonic()
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for path,digest in spec['source_hashes'].items():
        assert sha(path)==digest
    runtime=json.loads(Path('offline-bootstrap/result.json').read_text())
    assert runtime['status']=='PASS_OFFLINE_PINNED_BOOTSTRAP'
    assert runtime['target_account']==spec['account']
    output=Path('cache-consumer-bootstrap'); output.mkdir(exist_ok=False)
    log=io.StringIO()
    suite=unittest.TestLoader().discover('tests/v23',pattern='test_f0_prepared_cache.py')
    result=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
    (output/'tests.log').write_text(log.getvalue())
    passed=result.wasSuccessful() and result.testsRun==spec['expected_tests']
    receipt=dict(status='PASS_PREPARED_CACHE_CONTRACTS' if passed else 'FAIL_PREPARED_CACHE_CONTRACTS',
        tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),
        source_hashes=spec['source_hashes'],runtime=runtime['runtime'],
        tests_sha256=sha(output/'tests.log'),target_account=spec['account'],
        real_audio_used=False,pretrained_models_loaded=False,scientific_metric_calls=0,
        training_gate_opened=False,gpu_hours=0,wall_seconds=time.monotonic()-started)
    (output/'result.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(dict(status=receipt['status'],tests=result.testsRun)),flush=True)
    assert passed,'Preserve original failure; actual cache use stays gated'
