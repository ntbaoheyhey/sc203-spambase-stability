import io
import json
import runpy
import sys
import unittest
from contextlib import nullcontext, redirect_stdout
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory, TemporaryFile
from types import SimpleNamespace
from unittest.mock import Mock, patch


class KaggleMetadataReads(unittest.TestCase):
    def test_terminal_ablation_collection_preserves_available_tables_and_reports_missing_ones(self):
        scripts = Path(__file__).resolve().parents[3]/'scripts/lanes/c3'
        launcher = scripts/'refresh_scores_v34.py'
        owner, name = 'fixture', 'sc203-c3-v34-ablations-test'
        table = 'matched_lsd_visqol.csv'
        args = [str(launcher),'collect',owner,name,'--ablation-batch','fixture/sc203-c3-v34-input',
                '--fad','--ablation-fad-k4','--matched-lsd-visqol']
        entries = [SimpleNamespace(file_name='devfit32/'+table,url='fixture-csv'),
                   SimpleNamespace(file_name='devfit32/fad_draws.npz',url='fixture-private-draws')]
        api = Mock()
        with patch.object(sys,'path',[str(scripts),*sys.path]), TemporaryDirectory() as tmp:
            import devfit32_inputs_v34
            import kaggle_v34
            target = Path(tmp)/'devfit32_v34'/name/table
            payload = b'scope,metric\nFOCUS_union,visqol\n'
            with (patch.object(sys,'argv',args), patch.object(devfit32_inputs_v34,'OUT',Path(tmp)),
                  patch.object(kaggle_v34,'guard'), patch.object(kaggle_v34,'authenticate',return_value=api),
                  patch.object(kaggle_v34,'output_pages',return_value=[SimpleNamespace(files=entries)]),
                  patch('requests.get',return_value=Mock(content=payload)) as fetch):
                api.kernels_status.return_value.status.name = 'RUNNING'
                runpy.run_path(str(launcher),run_name='__main__')
                fetch.assert_not_called()
                api.kernels_status.return_value.status.name = 'ERROR'
                with redirect_stdout(io.StringIO()) as log:
                    runpy.run_path(str(launcher),run_name='__main__')
                self.assertEqual(target.read_bytes(),payload)
                self.assertIn('frozen_ablation_fad_k4.csv', log.getvalue())
                fetch.assert_called_once_with('fixture-csv',timeout=90)
                api.kernels_status.return_value.status.name = 'COMPLETE'
                with self.assertRaisesRegex(RuntimeError,'Missing output tables'):
                    runpy.run_path(str(launcher),run_name='__main__')
                api.kernels_status.return_value.status.name = 'CANCELLED'
                entries.clear()
                with self.assertRaisesRegex(RuntimeError,'Missing output tables'):
                    runpy.run_path(str(launcher),run_name='__main__')
                self.assertEqual(target.read_bytes(),payload)

    @unittest.skipUnless(find_spec('kagglesdk'),'uses the pinned Kaggle SDK environment')
    def test_cross_account_c3_input_is_private_and_save_runs_as_consumer(self):
        root = Path(__file__).resolve().parents[3]
        same_lane = 'producer/sc203-c3-v34-components'
        sources = [same_lane,'consumer/sc203-c3-v34-own','producer/sc203-c3-v33-legacy','another/sc203-c2-render']
        owner = 'consumer'
        first, restored, service = Mock(), Mock(), Mock()
        service.save_kernel.return_value = SimpleNamespace(error=None,invalid_kernel_sources=[],
                invalid_dataset_sources=[],ref='private-result',version_number=1)
        client = SimpleNamespace(kernels=SimpleNamespace(kernels_api_client=service))
        restored.build_kaggle_client.return_value = nullcontext(client)
        with patch.object(sys,'path',[str(root/'scripts/lanes/c3'),*sys.path]):
            import kaggle_v34
            with (TemporaryFile() as lock, patch.object(Path,'open',return_value=lock),
                  patch.object(kaggle_v34,'guard',return_value={'leases':{'C3':['producer',owner]}}),
                  patch.object(kaggle_v34,'exact_ref_before_submit',return_value=(None,{})),
                  patch.object(kaggle_v34,'live_capacity',return_value={'cpu':0,'gpu':0}),
                  patch.object(kaggle_v34,'quota',return_value={'available_hours':10}),
                  patch.object(kaggle_v34,'authenticate',side_effect=[first,restored]) as auth,
                  patch('account_pool_c3.grant_inputs') as grant):
                kaggle_v34.submit(owner,'sc203-c3-v34-analysis','print(1)',kernels=iter(sources))
        grant.assert_called_once_with([owner],kernels=[same_lane])
        self.assertEqual([call.args for call in auth.call_args_list],[(owner,),(owner,)])
        first.build_kaggle_client.assert_not_called()
        request, = service.save_kernel.call_args.args
        self.assertEqual(request.slug,owner+'/sc203-c3-v34-analysis')
        self.assertEqual(request.text,'print(1)')
        self.assertEqual(list(request.kernel_data_sources),sources)
        self.assertTrue(request.is_private)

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
