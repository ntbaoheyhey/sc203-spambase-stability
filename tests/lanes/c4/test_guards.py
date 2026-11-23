"""Kaggle-only tests of C4 authority, data boundary and live capacity guards."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path.cwd()/'scripts/lanes/c4'))
from guards import validate_lease, stop_guard, job_folder, science_allowed, check_local, PUBLIC_INTAKE_AUTHORITY


def lease():
    return dict(authority='C1', version=2,
                leases={'C1':['owner'], 'C2':['method'], 'C3':['verify'], 'C4':['baseline']},
                c1_residual=[])


class AuthorityTests(unittest.TestCase):
    def test_only_current_lease_and_c4_ref_can_mutate(self):
        self.assertEqual(validate_lease(lease(), 'baseline', 'baseline/sc203-c4-smoke')['version'], 2)
        for account,ref in [('owner','owner/sc203-c4-smoke'), ('baseline','baseline/sc203-v29-residual'),
                            ('baseline','owner/sc203-c4-smoke')]:
            with self.subTest(account=account,ref=ref), self.assertRaises(RuntimeError):
                validate_lease(lease(),account,ref)

    def test_missing_overlapping_or_residual_lease_denied(self):
        variants=[]
        row=lease();del row['leases']['C4'];variants.append(row)
        row=lease();row['leases']['C1'].append('baseline');variants.append(row)
        row=lease();row['c1_residual']=[dict(kernel_ref='baseline/sc203-c4-smoke')];variants.append(row)
        row=lease();row['authority']='C4';variants.append(row)
        for row in variants:
            with self.subTest(row=row),self.assertRaises(RuntimeError):
                validate_lease(row,'baseline','baseline/sc203-c4-smoke')

    def test_only_existing_lane_stop_files_stop(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)/'work';root.mkdir();lanes=Path(temp)/'coord';lanes.mkdir()
            (lanes/'OLD_STOP_NOTE.md').write_text('stop')
            (lanes/'STOP_C1').touch()
            stop_guard(root,lanes)
            for p in [root/'STOP',lanes/'STOP_ALL',lanes/'STOP_C4']:
                p.touch()
                with self.assertRaises(RuntimeError):stop_guard(root,lanes)
                p.unlink()

    def test_path_escape_and_other_lane_denied(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            self.assertEqual(job_folder(root,Path('outputs/lanes/c4/jobs/c4-ok')).name,'c4-ok')
            for p in ['outputs/v25/jobs/c4-bad','outputs/lanes/c2/jobs/c4-bad','../c4-bad',
                      'outputs/lanes/c4/jobs/c4-ok/child']:
                with self.subTest(path=p),self.assertRaises((RuntimeError,ValueError)):
                    job_folder(root,Path(p))

    def test_train_only_and_confirm_stays_locked(self):
        row=dict(new_test_compute=False,authority=dict(phase='parity',official_split='train'))
        self.assertTrue(science_allowed(row))
        for key,value in [('official_split','test'),('phase','test60')]:
            bad=copy.deepcopy(row);bad['authority'][key]=value
            with self.assertRaises(RuntimeError):science_allowed(bad)
        bad=copy.deepcopy(row);bad['new_test_compute']=True
        with self.assertRaises(RuntimeError):science_allowed(bad)
        for phase in ['dev','confirm']:
            bad=copy.deepcopy(row);bad['authority']['phase']=phase
            with self.assertRaises(RuntimeError):science_allowed(bad)

    def test_low_disk_and_wrong_branch_deny_mutation(self):
        with patch('guards.stop_guard'),patch('guards.shutil.disk_usage') as disk,\
             patch('guards.subprocess.check_output') as branch:
            disk.return_value=types.SimpleNamespace(free=49_999_999_999)
            branch.return_value='lane/c4-baselines\n'
            with self.assertRaisesRegex(RuntimeError,'50 GB'):check_local(Path.cwd())
            disk.return_value.free=55_000_000_000
            branch.return_value='research-v5-panel\n'
            with self.assertRaisesRegex(RuntimeError,'Wrong branch'):check_local(Path.cwd())
            branch.return_value='lane/c4-baselines\n'
            check_local(Path.cwd())

    def test_n_disposition_denies_even_complete_scientific_metadata(self):
        for phase in ('dev', 'confirm'):
            row = dict(new_test_compute=False, authority=dict(phase=phase, official_split='train',
                cohort_locked=True, cohort_sha256='a'*64, harness_merged=True, harness_commit='b'*40,
                c4_freeze='c'*40, c2_freeze='d'*40, confirm_once_receipt='present'))
            with self.assertRaisesRegex(RuntimeError, 'N disposition'):
                science_allowed(row)

    def test_public_intake_is_exact_validation_and_inventory_only(self):
        row = dict(new_test_compute=False, authority=copy.deepcopy(PUBLIC_INTAKE_AUTHORITY))
        self.assertTrue(science_allowed(row))
        changes = [('official_split','train'),('official_split','test'),('dataset_repo','other/data'),
                   ('dataset_revision','0'*40),('archive','Test.zip'),('archive_bytes',1),
                   ('archive_sha256','0'*64),('selection','best250'),('c2_dependent',True),
                   ('model_calls',1),('metric_calls',1),('training_steps',1)]
        for key,value in changes:
            bad = copy.deepcopy(row); bad['authority'][key] = value
            with self.subTest(key=key,value=value), self.assertRaises(RuntimeError):
                science_allowed(bad)
        bad = copy.deepcopy(row); bad['authority']['c2_cohort_sha256'] = 'a'*64
        with self.assertRaises(RuntimeError): science_allowed(bad)

    def test_public_validation_cannot_reopen_smoke_dev_confirm_or_test(self):
        for phase in ['smoke','dev','confirm','public-reproduction-score']:
            row = dict(new_test_compute=False, authority=copy.deepcopy(PUBLIC_INTAKE_AUTHORITY))
            row['authority']['phase'] = phase
            with self.subTest(phase=phase), self.assertRaises(RuntimeError): science_allowed(row)
        row = dict(new_test_compute=True, authority=copy.deepcopy(PUBLIC_INTAKE_AUTHORITY))
        with self.assertRaises(RuntimeError): science_allowed(row)

    def test_public_intake_requires_current_verified_committed_guard_proof(self):
        from guards import validate_public_intake_proof
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            names = ['scripts/lanes/c4/guards.py', 'tests/lanes/c4/test_guards.py']
            hashes = {}
            for name in names:
                path = root/name; path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text('pinned guard source')
                hashes[name] = hashlib.sha256(path.read_bytes()).hexdigest()
            proof_path = Path('outputs/lanes/c4/provenance/guard_verified.json')
            (root/proof_path).parent.mkdir(parents=True)
            proof = dict(all_pass=True, private_verified=True, phase='guard-test', source_hashes=hashes)
            (root/proof_path).write_text(json.dumps(proof))
            digest = hashlib.sha256((root/proof_path).read_bytes()).hexdigest()
            row = dict(guard_proof=dict(path=str(proof_path),sha256=digest),
                       inputs=[dict(ref=str(proof_path),sha256=digest)])
            validate_public_intake_proof(root, row)
            with self.assertRaises(RuntimeError): validate_public_intake_proof(root, {})
            bad = copy.deepcopy(row); bad['inputs'] = []
            with self.assertRaises(RuntimeError): validate_public_intake_proof(root, bad)
            (root/names[0]).write_text('changed untested guard')
            with self.assertRaises(RuntimeError): validate_public_intake_proof(root, row)
            (root/names[0]).write_text('pinned guard source')
            for field,value in [('all_pass',False),('private_verified',False),('phase','smoke')]:
                altered = copy.deepcopy(proof); altered[field] = value
                (root/proof_path).write_text(json.dumps(altered))
                new_hash = hashlib.sha256((root/proof_path).read_bytes()).hexdigest()
                bad = dict(guard_proof=dict(path=str(proof_path),sha256=new_hash),
                           inputs=[dict(ref=str(proof_path),sha256=new_hash)])
                with self.subTest(field=field), self.assertRaises(RuntimeError):
                    validate_public_intake_proof(root, bad)


class CapacityTests(unittest.TestCase):
    def test_status_and_capacity_respect_retry_after_dates_and_seconds(self):
        from unittest.mock import Mock
        from requests import Response
        from requests.exceptions import HTTPError
        from dispatch_io import read_retry_delay, read_status
        from live_capacity_c4 import capacity_read

        def limited(value):
            response = Response()
            response.status_code = 429
            response.headers["Retry-After"] = value
            return HTTPError(response=response)

        with patch("time.time", return_value=0):
            failures = [limited("10"), limited("Thu, 01 Jan 1970 00:01:05 GMT")]
            api = Mock()
            api.kernels_status.side_effect = [*failures, types.SimpleNamespace(status=types.SimpleNamespace(name="COMPLETE"))]
            pauses = []
            state = read_status("owner", "owner/sc203-example", authenticate=lambda _: api, sleep=pauses.append)
            self.assertEqual((state, pauses, api.kernels_status.call_count), ("COMPLETE", [10, 65], 3))

            request = Mock(side_effect=[*failures, "COMPLETE"])
            pauses = []
            self.assertEqual(capacity_read(request, pauses.append), "COMPLETE")
            self.assertEqual((pauses, request.call_count), ([15, 65], 3))
            self.assertEqual(read_retry_delay(limited("invalid"), 15), 15)
            self.assertEqual(read_retry_delay(limited("86400"), 15), 86400)

    def test_transient_reads_retry_but_unreadable_status_never_passes(self):
        from requests.exceptions import HTTPError
        from live_capacity_c4 import capacity_read
        blocked=HTTPError('PRIVATE_URL_OR_SECRET_MUST_NOT_BE_RECORDED')
        blocked.response=types.SimpleNamespace(status_code=429)
        pauses=[]
        from unittest.mock import Mock
        request=Mock(side_effect=[blocked,blocked,'COMPLETE'])
        self.assertEqual(capacity_read(request,pauses.append),'COMPLETE')
        self.assertEqual(pauses,[15,45])
        request=Mock(side_effect=blocked)
        with self.assertRaises(HTTPError):capacity_read(request,lambda _:None)
        self.assertEqual(request.call_count,3)
        missing=HTTPError('UNREADABLE_NON_SC203_REF')
        missing.response=types.SimpleNamespace(status_code=404)
        request=Mock(side_effect=missing)
        with self.assertRaises(HTTPError):capacity_read(request,lambda _:None)
        self.assertEqual(request.call_count,1)

    def test_live_queued_and_residual_gpu_count(self):
        # All active owner sessions count, regardless of lane or manifest ownership.
        module=types.ModuleType('kagglesdk.kernels.types.kernels_api_service')
        module.ApiGetKernelRequest=type('Request',(),{})
        module.ApiGetKernelSessionStatusRequest=type('StatusRequest',(),{})
        refs=['baseline/sc203-c1-old','baseline/sc203-c4-new','baseline/unrelated','baseline/sc203-c4-done']
        connections, observed = [], []
        class Client:
            def __enter__(self):
                connections.append(self)
                return self
            def __exit__(self,*_):pass
            @property
            def kernels(self):return self
            @property
            def kernels_api_client(self):return self
            def get_kernel_session_status(self, request):
                observed.append(request.user_name + '/' + request.kernel_slug)
                name = 'COMPLETE' if request.kernel_slug == 'sc203-c4-done' else 'QUEUED'
                return types.SimpleNamespace(status=types.SimpleNamespace(name=name))
            def get_kernel(self,request):
                return types.SimpleNamespace(metadata=types.SimpleNamespace(enable_gpu=True,enable_tpu=False))
        class API:
            def kernels_list(self,**kw):
                return [types.SimpleNamespace(ref=r) for r in refs[:1] if kw['page']==1] + [
                    types.SimpleNamespace(ref=r) for r in refs[1:] if kw['page']==2]
            def build_kaggle_client(self):return Client()
        with patch.dict(sys.modules,{module.__name__:module}):
            from live_capacity_c4 import live_capacity
            result=live_capacity('baseline',API(),sleep=lambda _:None)
        self.assertEqual(len(connections), 1)
        self.assertCountEqual(observed, refs)
        self.assertEqual(result['gpu'],3)
        self.assertEqual(result['cpu'],1)
        self.assertTrue(result['fully_paginated'])
        self.assertEqual(result['pages'],3)
        self.assertTrue(result['every_listed_status_read'])
        self.assertEqual(result['out_of_scope_active_count'],1)
        self.assertNotIn('unrelated',str(result))


if __name__=='__main__':unittest.main()
