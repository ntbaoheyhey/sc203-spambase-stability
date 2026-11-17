"""One additional Kaggle check for the K7 transport entrypoint."""
from pathlib import Path
import json
import unittest


def main(spec):
    assert Path('/kaggle/input').exists()
    out=Path('k7-embedding-tests');out.mkdir()
    with (out/'tests.log').open('w') as stream:
        r=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName(
            'test_k7_embedding_transport.K7TransportTests.test_k7_worker_forwards_exact_values'))
    (out/'result.json').write_text(json.dumps(dict(status='COMPLETE_K7_EMBEDDING_TRANSPORT_TEST',
        tests=r.testsRun,all_pass=r.wasSuccessful(),failures=len(r.failures),errors=len(r.errors),
        prior_tests_rerun=False,project_audio_accessed=False,model_weights_loaded=False),indent=2)+'\n')
    assert r.wasSuccessful() and r.testsRun==1
