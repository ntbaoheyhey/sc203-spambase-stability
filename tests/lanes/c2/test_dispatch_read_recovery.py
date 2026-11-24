"""Collector metadata regressions; no API, model, signal or statistics calls."""
import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/lanes/c2'))
import dispatch_c2 as dispatch


class ReadRecovery(unittest.TestCase):
    def setUp(self):
        scratch = ROOT / '.qa/c2'
        scratch.mkdir(parents=True, exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=scratch)
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.jobs = self.root / 'outputs/lanes/c2/jobs'
        self.jobs.mkdir(parents=True)
        self.stack = contextlib.ExitStack()
        self.addCleanup(self.stack.close)
        for name, value in [('ROOT', self.root), ('JOBS', self.jobs)]:
            self.stack.enter_context(patch.object(dispatch, name, value))
        self.stack.enter_context(patch.object(dispatch, 'lease_record', return_value={
            'leases': {'C2': ['owner-a', 'owner-b', 'owner-c']}}))

    def job(self, name, account, status, end=None):
        folder = self.jobs / name
        folder.mkdir()
        row = dict(account=account, kernel_ref=account + '/sc203-' + name,
                   status=status, end_utc=end)
        (folder / 'manifest.json').write_text(json.dumps(row))
        (folder / 'kernel-metadata.json').write_text(json.dumps(dict(enable_gpu=False)))
        return folder

    def run_cycle(self, command, collect_only=True):
        with patch.object(dispatch, 'check'), patch.object(dispatch, 'command', side_effect=command), \
                patch.object(dispatch, 'authenticate', side_effect=AssertionError('Parent must not authenticate')), \
                contextlib.redirect_stdout(io.StringIO()) as stream:
            dispatch.cycle(collect_only=collect_only)
        return [json.loads(line) for line in stream.getvalue().splitlines()]

    def test_unreadable_owner_is_preserved_and_another_owner_is_collected(self):
        failed = self.job('c2-a', 'owner-a', 'RUNNING')
        other = self.job('c2-b', 'owner-b', 'RUNNING')
        self.job('c2-c', 'owner-c', 'PREPARED')
        before = (failed / 'manifest.json').read_bytes()
        calls = []

        def command(script, action, relative):
            calls.append((script, action, relative))
            folder = self.root / relative
            if folder == failed:
                raise RuntimeError('Unreadable status')
            self.assertEqual(folder, other)
            row = json.loads((other / 'manifest.json').read_text())
            row['status'] = 'COMPLETE'
            if action == 'collect':
                row['end_utc'] = 'collected'
            (other / 'manifest.json').write_text(json.dumps(row))

        events = self.run_cycle(command)
        self.assertEqual((failed / 'manifest.json').read_bytes(), before)
        self.assertEqual(json.loads((other / 'manifest.json').read_text())['end_utc'], 'collected')
        self.assertEqual([c[1] for c in calls], ['status', 'status', 'collect'])
        self.assertEqual(events[-1]['deferred_reads'], [dict(job='c2-a', action='status')])

    def test_collection_failure_keeps_evidence_pending_and_continues(self):
        failed = self.job('c2-a', 'owner-a', 'COMPLETE')
        other = self.job('c2-b', 'owner-b', 'RUNNING')
        before = (failed / 'manifest.json').read_bytes()
        calls = []

        def command(script, action, relative):
            folder = self.root / relative
            calls.append((action, folder))
            if folder == failed:
                raise RuntimeError('Unreadable output')

        events = self.run_cycle(command)
        self.assertEqual((failed / 'manifest.json').read_bytes(), before)
        self.assertEqual(calls, [('collect', failed), ('status', other)])
        self.assertEqual(events[-1]['deferred_reads'], [dict(job='c2-a', action='collect')])

    def test_admission_fails_closed_after_unknown_status(self):
        self.job('c2-a', 'owner-a', 'RUNNING')
        self.job('c2-b', 'owner-b', 'PREPARED')
        with patch.object(dispatch, 'check'), patch.object(dispatch, 'command', side_effect=RuntimeError) as command:
            with self.assertRaises(RuntimeError):
                dispatch.cycle(collect_only=False)
        self.assertEqual(command.call_count, 1)
        self.assertEqual(command.call_args.args[1], 'status')

    def test_stop_remains_fatal_before_any_api_read(self):
        with patch.object(dispatch, 'check', side_effect=RuntimeError('STOP_C2')), \
                patch.object(dispatch, 'command') as command:
            with self.assertRaisesRegex(RuntimeError, 'STOP_C2'):
                dispatch.cycle(collect_only=True)
        command.assert_not_called()

    def test_status_deadline_and_sanitized_child_error(self):
        args = ('scripts/lanes/c2/job_c2.py', 'status', 'outputs/lanes/c2/jobs/c2-a')
        error = 'HTTPError: private-url sensitive-value\n'
        with patch.object(dispatch.subprocess, 'run', return_value=types.SimpleNamespace(
                returncode=1, stderr=error)) as run, contextlib.redirect_stdout(io.StringIO()) as stream:
            with self.assertRaises(RuntimeError):
                dispatch.command(*args)
        self.assertEqual(run.call_args.args[0], [sys.executable, '-B', *args])
        self.assertEqual(run.call_args.kwargs['timeout'], 120)
        self.assertNotIn('sensitive-value', stream.getvalue())
        self.assertNotIn('private-url', stream.getvalue())
        self.assertEqual(json.loads(stream.getvalue())['exception_type'], 'HTTPError')
        with patch.object(dispatch.subprocess, 'run', side_effect=subprocess.TimeoutExpired('status', 120)):
            with self.assertRaisesRegex(RuntimeError, 'status exceeded 120s'):
                dispatch.command(*args)

    def test_ambiguous_save_is_never_repeated_by_collector(self):
        folder = self.job('c2-a', 'owner-a', 'SUBMITTING')
        before = (folder / 'manifest.json').read_bytes()
        with patch.object(dispatch, 'check'), patch.object(dispatch, 'command') as command:
            dispatch.cycle(collect_only=True)
        command.assert_not_called()
        self.assertEqual((folder / 'manifest.json').read_bytes(), before)


if __name__ == '__main__':
    unittest.main()
