import hashlib,json,time,unittest
from pathlib import Path

def main(spec):
    assert not Path('STOP').exists()
    started=time.monotonic()
    for name,wanted in spec['source_hashes'].items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==wanted,name
    print(json.dumps(dict(phase='SEAL_EXPORT_PREFLIGHT')),flush=True)
    import offline_bootstrap_worker as bootstrap
    original=bootstrap.Path
    wheel=Path('/kaggle/input/datasets')/spec['wheel_dataset']/'offline-wheels.bin'
    assert wheel.is_file() and not wheel.is_symlink()
    class Root:
        def rglob(self,pattern):
            assert pattern=='offline-wheels.bin'
            return iter([wheel])
    bootstrap.Path=lambda value:Root() if value=='/kaggle/input' else original(value)
    try:
        bootstrap.main(spec['offline_bootstrap'])
    finally:
        bootstrap.Path=original
    out=Path('pcm16-report-contracts');out.mkdir(exist_ok=False)
    with (out/'tests.log').open('x') as stream:
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromNames(['test_pareto_report_inputs','test_pareto_seal_export']))
    passed=result.wasSuccessful() and result.testsRun==20
    receipt=dict(status='PASS_PCM16_REPORT_CONTRACTS' if passed else 'FAIL_PCM16_REPORT_CONTRACTS',
        tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),
        source_hashes=spec['source_hashes'],prior_certificate=spec['prior_certificate'],
        metric_calls=0,statistical_calls=0,gate_calls=0,model_calls=0,gpu_hours=0,
        real_audio_used=False,wall_seconds=time.monotonic()-started)
    (out/'result.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(dict(status=receipt['status'],tests=result.testsRun)),flush=True)
    assert passed
