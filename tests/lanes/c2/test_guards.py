"""Metadata-only guard tests; no audio, model, metric, or network work on Mac."""
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/'scripts/lanes/c2'))
import account_pool_c2 as pool
import authority_c2 as authority
import dispatch_c2 as dispatcher
import dispatch_io_c2 as io
import job_c2 as job
import live_capacity_c2 as capacity
import budget_c2 as budget


class GuardTests(unittest.TestCase):
    def test_k0_runtime_requires_explicit_hashed_bootstrap(self):
        row=dict(runtime_transport='k0-individual-wheels',
                 runtime_bootstrap_path='scripts/lanes/c2/k0_wheel_runtime.py',
                 inputs=[{'ref':'scripts/lanes/c2/k0_wheel_runtime.py'},
                         {'ref':'outputs/lanes/c2/v33_runtime.json'}])
        authority.validate_iad_runtime(row,{'dataset_sources':[]})
        with self.assertRaises(AssertionError):
            authority.validate_iad_runtime(row,{'dataset_sources':['unrelated/data']})
        row['inputs'].pop()
        with self.assertRaises(AssertionError):
            authority.validate_iad_runtime(row,{'dataset_sources':[]})

    def test_unknown_runtime_and_changed_archive_rejected(self):
        with self.assertRaises(AssertionError):
            authority.validate_iad_runtime({'runtime_transport':'latest-pypi'},{})
        with self.assertRaises(AssertionError):
            authority.validate_iad_runtime({'offline_wheels_ref':'unknown/wheels'},
                                           {'dataset_sources':['unknown/wheels']})

    def setUp(self):
        fixtures = ROOT/'outputs/lanes/c2/test-fixtures'
        fixtures.mkdir(parents=True, exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=fixtures)
        self.root = Path(self.temp.name)
        self.lanes = self.root/'coordination'
        self.lanes.mkdir()
        self.lease_path = self.lanes/'ACCOUNT_LEASES.json'
        self.record = dict(version=1, authority='C1', leases={
            'C1':['aajayagh'], 'C2':['sirvesta128'], 'C3':['vanthinhh']}, c1_residual=[])
        self.lease_path.write_text(json.dumps(self.record))
        self.patches = [patch.object(pool, 'ROOT', self.root),
            patch.object(pool, 'LANES', self.lanes), patch.object(pool, 'LEASES', self.lease_path)]
        for item in self.patches:
            item.start()

    def tearDown(self):
        for item in reversed(self.patches):
            item.stop()
        self.temp.cleanup()

    def test_other_lane_account_rejected(self):
        with self.assertRaises(AssertionError):
            pool.c2_guard('aajayagh', 'aajayagh/sc203-c2-test')

    def test_other_lane_kernel_prefix_rejected(self):
        with self.assertRaises(AssertionError):
            pool.c2_guard('sirvesta128', 'sirvesta128/sc203-v29-test')

    def test_lease_is_reread_after_transfer(self):
        pool.c2_guard('sirvesta128', 'sirvesta128/sc203-c2-test')
        self.record['leases']['C1'].append(self.record['leases']['C2'].pop())
        self.record['version'] = 2
        self.lease_path.write_text(json.dumps(self.record))
        with self.assertRaises(AssertionError):
            pool.c2_guard('sirvesta128', 'sirvesta128/sc203-c2-test')

    def test_only_existing_c2_stop_files_stop(self):
        for name in ['STOP_ALL', 'STOP_C2']:
            path = self.lanes/name
            path.write_text('')
            with self.assertRaises(AssertionError):
                pool.c2_guard()
            path.unlink()
        (self.lanes/'STOP_C1').write_text('')
        pool.c2_guard()
        (self.root/'STOP').write_text('')
        with self.assertRaises(AssertionError):
            pool.c2_guard()

    def test_duplicate_leases_rejected(self):
        self.record['leases']['C3'].append('sirvesta128')
        self.lease_path.write_text(json.dumps(self.record))
        with self.assertRaises(AssertionError):
            pool.c2_guard()

    def test_new_c4_lane_is_included_in_duplicate_detection(self):
        self.record['leases']['C4'] = ['khanhvyk']
        self.lease_path.write_text(json.dumps(self.record))
        pool.c2_guard()
        self.record['leases']['C4'].append('sirvesta128')
        self.lease_path.write_text(json.dumps(self.record))
        with self.assertRaises(AssertionError):
            pool.c2_guard()

    def test_missing_shared_iam_lock_is_not_created(self):
        with patch.object(pool, 'IAM_LOCKS', self.root):
            with self.assertRaises(AssertionError):
                pool.iam_lock_path('dataset', 'aajayagh/sc203-fixture')
        self.assertEqual(list(self.root.glob('*.lock')), [])

    def test_shared_iam_lock_identity_and_bytes_are_preserved(self):
        import hashlib
        import fcntl
        ref = 'aajayagh/sc203-fixture'
        key = hashlib.sha256(('dataset:'+ref).encode()).hexdigest()[:20]
        path = self.root/(key+'.lock')
        path.write_text('canonical')
        before = path.stat().st_ino
        with patch.object(pool, 'IAM_LOCKS', self.root):
            with pool.iam_lock_path('dataset', ref).open('r') as lock:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        self.assertEqual(path.stat().st_ino, before)
        self.assertEqual(path.read_text(), 'canonical')

    def test_folder_escape_and_c1_job_rejected(self):
        for path in ['outputs/v25/jobs/c2-fixture', 'outputs/lanes/c2/jobs/../../outside',
                     'outputs/lanes/c2/jobs/not-c2']:
            with self.assertRaises(AssertionError):
                job.validate_folder(ROOT, path)
        self.assertEqual(job.validate_folder(ROOT, 'outputs/lanes/c2/jobs/c2-fixture'),
                         Path('outputs/lanes/c2/jobs/c2-fixture'))

    def fixture(self, status='PREPARED', purpose='bootstrap'):
        folder = self.root/'outputs/lanes/c2/jobs/c2-fixture'
        folder.mkdir(parents=True, exist_ok=True)
        row = dict(account='sirvesta128', kernel_ref='sirvesta128/sc203-c2-fixture',
                   status=status, lane='C2', purpose=purpose, data_scope='NONE', inputs=[])
        metadata = dict(id=row['kernel_ref'], title='sc203-c2-fixture', is_private=True, enable_gpu=False,
                        dataset_sources=[], kernel_sources=[], competition_sources=[])
        (folder/'manifest.json').write_text(json.dumps(row))
        (folder/'kernel-metadata.json').write_text(json.dumps(metadata))
        return folder, row, metadata

    def test_science_locked_before_prereg(self):
        folder, row, _ = self.fixture(purpose='dev-inference')
        with self.assertRaises(AssertionError):
            authority.admission(self.root, folder, row)

    def test_local_cpu_readiness_without_inherited_pool_row(self):
        pool_file = self.root/'pool.json'
        pool_file.write_text(json.dumps(dict(accounts={})))
        local = self.root/'outputs/lanes/c2/account_readiness.json'
        local.parent.mkdir(parents=True, exist_ok=True)
        local.write_text(json.dumps(dict(accounts=dict(sirvesta128=dict(
            status='READY', bootstrap_pass=True, capability='CPU_PRIVATE_MOUNTS_AND_K0_HASH_ONLY',
            gpu_validation='PENDING_UNTIL_FIRST_GPU_USE')))))
        with patch.object(pool, 'POOL', pool_file):
            self.assertEqual(pool.choose_account(gpu=False, fallback='sirvesta128'), 'sirvesta128')
        self.assertEqual(json.loads(local.read_text())['accounts']['sirvesta128']['gpu_validation'],
                         'PENDING_UNTIL_FIRST_GPU_USE')

    def test_synthetic_power_cannot_mount_data_or_use_network(self):
        folder, row, metadata = self.fixture(purpose='design-power')
        row.update(synthetic_only=True, design_plan_path='docs/lanes/c2/POWER_PLAN.md')
        metadata.update(enable_internet=False, dataset_sources=['aajayagh/sc203-fixture'])
        (folder/'kernel-metadata.json').write_text(json.dumps(metadata))
        with self.assertRaisesRegex(AssertionError, 'no data mounts'):
            authority.admission(self.root, folder, row)
        metadata.update(dataset_sources=[], enable_internet=True)
        (folder/'kernel-metadata.json').write_text(json.dumps(metadata))
        with self.assertRaisesRegex(AssertionError, 'offline'):
            authority.admission(self.root, folder, row)

    def test_synthetic_power_requires_explicit_committed_plan(self):
        folder, row, metadata = self.fixture(purpose='design-power')
        metadata['enable_internet'] = False
        (folder/'kernel-metadata.json').write_text(json.dumps(metadata))
        with self.assertRaisesRegex(AssertionError, 'observed outcome'):
            authority.admission(self.root, folder, row)
        row.update(synthetic_only=True, design_plan_path='docs/lanes/c2/POWER_PLAN.md')
        with self.assertRaisesRegex(AssertionError, 'Commit/pin'):
            authority.admission(self.root, folder, row)

    def test_title_ref_mismatch_rejected_before_save(self):
        folder, row, metadata = self.fixture()
        metadata['title'] = 'SC203 C2 private CPU bootstrap'
        (folder/'kernel-metadata.json').write_text(json.dumps(metadata))
        with self.assertRaises(AssertionError):
            authority.admission(self.root, folder, row)

    def test_unexpected_save_ref_preserves_intent_and_response(self):
        folder, row, _ = self.fixture(status='SUBMITTING')
        saved = SimpleNamespace(ref='sirvesta128/sc203-c2-unexpected',
                                version_number=1, kernel_id=123)
        with self.assertRaises(AssertionError):
            job.save_response_receipt(folder/'manifest.json', row, saved, row['kernel_ref'])
        after = io.read_json(folder/'manifest.json')
        self.assertEqual(after['status'], 'SUBMITTING')
        self.assertEqual(after['kernel_ref'], 'sirvesta128/sc203-c2-fixture')
        self.assertEqual(after['save_response']['returned_ref'], saved.ref)
        self.assertFalse(after['save_response']['automatic_retry'])

    def test_infrastructure_cannot_enable_gpu_or_mount_test_kernel(self):
        folder, row, metadata = self.fixture()
        authority.admission(self.root, folder, row)
        metadata['enable_gpu'] = True
        (folder/'kernel-metadata.json').write_text(json.dumps(metadata))
        with self.assertRaises(AssertionError):
            authority.admission(self.root, folder, row)
        metadata['enable_gpu'] = False
        metadata['kernel_sources'] = ['aajayagh/sc203-v29-test-stage-r1']
        (folder/'kernel-metadata.json').write_text(json.dumps(metadata))
        with self.assertRaises(AssertionError):
            authority.admission(self.root, folder, row)

    def test_uncertain_save_holds_account(self):
        folder, row, _ = self.fixture(status='SUBMITTING')
        with self.assertRaises(AssertionError):
            authority.admission(self.root, folder, row)

    def test_checkpoint_readback_is_cpu_only_and_bound_to_owned_training(self):
        folder,row,metadata=self.fixture(purpose='iad-checkpoint')
        self.record['version']=3;self.lease_path.write_text(json.dumps(self.record))
        ref='sirvesta128/sc203-c2-smoke-control'
        row.update(authority_path='docs/lanes/c2/REQUEST_C2_v33.md',
            real_data_model_calls=0,quality_metrics_computed=0,training_ref=ref,
            training_manifest_path='training.json',smoke_proof_path='proof.json',checkpoint_sha256='a'*64)
        (self.root/'training.json').write_text(json.dumps(dict(status='COMPLETE',kernel_ref=ref,
            account='sirvesta128',data_scope='POOL_TRAIN')))
        (self.root/'proof.json').write_text(json.dumps(dict(train_200_step_smoke_complete=True,
            kernel_ref=ref,checkpoint_sha256='a'*64)))
        metadata['kernel_sources']=['aajayagh/sc203-v25-k0-stage-aajayagh-r1',ref]
        (folder/'kernel-metadata.json').write_text(json.dumps(metadata))
        with patch.object(authority,'validate_iad_runtime'):
            authority.admission(self.root,folder,row)
            row['checkpoint_sha256']='b'*64
            with self.assertRaises(AssertionError):authority.admission(self.root,folder,row)
            row['checkpoint_sha256']='a'*64;row['quality_metrics_computed']=1
            with self.assertRaises(AssertionError):authority.admission(self.root,folder,row)
            row['quality_metrics_computed']=0;metadata['enable_gpu']=True
            (folder/'kernel-metadata.json').write_text(json.dumps(metadata))
            with self.assertRaises(AssertionError):authority.admission(self.root,folder,row)

    def test_dispatcher_preserves_rejected_and_uncertain_manifest_bytes(self):
        for state in ['SUBMITTING', 'SUBMISSION_REJECTED']:
            folder, _, _ = self.fixture(status=state)
            before = (folder/'manifest.json').read_bytes()
            with patch.object(dispatcher, 'ROOT', self.root), \
                 patch.object(dispatcher, 'JOBS', folder.parent), \
                 patch.object(dispatcher, 'check'), \
                 patch.object(dispatcher, 'command') as command:
                dispatcher.cycle()
                command.assert_not_called()
            self.assertEqual(before, (folder/'manifest.json').read_bytes())

    def test_existing_exact_ref_is_reconciled_not_declared_absent(self):
        with patch.object(io, 'read_status', return_value='QUEUED'), \
             patch.object(io, 'owned_sc203_refs') as listing:
            state, proof = io.exact_ref_before_submit('sirvesta128', 'sirvesta128/sc203-c2-fixture')
            self.assertEqual(state, 'QUEUED')
            self.assertEqual(proof['status_http'], 200)
            listing.assert_not_called()

    def test_403_does_not_prove_absence_when_profile_contains_ref(self):
        from requests.exceptions import HTTPError
        ref = 'sirvesta128/sc203-c2-fixture'
        error = HTTPError(response=SimpleNamespace(status_code=403))
        with patch.object(io, 'read_status', side_effect=error), \
             patch.object(io, 'owned_sc203_refs', return_value=({ref}, {'fully_paginated':True})):
            with self.assertRaises(RuntimeError):
                io.exact_ref_before_submit('sirvesta128', ref)

    def test_wrapped_403_requires_authenticated_owner_listing(self):
        from requests.exceptions import HTTPError
        ref = 'sirvesta128/sc203-c2-fixture'
        wrapped = ValueError('Permission denied')
        wrapped.__context__ = HTTPError(response=SimpleNamespace(status_code=403))
        with patch.object(io, 'read_status', side_effect=wrapped), patch.object(
                io, 'owned_sc203_refs', return_value=(set(), {})) as listing:
            state, proof = io.exact_ref_before_submit('sirvesta128', ref)
            self.assertIsNone(state)
            self.assertEqual(proof['status_http'], 403)
            listing.assert_called_once_with('sirvesta128')
        with patch.object(io, 'read_status', side_effect=ValueError('Malformed ref')), patch.object(
                io, 'owned_sc203_refs') as listing:
            with self.assertRaises(RuntimeError):
                io.exact_ref_before_submit('sirvesta128', ref)
            listing.assert_not_called()

    def test_live_capacity_counts_queued_and_unknown_non_sc203_sessions(self):
        class Client:
            def __enter__(self):
                self.kernels = SimpleNamespace(kernels_api_client=SimpleNamespace(
                    get_kernel=lambda request: SimpleNamespace(metadata=SimpleNamespace(enable_gpu=True, enable_tpu=False))))
                return self
            def __exit__(self, *args):
                return False
        class API:
            def kernels_list(self, **kwargs):
                return [SimpleNamespace(ref='sirvesta128/sc203-c1-residual'),
                        SimpleNamespace(ref='sirvesta128/unrelated')] if kwargs['page'] == 1 else []
            def kernels_status(self, ref):
                return SimpleNamespace(status=SimpleNamespace(name='QUEUED'))
            def build_kaggle_client(self):
                return Client()
        result = capacity.live_capacity('sirvesta128', API(), reader=capacity.ReadThrottle(interval=0))
        self.assertEqual(result['gpu'], 2)
        self.assertEqual(result['cpu'], 1)
        self.assertTrue(result['fully_paginated'])
        self.assertNotIn('unrelated', json.dumps(result))

    def test_capacity_429_retry_retains_same_read(self):
        from requests.exceptions import HTTPError
        delays = []
        error = HTTPError(response=SimpleNamespace(status_code=429, headers={'Retry-After':'7'}))
        read = unittest.mock.Mock(side_effect=[error, 'QUEUED'])
        throttle = capacity.ReadThrottle(interval=0, sleep=delays.append)
        self.assertEqual(throttle(read), 'QUEUED')
        self.assertEqual(read.call_count, 2)
        self.assertEqual(delays, [7.0])

    def test_capacity_unreadable_status_cannot_be_skipped(self):
        from requests.exceptions import HTTPError
        error = HTTPError(response=SimpleNamespace(status_code=429, headers={}))
        throttle = capacity.ReadThrottle(interval=0, sleep=lambda _: None)
        with self.assertRaisesRegex(RuntimeError, 'no admission'):
            throttle(unittest.mock.Mock(side_effect=error))
        self.assertEqual(throttle.retries, 3)
        forbidden = HTTPError(response=SimpleNamespace(status_code=403, headers={}))
        read = unittest.mock.Mock(side_effect=forbidden)
        with self.assertRaises(HTTPError):
            throttle(read)
        self.assertEqual(read.call_count, 1)

    def test_capacity_pacing_and_long_retry_after(self):
        from requests.exceptions import HTTPError
        clock = [0.0]
        delays = []
        def sleep(seconds):
            delays.append(seconds)
            clock[0] += seconds
        throttle = capacity.ReadThrottle(interval=1.1, sleep=sleep, clock=lambda: clock[0])
        throttle(lambda: 1)
        throttle(lambda: 2)
        self.assertEqual(delays, [1.1])
        error = HTTPError(response=SimpleNamespace(status_code=429, headers={'Retry-After':'120'}))
        with self.assertRaisesRegex(RuntimeError, 'cooldown'):
            throttle(unittest.mock.Mock(side_effect=error))
        self.assertTrue(all(delay <= 60 for delay in delays))

    def test_v33_budget_counts_failed_and_ambiguous_allocations(self):
        folder, row, metadata = self.fixture(status='ERROR')
        row.update(authority_path=budget.AUTHORITY, timeout_s=3600, requested_session_timeout_s=3600,
                   gpu_count=2, budget_bucket='E2b', start_utc='2026-11-20T00:00:00Z')
        metadata['enable_gpu']=True
        (folder/'manifest.json').write_text(json.dumps(row))
        (folder/'kernel-metadata.json').write_text(json.dumps(metadata))
        policy=dict(authority=budget.AUTHORITY,limit_gpu_hours=100,maximum_design_rounds=2,
                    external_reserved_gpu_hours=30,c2_bucket_limits={'E2b':10})
        candidate=dict(timeout_s=3600,budget_bucket='E2b',design_round=1)
        proof=budget.admission(self.root,folder.parent/'c2-candidate',candidate,policy)
        self.assertEqual(proof['total_reserved_gpu_hours'],34)
        row['status']='SUBMITTING';(folder/'manifest.json').write_text(json.dumps(row))
        self.assertEqual(budget.admission(self.root,folder.parent/'c2-candidate',candidate,policy),proof)
        candidate['timeout_s']=18000
        with self.assertRaisesRegex(ValueError,'budget exhausted'):
            budget.admission(self.root,folder.parent/'c2-candidate',candidate,policy)
        policy['limit_gpu_hours']=101
        with self.assertRaisesRegex(ValueError,'extended'):
            budget.admission(self.root,folder.parent/'c2-candidate',candidate,policy)

    def test_c3_scoring_and_c2_renders_share_the_ten_hour_cap(self):
        folder,row,metadata=self.fixture(status='ERROR')
        row.update(authority_path=budget.AUTHORITY,timeout_s=1800,gpu_count=2,
                   budget_bucket='render_eval',start_utc='2026-11-20T00:00:00Z')
        metadata['enable_gpu']=True
        (folder/'manifest.json').write_text(json.dumps(row))
        (folder/'kernel-metadata.json').write_text(json.dumps(metadata))
        reservations=[dict(reservation_id='full-'+stage,owner='C3',stage=stage,
            campaign='C2-v33-E2-E3-render-eval',budget_bucket='render_eval',
            allocated_gpu_count=2,server_timeout_seconds=7200,reserved_gpu_hours=4,
            failure_refund_allowed=False,status='FAILED') for stage in ('E2','E3')]
        policy=dict(authority=budget.AUTHORITY,limit_gpu_hours=100,maximum_design_rounds=2,
            external_reserved_gpu_hours=30,c2_bucket_limits={'render_eval':10},
            delegated_gpu_reservations=reservations)
        candidate=dict(timeout_s=1800,budget_bucket='render_eval',design_round=1)
        proof=budget.admission(self.root,folder.parent/'c2-candidate',candidate,policy)
        self.assertEqual(proof['bucket_total_gpu_hours'],10)
        self.assertEqual(proof['delegated_reserved_gpu_hours'],8)
        candidate['timeout_s']=3600
        with self.assertRaisesRegex(ValueError,'budget exhausted'):
            budget.admission(self.root,folder.parent/'c2-candidate',candidate,policy)
        reservations.append(dict(reservations[0]))
        with self.assertRaisesRegex(ValueError,'duplicate'):
            budget.delegated_reservations(policy)


if __name__ == '__main__':
    unittest.main()
