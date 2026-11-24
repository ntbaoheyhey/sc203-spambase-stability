"""Batch scheduling must preserve completed source groups after a sibling fails."""
import json
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'scripts/lanes/c2'))
import render_segments


class SegmentScheduling(unittest.TestCase):
    def setUp(self):
        self.storage=tempfile.TemporaryDirectory()
        self.addCleanup(self.storage.cleanup)
        self.root=Path(self.storage.name)
        (self.root/'iad-render-runtime').mkdir()
        self.spec=dict(training={'checkpoint_sha256':'a'*64,'steps':2000},kernel_ref='owner/job',
                       code_commit='ref',timeout_s=3600,render_devices=2,segments=[
                           dict(name='a',row_start=0,row_ids=['a1'],n_sources=1),
                           dict(name='b',row_start=1,row_ids=['b1'],n_sources=1)])
        self.calls=[]

    def worker(self,args,working,index):
        dest=Path(args['output'])
        key=dest.name+'1'
        self.calls.append((dest.name,index))
        dest.mkdir()
        (dest/'manifest.json').write_text(json.dumps(dict(checkpoint_sha256='a'*64,checkpoint_step=2000,
                                                          rows=[{'row_id':key,'arm':'IAD'}])))
        (dest/'scoring_request.json').write_text(json.dumps(dict(candidate_arms=['IAD'],
                                                                 items=[{'row_id':key,'source_id':dest.name}])))

    def test_equal_membership_and_distinct_devices(self):
        with patch.object(render_segments,'render_on_device',self.worker):
            report=render_segments.render_segments(self.spec,{'x_source':'s_reencode'},self.root,None,time.monotonic())
        self.assertEqual(report['status'],'COMPLETE_IAD_RENDER')
        self.assertEqual((report['n_sources'], report['n_rows']),(2,2))
        self.assertCountEqual(self.calls,[('a',0),('b',1)])

    def test_failed_group_retains_sibling(self):
        def fail_one(args,working,index):
            if index==0:
                raise RuntimeError('worker failure')
            self.worker(args,working,index)
        with patch.object(render_segments,'render_on_device',fail_one),self.assertRaises(RuntimeError):
            render_segments.render_segments(self.spec,{'x_source':'s_reencode'},self.root,None,time.monotonic())
        snapshot=json.loads((self.root/'iad-render-runtime/progress.json').read_text())
        self.assertEqual([s['name'] for s in snapshot['segments']],['b'])
        self.assertEqual(snapshot['x_source'],'s_reencode')
