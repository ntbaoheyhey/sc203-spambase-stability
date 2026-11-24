"""Generated metadata/process controls; no official scores or model calls."""
import contextlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from v16_watch import Watcher, lock, read, write


class WatchTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='v16-watch-fixture-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.out = self.root / 'outputs/fixture'
        self.config = dict(output_root='outputs/fixture', processes={
            'fixed':dict(pid=99999999, signature='fake-fixed'),
            'validation':dict(pid=99999998, signature='fake-val')},
            s2_command=[sys.executable, '-c', "from pathlib import Path; p=Path('dummy-count'); p.write_text(p.read_text()+'x' if p.exists() else 'x')"],
            s2_signature='dummy-count', push_wake=False)
        self.watcher = Watcher(self.root, self.config, fixture=True)

    def complete(self):
        write(self.out / 'b1-official-fixed/attempts/0000/result.json', dict(
            status='SCORES_COMPLETE_ANALYSIS_PENDING', completed_samples=1400, expected_samples=1400), exclusive=True)

    def wait_dummy(self):
        deadline=time.monotonic()+5
        while time.monotonic()<deadline and not (self.root/'dummy-count').exists():
            time.sleep(.02)
        self.assertTrue((self.root/'dummy-count').exists())

    def test_once_even_after_restart(self):
        self.complete()
        self.assertTrue(self.watcher.tick())
        self.wait_dummy()
        self.assertFalse(self.watcher.launch_s2(self.watcher.completed_fixed()))
        restarted=Watcher(self.root,self.config,fixture=True)
        restarted.tick()
        time.sleep(.1)
        self.assertEqual((self.root/'dummy-count').read_text(),'x')
        self.assertTrue((self.out/'watch/s2-intent.json').exists())
        self.assertEqual(len((self.root/'docs/v16/WATCH_STATUS.md').read_text().splitlines()),10)

    def test_stop_prevents_launch(self):
        self.complete();(self.root/'STOP').touch()
        self.assertFalse(self.watcher.tick())
        self.assertFalse((self.out/'watch/s2-intent.json').exists())
        self.assertFalse((self.root/'dummy-count').exists())
        self.assertEqual(json.loads((self.out/'watch/status.jsonl').read_text())['watcher_status'],'STOPPED_ROOT_STOP')

    def test_clean_stop_preserves_no_launch(self):
        self.complete();(self.out/'watch/STOP_WATCHER').touch()
        self.assertFalse(self.watcher.tick())
        self.assertFalse((self.out/'watch/s2-intent.json').exists())

    def test_partial_receipt_refuses(self):
        write(self.out/'b1-official-fixed/attempts/0000/result.json',dict(status='PARTIAL',completed_samples=1399,expected_samples=1400),exclusive=True)
        self.watcher.tick()
        self.assertFalse((self.out/'watch/s2-intent.json').exists())

    def test_existing_official_intent_refuses(self):
        self.complete()
        write(self.out/'b1-official-analysis/attempts/0000/intent.json',{},exclusive=True)
        self.watcher.tick()
        self.assertFalse((self.root/'dummy-count').exists())

    def test_failed_spawn_not_retried(self):
        self.complete()
        valid_command = list(self.config['s2_command'])
        self.watcher.config['s2_command']=['missing-v16-fixture-command']
        self.watcher.tick()
        self.assertTrue((self.out/'watch/s2-intent.json').exists())
        self.assertTrue(list((self.root/'docs/v16/watch').glob('WAKE_CODEX_S2_LAUNCH_REFUSED_*')))
        self.watcher.config['s2_command']=valid_command
        self.watcher.tick()
        self.assertFalse((self.root/'dummy-count').exists())

    def test_publication_mutex_exclusive(self):
        with lock(self.out/'local-only/watch/git-publication.lock'):
            with self.assertRaises(BlockingIOError):
                with lock(self.out/'local-only/watch/git-publication.lock'):
                    pass

    def test_exit_stall_and_disk_flags(self):
        self.watcher.tick()
        self.assertTrue(list((self.root/'docs/v16/watch').glob('WAKE_CODEX_EXIT_fixed_*')))
        self.watcher.state['changed_at']['fixed']=time.time()-2800
        from collections import namedtuple
        disk=namedtuple('Disk','total used free')(30*2**30,15*2**30,15*2**30)
        with patch('v16_watch.process_alive',return_value=True),patch('v16_watch.shutil.disk_usage',return_value=disk):
            self.watcher.tick()
        self.assertIn('STALL_fixed',self.watcher.state['events'])
        self.assertIn('LOW_DISK',self.watcher.state['events'])

    def test_v18_disables_launch_even_without_prior_intent(self):
        self.complete()
        self.config['s2_auto_launch'] = False
        self.watcher.tick()
        self.assertFalse(self.watcher.launch_s2(self.watcher.completed_fixed()))
        self.assertFalse((self.out/'watch/s2-intent.json').exists())
        self.assertFalse((self.root/'dummy-count').exists())

    def test_v18_never_reads_blinded_s2_result(self):
        self.complete()
        self.config.update(s2_auto_launch=False, blind_s2_results=True)
        result = self.out/'b1-official-analysis/attempts/0000/result.json'
        write(result, dict(status='FORBIDDEN_TO_READ', scientific_values='fixture'))
        original = read
        def permitted(path):
            if Path(path) == result:
                raise AssertionError('Blinded S2 result was opened')
            return original(path)
        with patch('v16_watch.read', side_effect=permitted):
            self.assertTrue(self.watcher.tick())
        self.assertIn('BLINDED_V18', (self.root/'docs/v16/WATCH_STATUS.md').read_text())
        self.assertNotIn('S2_FINISHED', self.watcher.state['events'])

    def test_v18_process_registry_updates_without_second_watcher(self):
        self.config.update(s2_auto_launch=False,
                           process_registry='outputs/fixture/watch/v18-processes.json')
        path = self.root/self.config['process_registry']
        write(path, dict(processes={'validation':dict(pid=12345, signature='v18-controller')}))
        with patch('v16_watch.process_alive', return_value=True) as probe:
            first = self.watcher.snapshot()
            probe.assert_any_call(12345, 'v18-controller')
        self.assertEqual(first['pids']['validation'], 12345)
        write(path, dict(processes={'validation':dict(pid=12346, signature='v18-controller')}))
        with patch('v16_watch.process_alive', return_value=True):
            second = self.watcher.snapshot()
        self.assertEqual(second['pids']['validation'], 12346)

    def test_v18_rejects_nonportable_process_registry(self):
        self.config['process_registry'] = '../outside.json'
        with self.assertRaises(ValueError):
            self.watcher.snapshot()

    def test_remote_stall_is_status_only(self):
        row=dict(ref='aajayagh/invented',status='RUNNING')
        self.watcher.remote_stalls([row], now=100)
        self.watcher.remote_stalls([row], now=2799)
        self.assertNotIn('KAGGLE_STALL_invented', self.watcher.state['events'])
        self.watcher.remote_stalls([row], now=2800)
        self.assertIn('KAGGLE_STALL_invented', self.watcher.state['events'])
        self.assertFalse((self.root/'dummy-count').exists())

    def test_remote_transition_resets_observation(self):
        self.watcher.remote_stalls([dict(ref='aajayagh/invented',status='QUEUED')], now=100)
        self.watcher.remote_stalls([dict(ref='aajayagh/invented',status='RUNNING')], now=2700)
        self.watcher.remote_stalls([dict(ref='aajayagh/invented',status='COMPLETE')], now=6000)
        self.assertNotIn('KAGGLE_STALL_invented', self.watcher.state['events'])


if __name__=='__main__':
    stream=io.StringIO()
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(WatchTests)
    result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
    print(stream.getvalue())
    receipt=dict(status='PASS' if result.wasSuccessful() else 'FAIL',tests=result.testsRun,
        failures=len(result.failures),errors=len(result.errors),official_metric_calls=0,new_gpu_hours=0,
        scope='Temporary fake PIDs and completion receipts; dummy subprocess only')
    if len(sys.argv)==2:
        write(sys.argv[1],receipt,exclusive=True)
    print(json.dumps(receipt))
    raise SystemExit(0 if result.wasSuccessful() else 1)
