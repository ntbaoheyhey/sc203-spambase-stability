import json
import sys
import unittest
from contextlib import nullcontext
from importlib.util import find_spec
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch


class KaggleMetadataReads(unittest.TestCase):
    def test_ranges_stop_before_the_first_embedding_value(self):
        root = Path(__file__).resolve().parents[3]
        with patch.object(sys,'path',[str(root/'scripts/lanes/c3'),*sys.path]):
            from recover_blend_scalars_v34 import scalar_prefix
        def line(component,value):
            row=dict(row_id='1234567_deg1',source_id='1234567',arm='BLEND_01',component=component,
                     plan_id='a'*64,values={component:value})
            return (json.dumps(row)+'\n').encode()
        scalar = line('pq',2.25)*4 + line('visqol',3.6)*5
        vector = line('clap',[1.25]*512)
        blob = scalar+vector
        first_vector_value = len(scalar)+vector.index(b'[1.25')
        def read(start,end):
            self.assertLessEqual(end,first_vector_value)
            return blob[start:end]
        self.assertEqual(scalar_prefix(read,len(blob),6,160,95),(scalar,len(vector)))
        self.assertEqual(scalar_prefix(lambda s,e:scalar[s:e],len(scalar),6,160,95),(scalar,0))
        partial = scalar + line('visqol',3.5)[:70]
        self.assertEqual(scalar_prefix(lambda s,e:partial[s:e],len(partial),6,160,95),(scalar,70))

    def test_failed_e3_checkpoint_keeps_flushed_scalar_rows(self):
        root = Path(__file__).resolve().parents[3]
        with patch.object(sys,'path',[str(root/'scripts/lanes/c3'),*sys.path]):
            from devfit32_inputs_v34 import E3_VISQOL_PLAN, e3_visqol_rows
        members = {'a':{'source_id':'s'}}
        manifest = dict(plan_id=E3_VISQOL_PLAN, status='PARTIAL', split_lock='lock', requested=10, complete=1)
        first = dict(row_id='a',source_id='s',arm='IAD_SONIC_w0250',plan_id=E3_VISQOL_PLAN,
                     component='visqol',values={'visqol':4.})
        second = dict(first,arm='IAD_SONIC_w0500')
        rows = e3_visqol_rows(map(json.dumps,(first,second)),manifest,members,'lock')
        self.assertEqual(rows,[['a','IAD_SONIC_w0250',4.],['a','IAD_SONIC_w0500',4.]])
        for bad in (first,dict(second,component='clap'),dict(second,values={'clap':[2.]}),
                    dict(second,extra=[1.]),dict(second,source_id='other')):
            with self.assertRaises(ValueError):
                e3_visqol_rows(map(json.dumps,(first,bad)),manifest,members,'lock')

    def test_timeout_is_scoped_to_the_read_connection(self):
        root=Path(__file__).resolve().parents[3]
        with patch.object(sys,'path',[str(root/'scripts/lanes/c3'),*sys.path]):
            from kaggle_access import metadata_client
        send=Mock()
        session=SimpleNamespace(send=send)
        client=SimpleNamespace(http_client=lambda:SimpleNamespace(_session=session))
        api=SimpleNamespace(build_kaggle_client=lambda:nullcontext(client))
        with self.assertRaises(ValueError), metadata_client(api):
            session.send('status',stream=False)
            send.assert_called_with('status',timeout=(10,35),stream=False)
            session.send('other',timeout=5)
            send.assert_called_with('other',timeout=5)
            raise ValueError('operation interrupted')
        self.assertIs(session.send,send)

    @unittest.skipUnless(find_spec('kagglesdk'),'uses the pinned Kaggle SDK environment')
    def test_inventory_counts_queued_and_keeps_unrelated_identifiers_private(self):
        root=Path(__file__).resolve().parents[3]
        with patch.object(sys,'path',[str(root/'scripts/lanes/c3'),*sys.path]):
            import live_capacity
        owner='owner'
        states={'sc203-c3-finished':'COMPLETE','sc203-c3-cpu':'RUNNING',
                'sc203-c3-gpu':'QUEUED','unrelated':'RUNNING'}
        pages=[]
        def listing(req):
            pages.append((req.user,req.group.name,req.page,req.page_size))
            refs=[owner+'/'+slug for slug in states]+['foreign/another'] if req.page==1 else []
            return SimpleNamespace(kernels=[SimpleNamespace(ref=r) for r in refs])
        service=Mock()
        service.list_kernels.side_effect=listing
        service.get_kernel_session_status.side_effect=lambda req:SimpleNamespace(status=SimpleNamespace(name=states[req.kernel_slug]))
        service.get_kernel.side_effect=lambda req:SimpleNamespace(metadata=SimpleNamespace(
            enable_gpu=req.kernel_slug=='sc203-c3-gpu',enable_tpu=False))
        client=SimpleNamespace(kernels=SimpleNamespace(kernels_api_client=service))
        with patch.object(live_capacity,'metadata_client',return_value=nullcontext(client)):
            result=live_capacity.live_capacity(owner,object(),sleep=lambda _:None,clock=lambda:0)
        self.assertEqual(pages,[(owner,'PROFILE',1,100),(owner,'PROFILE',2,100)])
        self.assertEqual((result['inventory_count'],result['cpu'],result['gpu'],result['out_of_scope_active_count']),(4,2,2,1))
        self.assertEqual({r['status'] for r in result['active']},{'QUEUED','RUNNING'})
        self.assertEqual(service.get_kernel.call_count,2)
        self.assertNotIn('unrelated',str(result))
