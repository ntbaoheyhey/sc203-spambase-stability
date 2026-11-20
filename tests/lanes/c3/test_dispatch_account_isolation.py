"""A collector must not switch Kaggle credentials in its long-lived process."""
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/lanes/c3'))
import dispatch_c3 as dispatch


class CollectorAccountIsolation(unittest.TestCase):
    def setUp(self):
        self.previous = Path.cwd()
        self.tmp = tempfile.TemporaryDirectory(dir=ROOT / 'outputs/lanes/c3')
        os.chdir(self.tmp.name)
        self.paths = []
        for i, account in enumerate(['vanthinhh', 'cementtttt']):
            folder = Path('outputs/lanes/c3/jobs') / ('c3-v33-fixture-' + str(i))
            folder.mkdir(parents=True)
            path = folder / 'manifest.json'
            path.write_text(json.dumps(dict(account=account, kernel_ref=account+'/sc203-c3-v33-fixture-'+str(i), status='RUNNING')))
            (folder / 'kernel-metadata.json').write_text(json.dumps(dict(enable_gpu=True)))
            self.paths.append(path)

    def tearDown(self):
        os.chdir(self.previous)
        self.tmp.cleanup()

    def test_each_owner_poll_uses_a_separate_command(self):
        with patch.object(dispatch, 'guard'), patch.object(dispatch, 'command') as command, \
                patch.object(dispatch, 'read_status', side_effect=AssertionError('In-process authentication forbidden')):
            self.assertTrue(dispatch.cycle(collect_only=True))
        self.assertEqual(command.call_args_list, [unittest.mock.call('scripts/lanes/c3/job_c3.py', 'status', str(p.parent)) for p in self.paths])

    def test_collect_only_failed_poll_preserves_state_and_continues_other_owner(self):
        before = [p.read_bytes() for p in self.paths]
        with patch.object(dispatch, 'guard'), patch.object(dispatch, 'command', side_effect=[RuntimeError('read failed'), None]) as command:
            self.assertTrue(dispatch.cycle(collect_only=True))
        self.assertEqual(command.call_count, 2)
        self.assertTrue(all(call.args[1] == 'status' for call in command.call_args_list))
        self.assertEqual(before, [p.read_bytes() for p in self.paths])

    def test_admitting_dispatcher_still_fails_closed_on_unknown_session(self):
        before = [p.read_bytes() for p in self.paths]
        with patch.object(dispatch, 'guard'), patch.object(dispatch, 'command', side_effect=RuntimeError('read failed')) as command:
            with self.assertRaisesRegex(RuntimeError, 'read failed'):
                dispatch.cycle(collect_only=False)
        self.assertEqual(command.call_count, 1)
        self.assertEqual(before, [p.read_bytes() for p in self.paths])


if __name__ == '__main__':
    unittest.main()
