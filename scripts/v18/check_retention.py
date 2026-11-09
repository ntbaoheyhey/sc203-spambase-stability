"""Persist generated retention controls and unchanged official metric counts."""
import io
import json
import unittest
from common import OUT, artifact, now
from test_retention import RetentionTests


if __name__ == '__main__':
    destination = OUT/'v18/retention-controls.json'
    assert not destination.exists()
    metrics = OUT/'local-only/b1-official-validation/execution/metrics'
    def counts():
        return len(list(metrics.glob('*/intent.json'))), len(list(metrics.glob('*/result.json')))
    before = counts()
    assert before == (21524, 21521)
    log = io.StringIO()
    result = unittest.TextTestRunner(stream=log, verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(RetentionTests))
    assert counts() == before
    assert not (OUT/'local-only/b1-official-validation/selected-artifacts').exists()
    receipt = dict(utc=now(), status='PASS' if result.wasSuccessful() else 'FAIL',
        tests=result.testsRun, generated_test_output=log.getvalue(),
        sources=[artifact(p) for p in ('scripts/v18/check_retention.py',
            'scripts/v18/retain_validation.py', 'scripts/v18/test_retention.py',
            'scripts/v16/b1_memory_selection.py')],
        metric_intents_unchanged=before[0], metric_results_unchanged=before[1],
        new_metrics=0, new_gpu_hours=0)
    with destination.open('x') as stream:
        json.dump(receipt, stream, indent=2)
        stream.write('\n')
    print(log.getvalue())
    raise SystemExit(0 if result.wasSuccessful() else 1)
