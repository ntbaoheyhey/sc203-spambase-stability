"""Metadata controls for immutable E2 derivation and its GPU admission."""
import ast
import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'scripts/lanes/c2'))
from frozen_training import derive_e2,read_spec
import authority_c2


class FrozenTraining(unittest.TestCase):
    def setUp(self):
        self.base=(ROOT/'outputs/lanes/c2/jobs/c2-iad-smoke-r2/run.py').read_text()
        self.shared=json.loads((ROOT/'outputs/lanes/c2/shared_e2_recipe_v33.json').read_text())

    def test_real_worker_only_spec_changes(self):
        updated,spec=derive_e2(self.base,self.shared)
        old_tree=ast.parse(self.base);new_tree=ast.parse(updated)
        old_node,old_spec=read_spec(self.base);new_node,_=read_spec(updated)
        # Remove the separately parsed SPEC nodes by their exact positions.
        old_tree.body=[n for n in old_tree.body if n.lineno!=old_node.lineno]
        new_tree.body=[n for n in new_tree.body if n.lineno!=new_node.lineno]
        self.assertEqual(ast.dump(old_tree),ast.dump(new_tree))
        for key in set(old_spec)-{'recipe','c3_data'}:
            self.assertEqual(old_spec[key],spec[key])
        self.assertEqual(spec['recipe'],self.shared['recipe'])

    def test_learning_rate_and_precision_cannot_drift(self):
        for key,value in [('lr',1e-5),('precision','fp16'),('seed',7),('accumulation',1)]:
            shared=copy.deepcopy(self.shared);shared['recipe'][key]=value
            with self.subTest(key=key),self.assertRaises(ValueError): derive_e2(self.base,shared)

    def test_warm_start_and_other_arm_rejected(self):
        for key,value in [('resume','smoke.pt'),('resume_sha256','a'*64),('no_x',True),('latent_source','sonic')]:
            shared=copy.deepcopy(self.shared);shared['recipe'][key]=value
            with self.subTest(key=key),self.assertRaises(ValueError): derive_e2(self.base,shared)

    def test_session_margin_split_and_manifest_pins(self):
        for mutation in (
            lambda s:s['recipe'].update(session_seconds=s['server_timeout_s']),
            lambda s:s['c3_data'].update(split_lock_sha256='f'*64),
            lambda s:s.update(manifest_sha256='e'*64),
            lambda s:s['recipe'].update(extra_argument=True),
        ):
            shared=copy.deepcopy(self.shared);mutation(shared)
            with self.assertRaises(ValueError): derive_e2(self.base,shared)


class FullE2Admission(unittest.TestCase):
    def setUp(self):
        fixtures=ROOT/'outputs/lanes/c2/test-fixtures';fixtures.mkdir(exist_ok=True)
        self.temp=tempfile.TemporaryDirectory(dir=fixtures);self.root=Path(self.temp.name)
        self.folder=self.root/'outputs/lanes/c2/jobs/c2-iad-e2b-control';self.folder.mkdir(parents=True)
        self.shared=json.loads((ROOT/'outputs/lanes/c2/shared_e2_recipe_v33.json').read_text())
        self.base=(ROOT/'outputs/lanes/c2/jobs/c2-iad-smoke-r2/run.py').read_text()
        source,_=derive_e2(self.base,self.shared)
        self.write('base.py',self.base);self.write('shared.json',self.shared)
        self.write('smoke.json',dict(train_200_step_smoke_complete=True,code_commit=self.shared['code_commit']))
        self.write('mechanics.json',dict(status='VERIFIED_IAD_MECHANICS',full_vae={'pass_':True},
            source_hashes={'src/lanes/c2/iad/model.py':hashlib.sha256(b'frozen science').hexdigest()}))
        release_path=self.shared['c3_data']['result_path']
        self.write(release_path,(ROOT/release_path).read_text())
        self.write('outputs/lanes/c2/v33_budget.json',(ROOT/'outputs/lanes/c2/v33_budget.json').read_text())
        self.meta=dict(id='hngnguynqucc/sc203-c2-iad-e2b-control',title='sc203-c2-iad-e2b-control',
            is_private=True,enable_gpu=True,competition_sources=[],dataset_sources=[],
            kernel_sources=['aajayagh/sc203-v25-k0-stage-aajayagh-r1',self.shared['c3_data']['kernel_ref']])
        self.write(self.folder/'kernel-metadata.json',self.meta);self.write(self.folder/'run.py',source)
        inputs=[]
        for ref in ('scripts/lanes/c2/k0_wheel_runtime.py','outputs/lanes/c2/v33_runtime.json'):
            self.write(ref,'fixture');inputs.append(dict(ref=ref,sha256=hashlib.sha256(b'fixture').hexdigest()))
        self.manifest=dict(lane='C2',purpose='iad-e2-full',authority_path='docs/lanes/c2/REQUEST_C2_v33.md',
            account='hngnguynqucc',kernel_ref=self.meta['id'],data_scope='POOL_TRAIN',budget_bucket='E2b',
            design_round=1,recipe=copy.deepcopy(self.shared['recipe']),runtime_transport='k0-individual-wheels',
            runtime_bootstrap_path='scripts/lanes/c2/k0_wheel_runtime.py',inputs=inputs,
            frozen_base_script_path='base.py',frozen_base_script_sha256=hashlib.sha256(self.base.encode()).hexdigest(),
            shared_recipe_path='shared.json',timeout_s=self.shared['server_timeout_s'],
            code_commit=self.shared['code_commit'],smoke_proof_path='smoke.json',mechanics_proof_path='mechanics.json',
            science_source_hashes={'src/lanes/c2/iad/model.py':hashlib.sha256(b'frozen science').hexdigest()},
            c3_data=copy.deepcopy(self.shared['c3_data']),budget_policy_path='outputs/lanes/c2/v33_budget.json')
        self.guard=patch.object(authority_c2,'c2_guard',return_value={'version':3,'leases':{'C3':['vanthinhh']}})
        self.git=patch.object(authority_c2.subprocess,'check_output',side_effect=self.git_bytes)
        self.guard.start();self.git.start()

    def tearDown(self):
        self.git.stop();self.guard.stop();self.temp.cleanup()

    def write(self,path,value):
        path=self.root/path;path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(json.dumps(value) if not isinstance(value,str) else value)

    def git_bytes(self,args,**kwargs):
        target=args[2]
        return b'frozen science' if not target.startswith('HEAD:') else (self.root/target[5:]).read_bytes()

    def admit(self):
        authority_c2.admission(self.root,self.folder,self.manifest)

    def test_complete_control_and_changed_script(self):
        self.admit()
        with (self.folder/'run.py').open('a') as f:f.write('\n# changed worker\n')
        with self.assertRaises(AssertionError):self.admit()

    def test_incomplete_smoke_and_changed_science_pin(self):
        self.write('smoke.json',dict(train_200_step_smoke_complete=False,code_commit=self.shared['code_commit']))
        with self.assertRaises(AssertionError):self.admit()
        self.write('smoke.json',dict(train_200_step_smoke_complete=True,code_commit=self.shared['code_commit']))
        self.manifest['science_source_hashes']['src/lanes/c2/iad/model.py']='a'*64
        with self.assertRaises(AssertionError):self.admit()

    def test_data_corruption_and_mounted_other_split_rejected(self):
        self.meta['kernel_sources'].append('vanthinhh/sc203-c3-dev-gate')
        self.write(self.folder/'kernel-metadata.json',self.meta)
        with self.assertRaises(AssertionError):self.admit()
        self.meta['kernel_sources'].pop();self.write(self.folder/'kernel-metadata.json',self.meta)
        self.write(self.shared['c3_data']['result_path'],'{}')
        with self.assertRaises(AssertionError):self.admit()

    def test_failure_reservations_leave_only_two_hours(self):
        for index in (1,2):
            folder=self.folder.parent/('c2-historical-'+str(index))
            self.write(folder/'manifest.json',dict(authority_path='docs/lanes/c2/REQUEST_C2_v33.md',
                account='hngnguynqucc',status='ERROR' if index==1 else 'COMPLETE',
                timeout_s=7200,gpu_count=2,budget_bucket='E2b',start_utc='2026-11-20T00:00:00Z'))
            self.write(folder/'kernel-metadata.json',dict(enable_gpu=True))
        self.admit()
        self.shared['server_timeout_s']=3601;self.manifest['timeout_s']=3601
        self.write('shared.json',self.shared)
        with self.assertRaisesRegex(ValueError,'budget exhausted'):self.admit()


if __name__=='__main__':unittest.main()
