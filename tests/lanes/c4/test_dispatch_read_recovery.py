"""Metadata-only collector regressions: no Kaggle, models, audio or statistics."""
import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/lanes/c4'))
import dispatch_c4 as dispatch


class ReadRecovery(unittest.TestCase):
    def setUp(self):
        scratch = ROOT / '.qa/c4'
        scratch.mkdir(parents=True, exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=scratch)
        self.before = Path.cwd()
        os.chdir(self.temp.name)
        self.addCleanup(self.temp.cleanup)
        self.addCleanup(os.chdir, self.before)
        self.jobs = Path('outputs/lanes/c4/jobs')
        self.jobs.mkdir(parents=True)

    def job(self, name, account, status, end=None):
        path = self.jobs / name
        path.mkdir()
        row = dict(account=account, kernel_ref=account + '/sc203-' + name,
                   status=status, end_utc=end)
        (path / 'manifest.json').write_text(json.dumps(row))
        (path / 'kernel-metadata.json').write_text(json.dumps(dict(enable_gpu=False)))
        return path

    def run_cycle(self, command, collect_only=True):
        with patch.object(dispatch, 'check'), patch.object(dispatch, 'command', side_effect=command), \
                contextlib.redirect_stdout(io.StringIO()) as stream:
            dispatch.cycle(collect_only=collect_only)
        return [json.loads(line) for line in stream.getvalue().splitlines()]

    def test_unreadable_owner_is_preserved_and_another_owner_is_collected(self):
        failed = self.job('c4-a', 'owner-a', 'RUNNING')
        other = self.job('c4-b', 'owner-b', 'RUNNING')
        self.job('c4-c', 'owner-c', 'PREPARED')
        original = (failed / 'manifest.json').read_bytes()
        calls = []

        def command(script, action, folder):
            calls.append((script, action, folder))
            if folder == str(failed):
                raise RuntimeError('Unreadable status')
            self.assertEqual(folder, str(other))
            row = json.loads((other / 'manifest.json').read_text())
            row['status'] = 'COMPLETE'
            if action == 'collect':
                row['end_utc'] = 'collected'
            (other / 'manifest.json').write_text(json.dumps(row))

        events = self.run_cycle(command)
        self.assertEqual((failed / 'manifest.json').read_bytes(), original)
        self.assertEqual(json.loads((other / 'manifest.json').read_text())['end_utc'], 'collected')
        self.assertEqual([c[1] for c in calls], ['status', 'status', 'collect'])
        self.assertEqual(events[-1]['deferred_reads'], [dict(job='c4-a', action='status')])

    def test_collection_failure_keeps_pending_evidence_and_continues(self):
        failed = self.job('c4-a', 'owner-a', 'COMPLETE')
        other = self.job('c4-b', 'owner-b', 'RUNNING')
        original = (failed / 'manifest.json').read_bytes()
        calls = []

        def command(script, action, folder):
            calls.append((action, folder))
            if folder == str(failed):
                raise RuntimeError('Unreadable output')

        events = self.run_cycle(command)
        self.assertEqual((failed / 'manifest.json').read_bytes(), original)
        self.assertEqual(calls, [('collect', str(failed)), ('status', str(other))])
        self.assertEqual(events[-1]['deferred_reads'], [dict(job='c4-a', action='collect')])

    def test_admission_mode_does_not_continue_after_an_unknown_status(self):
        self.job('c4-a', 'owner-a', 'RUNNING')
        self.job('c4-b', 'owner-b', 'PREPARED')
        with patch.object(dispatch, 'check'), patch.object(dispatch, 'command', side_effect=RuntimeError) as command:
            with self.assertRaises(RuntimeError):
                dispatch.cycle(collect_only=False)
        self.assertEqual(command.call_count, 1)
        self.assertEqual(command.call_args.args[1], 'status')

    def test_stop_and_local_integrity_failure_remain_fatal(self):
        with patch.object(dispatch, 'check', side_effect=RuntimeError('STOP_C4')), \
                patch.object(dispatch, 'command') as command:
            with self.assertRaisesRegex(RuntimeError, 'STOP_C4'):
                dispatch.cycle(collect_only=True)
        command.assert_not_called()

    def test_status_process_has_deadline_and_diagnostics_hide_sensitive_fields(self):
        args = ('scripts/lanes/c4/job_c4.py', 'status', 'outputs/lanes/c4/jobs/c4-a')
        error = dict(event='C4_JOB_ERROR', exception_type='HTTPError', http_status=429,
                     automatic_save_retry=False, secret='sensitive-value', url='https://private.invalid/token')
        with patch.object(dispatch.subprocess, 'run', return_value=types.SimpleNamespace(
                returncode=1, stderr=json.dumps(error))) as run, contextlib.redirect_stdout(io.StringIO()) as stream:
            with self.assertRaises(RuntimeError):
                dispatch.command(*args)
        self.assertEqual(run.call_args.args[0], [sys.executable, *args])
        self.assertEqual(run.call_args.kwargs['timeout'], 120)
        self.assertNotIn('sensitive-value', stream.getvalue())
        self.assertNotIn('private.invalid', stream.getvalue())
        self.assertEqual(json.loads(stream.getvalue())['http_status'], 429)
        with patch.object(dispatch.subprocess, 'run', side_effect=subprocess.TimeoutExpired('status', 120)):
            with self.assertRaisesRegex(RuntimeError, 'status exceeded 120s'):
                dispatch.command(*args)


if __name__ == '__main__':
    unittest.main()
