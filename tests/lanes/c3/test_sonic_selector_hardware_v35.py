"""The separate C1-180 timing release checks allocation before entering the frozen PR5 worker."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'src/lanes/c3'))
from sonic_selector_timing_v35 import timed_render


class TimingAllocation(unittest.TestCase):
    def test_allocation_is_observed_before_render(self):
        spec=dict(ref='owner/timing',role='separator_selection',image='pinned',items=list(range(168)))
        for driver,visible,allowed in [(['Tesla T4']*2,['Tesla T4']*2,True),
                                       (['Tesla T4'],['Tesla T4'],False),
                                       (['Tesla T4']*2,['Tesla T4'],False),
                                       (['Tesla T4','P100'],['Tesla T4','P100'],False)]:
            with self.subTest(driver=driver,visible=visible), TemporaryDirectory() as folder:
                dest=Path(folder)/'selector_pr5'
                render=Mock()
                timed_render(spec,dest,render,lambda:(driver,visible))
                self.assertEqual(render.called,allowed)
                check=json.loads((dest/'hardware_check.json').read_bytes())
                self.assertEqual(check['started_pr5'],allowed)
                self.assertEqual((check['driver_devices'],check['cuda_devices']),(driver,visible))
                self.assertEqual(check['requested_rows'],168)

    def test_unreadable_driver_never_starts_model(self):
        with TemporaryDirectory() as folder:
            dest=Path(folder)/'selector_pr5'
            render=Mock()
            timed_render(dict(ref='owner/r2',role='separator_selection',image='pin',items=[]),
                         dest,render,Mock(side_effect=FileNotFoundError))
            render.assert_not_called()
            self.assertEqual(json.loads((dest/'hardware_check.json').read_bytes())['status'],'UNVERIFIED')
