"""Protect process isolation and timeout cleanup with metadata-only fake workers."""
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from src.lanes.c3.full_vocal_session_v33 import launch_component


class ProcessTests(unittest.TestCase):
    def setUp(self):
        parent = ROOT / 'outputs/lanes/c3/process'; parent.mkdir(exist_ok=True)
        self.temporary = tempfile.TemporaryDirectory(dir=parent)
        self.root = Path(self.temporary.name)

    def tearDown(self):
        self.temporary.cleanup()

    def worker(self, name, source):
        module = 'devfit_score_worker' if name == 'main' else 'vocal_worker_v33'
        path = 'src/lanes/c3/eval/' + module + '.py'
        target = self.root / path; target.parent.mkdir(parents=True, exist_ok=True); target.write_text(source)
        return dict(source_hashes={path: hashlib.sha256(source.encode()).hexdigest()})

    def test_workers_use_distinct_processes_and_environment(self):
        code = ('import os,json\nfrom pathlib import Path\n'
                'def main(spec):\n'
                ' assert "SC203_COMPONENT_PRIVATE_MARKER" not in os.environ\n'
                ' os.environ["SC203_COMPONENT_PRIVATE_MARKER"]="child"\n'
                ' p=Path(spec["result_root"]);p.mkdir()\n'
                ' (p/"result.json").write_text(json.dumps(dict(status="COMPLETE",n_score_rows=1)))\n')
        reports = []
        for name, result_root in [('main', 'c3-v33-devfit-scores'), ('vocal', 'c3-v33-vocal')]:
            spec = self.worker(name, code); spec['result_root'] = result_root
            reports.append(launch_component(name, spec, self.root, self.root / name, 10))
        self.assertNotEqual(reports[0]['process_id'], reports[1]['process_id'])
        self.assertTrue(all(r['returncode'] == 0 and r['result_status'] == 'COMPLETE' for r in reports))
        self.assertNotIn('SC203_COMPONENT_PRIVATE_MARKER', os.environ)

    def test_modified_source_rejected_before_process(self):
        spec = self.worker('main', 'def main(spec): pass\n')
        path = next(iter(spec['source_hashes']))
        (self.root / path).write_text('raise RuntimeError("modified")\n')
        with self.assertRaises(AssertionError):
            launch_component('main', spec, self.root, self.root / 'main', 10)

    def test_timed_out_worker_is_reaped(self):
        spec = self.worker('main', 'import time\ndef main(spec):\n time.sleep(30)\n')
        report = launch_component('main', spec, self.root, self.root / 'main', .05)
        self.assertTrue(report['timed_out'])
        self.assertNotEqual(report['returncode'], 0)
        with self.assertRaises(ProcessLookupError):
            os.kill(report['process_id'], 0)


if __name__ == '__main__':
    unittest.main()
