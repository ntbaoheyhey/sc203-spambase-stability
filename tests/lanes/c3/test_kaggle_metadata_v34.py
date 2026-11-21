import sys
import unittest
from contextlib import nullcontext
from importlib.util import find_spec
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch


class KaggleMetadataReads(unittest.TestCase):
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
