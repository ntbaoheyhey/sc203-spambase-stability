"""Run the K5 gate fixtures before invoking the unchanged pinned pair scorer."""
import json
from pathlib import Path
import unittest


def main(spec):
    assert Path('/kaggle/input').exists() and spec['item']=='k5'
    out=Path('schedule-score-fixtures');out.mkdir()
    with (out/'tests.log').open('w') as stream:
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromName('test_schedule_decision'))
    (out/'result.json').write_text(json.dumps(dict(all_pass=result.wasSuccessful(),tests=result.testsRun,
        failures=len(result.failures),errors=len(result.errors)),indent=2)+'\n')
    assert result.wasSuccessful() and result.testsRun==6
    from paired_score_worker import main as score
    score(spec)
