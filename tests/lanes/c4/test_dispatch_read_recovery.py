"""Metadata-only collector regressions: no Kaggle, models, audio or statistics."""
import contextlib
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import types
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/lanes/c4'))
import dispatch_c4 as dispatch
import ext_blend_job_v35 as blend
import job_c4 as job
import launch_devfit_v34 as launcher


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

    def blend_job(self, status):
        folder = self.job('c4-v35-val-blend-v005-fixture', 'hoangan269', status)
        Path('.qa/c4').mkdir(parents=True)
        source = b'print("BLEND fixture")\n'
        (folder / 'run.py').write_bytes(source)
        path = folder / 'manifest.json'
        fields = json.loads(path.read_text())
        digest = hashlib.sha256(source).hexdigest()
        fields.update(authority={'phase': 'v35-val-blend'}, script_sha256=digest,
                      result_path='c4-val-blend/result.json', collect_roots=['c4-val-blend'],
                      collect_paths=['c4-val-blend/result.json', 'c4-val-blend/manifest.json'])
        path.write_text(json.dumps(fields))
        return folder, dict(private=True, source_sha256=digest, version=1, id=501)

    def test_poll_overlapping_submission_keeps_the_accepted_identity(self):
        folder, remote = self.blend_job('SUBMITTING')
        path = folder / 'manifest.json'
        initial_read = threading.Event()
        submitted = threading.Event()
        submitting_thread = threading.get_ident()
        read_json = job.read_json
        polls = []

        def observe_read(file):
            row = read_json(file)
            if Path(file) == path and threading.get_ident() != submitting_thread:
                initial_read.set()
            return row

        def poll_status(*_):
            self.assertTrue(submitted.wait(5))
            return 'QUEUED'

        with ThreadPoolExecutor(max_workers=1) as pool, contextlib.ExitStack() as fixtures:
            def existing(*_):
                polls.append(pool.submit(job.main))
                self.assertTrue(initial_read.wait(5))
                return 'RUNNING', {}

            fixtures.enter_context(patch.object(sys, 'argv', ['job_c4.py', 'status', str(folder)]))
            fixtures.enter_context(patch.object(job, 'check_local'))
            fixtures.enter_context(patch.object(job, 'authenticate'))
            fixtures.enter_context(patch.object(job, 'read_json', side_effect=observe_read))
            fixtures.enter_context(patch.object(job, 'read_status', side_effect=poll_status))
            fixtures.enter_context(patch.object(launcher, 'c4_guard'))
            fixtures.enter_context(patch.object(launcher, 'authenticate'))
            fixtures.enter_context(patch.object(launcher, 'exact_ref_before_submit', side_effect=existing))
            fixtures.enter_context(patch('ext_blend_job_v35.validate_job'))
            fixtures.enter_context(patch('account_pool_c4.metadata', return_value=remote))
            try:
                launcher.submit(folder)
            finally:
                submitted.set()
            polls[0].result(timeout=5)
        saved = read_json(path)
        self.assertEqual((saved['status'], saved['version'], saved['kernel_id']), ('QUEUED', 1, 501))

    def test_collect_recovers_missing_identity_only_from_the_matching_private_v1(self):
        folder, remote = self.blend_job('COMPLETE')
        path = folder / 'manifest.json'
        original = path.read_bytes()
        relative = 'c4-val-blend/result.json'
        payload = json.dumps(dict(status='COMPLETE_C4_BLEND_GRID', wall_s=2.5)).encode()
        page = types.SimpleNamespace(log='', files=[types.SimpleNamespace(file_name=name)
                                     for name in (relative, 'c4-val-blend/fixture/a005.wav')])
        response = types.SimpleNamespace(raise_for_status=lambda: None, iter_content=lambda chunk_size: [payload])
        with patch.object(sys, 'argv', ['job_c4.py', 'collect', str(folder)]), \
                patch.object(job, 'check_local'), patch.object(job, 'authenticate') as authenticate, \
                patch.object(job, 'read_status', return_value='COMPLETE'), \
                patch.object(job, 'output_pages', return_value=[page]) as listing, \
                patch.object(blend, 'versioned_output', return_value=contextlib.nullcontext(response)) as download, \
                patch('account_pool_c4.metadata') as metadata, patch('ext_blend_job_v35.deliver') as deliver:
            for mismatch in ({'version': 2}, {'source_sha256': '0' * 64}, {'private': False}):
                with self.subTest(mismatch=mismatch):
                    metadata.return_value = dict(remote, **mismatch)
                    with self.assertRaises(ValueError):
                        job.main()
                    self.assertEqual(path.read_bytes(), original)
                    deliver.assert_not_called()
                    listing.assert_not_called()
            metadata.return_value = remote
            job.main()
            ref = json.loads(original)['kernel_ref']
            metadata.assert_called_with(authenticate.return_value, 'kernel', ref)
            download.assert_called_once_with(authenticate.return_value, ref, 1, relative)
            self.assertEqual((folder / 'collected' / relative).read_bytes(), payload)
            deliver.assert_called_once()
            handed_off = deliver.call_args.args[1]
            self.assertEqual((handed_off['kernel_ref'], handed_off['version'], handed_off['kernel_id']),
                             (ref, 1, 501))
            self.assertEqual(job.read_json(path), handed_off)
            self.assertTrue(handed_off['end_utc'])
            path.write_bytes(original)
            deliver.reset_mock()
            self.assertTrue(blend.deliver_collected(folder))
            self.assertEqual(deliver.call_args.args[1], job.read_json(path))
            deliver.assert_called_once()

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
