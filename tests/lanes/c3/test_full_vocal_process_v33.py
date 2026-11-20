"""Protect process isolation and timeout cleanup with metadata-only fake workers."""
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import patch
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from src.lanes.c3.full_vocal_session_v33 import launch_component, run_components, physical_gpu_inventory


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

    def test_truncated_main_result_preserves_rows_and_runs_vocal(self):
        main_source = ('from pathlib import Path\n'
                       'def main(spec):\n'
                       ' p=Path("c3-v33-devfit-scores");p.mkdir()\n'
                       ' (p/"rows.jsonl").write_text("partial rows\\n")\n'
                       ' (p/"result.json").write_text("{\\"status\\":")\n')
        vocal_source = ('import json\nfrom pathlib import Path\n'
                        'def main(spec):\n'
                        ' p=Path("c3-v33-vocal");p.mkdir()\n'
                        ' (p/"result.json").write_text(json.dumps(dict(status="COMPLETE",n_score_rows=1)))\n')
        spec = dict(components=dict(main=self.worker('main', main_source), vocal=self.worker('vocal', vocal_source)),
                    account='fixture', code_commit='fixture', worker_deadline_seconds=60,
                    component_timeout_seconds=dict(main=10, vocal=10))
        output = self.root / 'combined'; output.mkdir()
        reports = run_components(spec, self.root, output, time.monotonic())
        self.assertEqual(reports[0]['result_status'], 'INVALID_RESULT')
        self.assertEqual(reports[0]['result_sha256'], hashlib.sha256(b'{"status":').hexdigest())
        self.assertEqual(reports[0]['rows_sha256'], hashlib.sha256(b'partial rows\n').hexdigest())
        self.assertEqual(reports[1]['result_status'], 'COMPLETE')
        self.assertEqual(json.loads((output / 'progress.json').read_text()), reports)

    def test_nonobject_result_does_not_escape_parent(self):
        spec = self.worker('main', 'from pathlib import Path\ndef main(spec):\n p=Path("c3-v33-devfit-scores");p.mkdir();(p/"result.json").write_text("[]")\n')
        report = launch_component('main', spec, self.root, self.root / 'main', 10)
        self.assertEqual(report['result_status'], 'INVALID_RESULT')
        self.assertEqual(report['result_sha256'], hashlib.sha256(b'[]').hexdigest())

    def test_hardware_probe_reports_actual_count_and_rejects_mismatch(self):
        with patch('src.lanes.c3.full_vocal_session_v33.subprocess.run') as probe:
            probe.return_value = SimpleNamespace(stdout='0, Tesla T4\n1, Tesla T4\n')
            self.assertEqual(physical_gpu_inventory()['status'], 'PASS')
            probe.return_value = SimpleNamespace(stdout='0, Tesla P100-PCIE-16GB\n')
            result = physical_gpu_inventory()
            self.assertEqual(result['status'], 'HARDWARE_MISMATCH')
            self.assertEqual(result['physical_gpu_count'], 1)
            self.assertIn('--query-gpu=index,name', probe.call_args.args[0])


if __name__ == '__main__':
    unittest.main()
