import hashlib,json,platform,time,unittest
from pathlib import Path

def main(spec):
    started=time.monotonic()
    assert not Path('STOP').exists()
    for path,digest in spec['source_hashes'].items():
        assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==digest
    out=Path('exact-mount-contracts');out.mkdir(exist_ok=False)
    with (out/'tests.log').open('x') as stream:
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('test_pareto_exact_mount'))
    value=dict(status='PASS_BOUNDED_EXACT_MOUNT_CONTRACTS' if result.wasSuccessful() else 'FAIL_EXACT_MOUNT_CONTRACTS',
        tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),source_hashes=spec['source_hashes'],
        python=platform.python_version(),synthetic_metadata_only=True,real_asset_access=False,
        model_calls=0,metric_calls=0,statistical_calls=0,audio_calls=0,gpu_hours=0,wall_seconds=time.monotonic()-started)
    (out/'result.json').write_text(json.dumps(value,indent=2)+'\n')
    print(json.dumps(value),flush=True)
    assert result.wasSuccessful() and result.testsRun==8
