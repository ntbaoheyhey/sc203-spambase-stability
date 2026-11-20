"""Admission metadata guards only; no audio, metric or numerical fixtures."""
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch, MagicMock

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts/v25'))
import account_pool as pool
from live_capacity import live_capacity
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'tools'))
from precommit_integrity import text_findings


class AdmissionTests(unittest.TestCase):
    def test_prompt_placeholder_does_not_allow_real_host_paths(self):
        prefix = '/'+'Users/'
        self.assertEqual(text_findings(('`'+prefix+'...`').encode()), [])
        self.assertEqual(text_findings((prefix+'someone/file').encode()), ['absolute_path'])

    def test_new_owner_stays_in_current_c1_lease(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); lease=root/'leases.json'; ready=root/'pool.json'
            lease.write_text(json.dumps(dict(authority='C1',version=1,
                leases=dict(C1=['nthkhanh'],C2=['doanemily'],C3=['vanthinhh']),c1_residual=[])))
            ready.write_text(json.dumps(dict(accounts={a:dict(status='READY',bootstrap_pass=True,
                gpu_quota=dict(available_hours=h)) for a,h in [('nthkhanh',1),('doanemily',30)]})))
            with patch.multiple(pool,ROOT=root,LANES=root,LEASES=lease,POOL=ready):
                self.assertEqual(pool.choose_account(fallback='nthkhanh'),'nthkhanh')
                with self.assertRaises(AssertionError):pool.choose_account(fallback='doanemily')
                data=json.loads(lease.read_text());data['version']=2
                data['leases']['C1'],data['leases']['C2']=data['leases']['C2'],data['leases']['C1']
                lease.write_text(json.dumps(data))
                self.assertEqual(pool.ready_accounts(),['doanemily'])
                (root/'STOP_C1').touch()
                with self.assertRaises(AssertionError):pool.choose_account(fallback='doanemily')

    def test_live_inventory_counts_queued_and_untracked_jobs(self):
        api=MagicMock()
        refs=['nthkhanh/sc203-c1-known','nthkhanh/sc203-c3-untracked','nthkhanh/unrelated']
        api.kernels_list.side_effect=[[SimpleNamespace(ref=r) for r in refs],[]]
        api.kernels_status.return_value=SimpleNamespace(status=SimpleNamespace(name='QUEUED'))
        api.build_kaggle_client.return_value.__enter__.return_value.kernels.kernels_api_client.get_kernel.return_value=SimpleNamespace(metadata=SimpleNamespace(enable_gpu=False,enable_tpu=False))
        observed=live_capacity('nthkhanh',api)
        self.assertEqual((observed['cpu'],observed['gpu']),(3,1))
        self.assertEqual(observed['out_of_scope_active_count'],1)
        self.assertNotIn('unrelated',json.dumps(observed))
        self.assertEqual(api.kernels_list.call_count,2)

    def test_c4_transfer_is_excluded_and_residual_is_exact(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); lease=root/'leases.json'; ready=root/'pool.json'
            data=dict(authority='C1',version=2,leases=dict(C1=['nthkhanh'],C2=['doanemily'],
                C3=['vanthinhh'],C4=['khanhvyk']),c1_residual=[])
            lease.write_text(json.dumps(data))
            ready.write_text(json.dumps(dict(accounts={a:dict(status='READY',bootstrap_pass=True,
                gpu_quota=dict(available_hours=30)) for a in ['nthkhanh','khanhvyk']})))
            with patch.multiple(pool,ROOT=root,LANES=root,LEASES=lease,POOL=ready):
                self.assertEqual(pool.ready_accounts(),['nthkhanh'])
                self.assertEqual(pool.ready_accounts(lane='C4'),['khanhvyk'])
                with self.assertRaises(AssertionError):pool.c1_guard('khanhvyk')
                ref='khanhvyk/sc203-c1-existing'
                data['c1_residual']=[dict(account='khanhvyk',kernel_ref=ref)]
                lease.write_text(json.dumps(data))
                self.assertEqual(pool.c1_guard('khanhvyk',ref)['version'],2)
                with self.assertRaises(AssertionError):pool.c1_guard('khanhvyk','khanhvyk/sc203-new')
                data['leases']['C1'].append('khanhvyk');lease.write_text(json.dumps(data))
                with self.assertRaises(AssertionError):pool.lease_record()


if __name__ == '__main__':unittest.main()
