"""A status writer must not overwrite a concurrently completed private readback."""
import json
import multiprocessing
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/lanes/c3'))
from dispatch_io import job_operation, read_json, write_json


def submitter(folder, acquired, release):
    with job_operation(folder):
        row = read_json(Path(folder) / 'manifest.json')
        acquired.set()
        assert release.wait(5)
        row.update(private_verified=True, version=1)
        write_json(Path(folder) / 'manifest.json', row)


def collector(folder, started):
    started.set()
    with job_operation(folder):
        row = read_json(Path(folder) / 'manifest.json')
        row['status'] = 'COMPLETE'
        write_json(Path(folder) / 'manifest.json', row)


class JobOperationTest(unittest.TestCase):
    def test_status_preserves_submission_readback(self):
        ctx = multiprocessing.get_context('spawn')
        with tempfile.TemporaryDirectory(dir=ROOT / 'outputs/lanes/c3/process') as folder:
            path = Path(folder) / 'manifest.json'
            write_json(path, dict(status='SUBMITTING', private_verified=False))
            acquired, release, started = (ctx.Event() for _ in range(3))
            first = ctx.Process(target=submitter, args=(folder, acquired, release))
            second = ctx.Process(target=collector, args=(folder, started))
            first.start()
            self.assertTrue(acquired.wait(5))
            second.start()
            self.assertTrue(started.wait(5))
            release.set()
            first.join(5); second.join(5)
            self.assertEqual(first.exitcode, 0); self.assertEqual(second.exitcode, 0)
            self.assertEqual(read_json(path), dict(status='COMPLETE', private_verified=True, version=1))


if __name__ == '__main__':
    unittest.main()
