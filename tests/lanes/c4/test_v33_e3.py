"""Kaggle-only controls for the paired native-latent transport and admission."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from types import ModuleType, SimpleNamespace
import unittest
from unittest.mock import patch

from src.lanes.c4.baselines.v33_e3_delivery import validate_e3_delivery
from src.lanes.c4.baselines.v33_resume import build_resume_plan, resume_spec
from src.lanes.c4.baselines.v33_contract import canonical_hash
from src.lanes.c4.baselines.v33_training import session_timeout
from scripts.lanes.c4.v33_dft0_e3_worker import execute_train, stage_sources

DELIVERY = Path('outputs/lanes/c4/inputs/v33/dft0_e3_delivery.json')


def delivery():
    return json.loads(DELIVERY.read_text())


def job(d):
    c = d['training_contract']
    return dict(kernel_ref='hoangan269/sc203-c4-synthetic-e3',status='PREPARED',
        new_test_compute=False,timeout_s=c['server_timeout_s'],training_contract=c,
        authority=dict(phase='v33-pool-train',study='v33',split='POOL_TRAIN',
            official_split='train',arm='DFT0',bucket=c['bucket'],
            training_contract_sha256=canonical_hash(c)))


def module(name, **values):
    value = ModuleType(name)
    value.__dict__.update(values)
    return value


class E3Controls(unittest.TestCase):
    def test_exact_shared_recipe_and_native_release(self):
        d = validate_e3_delivery(delivery())
        self.assertEqual(d['dft0_spec']['recipe']['steps'],2000)
        self.assertEqual(d['dft0_spec']['recipe']['require_sources'],147)
        self.assertTrue(d['dft0_spec']['recipe']['no_x'])
        self.assertEqual(session_timeout(job(d),4),14400)
        with self.assertRaises(ValueError):session_timeout(job(d),3.99)

    def test_science_changes_fail_before_training(self):
        for field,value in [('lr',1e-5),('steps',200),('latent_source','oracle'),
                            ('no_x',False),('resume','smoke.pt'),('require_sources',64)]:
            d=delivery();d['dft0_spec']['recipe'][field]=value
            with self.subTest(field=field),self.assertRaises(ValueError):validate_e3_delivery(d)

    def test_native_contract_and_parent_cannot_be_relabelled(self):
        d=delivery();d['training_contract']['latent_contract_sha256']='0'*64
        with self.assertRaises(ValueError):validate_e3_delivery(d)
        d=delivery();raw=json.loads(d['intake']['parent_manifest_text']);raw['status']='COMPLETE'
        d['intake']['parent_manifest_text']=json.dumps(raw)
        with self.assertRaises(ValueError):validate_e3_delivery(d)
        d=delivery();d['intake']['source_ids'][0]='protected-or-reordered-source'
        with self.assertRaises(ValueError):validate_e3_delivery(d)

    def test_consumer_and_source_changes_rejected(self):
        d=delivery();d['intake']['c2_files']['iad/train.py']+='\n# changed\n'
        with self.assertRaises(ValueError):validate_e3_delivery(d)
        d=delivery();d['intake']['consumer_source']['private']=False
        with self.assertRaises(ValueError):validate_e3_delivery(d)
        d=delivery();d['intake']['consumer_result_text']+=' '
        with self.assertRaises(ValueError):validate_e3_delivery(d)

    def test_current_remote_proof_covers_every_e3_helper(self):
        from src.lanes.c4.baselines.v33_e3_delivery import E3_TESTED_PATHS,validate_e3_proof
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);hashes={}
            for name in E3_TESTED_PATHS:
                p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text('synthetic-source')
                hashes[name]=hashlib.sha256(p.read_bytes()).hexdigest()
            proof=dict(all_pass=True,private_verified=True,phase='guard-test',source_hashes=hashes)
            validate_e3_proof(root,proof)
            name='scripts/lanes/c4/v33_dft0_e3_worker.py';old=hashes.pop(name)
            with self.assertRaises(ValueError):validate_e3_proof(root,proof)
            hashes[name]=old;(root/name).write_text('changed-source')
            with self.assertRaises(ValueError):validate_e3_proof(root,proof)

    def test_e2_delivery_remains_byte_bound(self):
        from src.lanes.c4.baselines.v33_dft0_delivery import validate_delivery,argv_from_spec
        d=json.loads(Path('outputs/lanes/c4/inputs/v33/dft0_full_e2_delivery.json').read_text())
        validate_delivery(d)
        self.assertEqual(argv_from_spec(d['c2_spec']),d['training_contract']['iad_argv'])
        self.assertNotIn('--latent-contract-sha256',d['training_contract']['iad_argv'])

    def test_real_c2_entrypoint_and_c4_pass_identical_training_arguments(self):
        d=delivery();captured=[];data=d['c2_spec']['c3_data']
        def train(args):
            captured.append(vars(args).copy())
            return {'status':'SYNTHETIC_CONTROL'}
        fake_torch=module('torch',set_num_threads=lambda n:None,
            backends=SimpleNamespace(cuda=SimpleNamespace(matmul=SimpleNamespace(allow_tf32=None)),
                                     cudnn=SimpleNamespace(allow_tf32=None)))
        modules={'torch':fake_torch,
            'validation_worker':module('validation_worker',mechanics=lambda c,d:({'all_pass':True},Path('pinned-vae'))),
            'test_iad_nct':module('test_iad_nct',run_all=lambda:[{'pass':True}]),
            'bind_latent_release':module('bind_latent_release',bind_manifest=lambda *a:(Path('selected.json'),Path('original-parent'))),
            'iad':module('iad'),'iad.train':module('iad.train',train=train)}
        namespace={'__name__':'pinned_c2_sonic_control'}
        exec(compile(d['intake']['transport_sources']['scripts/lanes/c2/iad_sonic_worker.py'],
                     'pinned_c2_sonic_control.py','exec'),namespace)
        saved_path=list(sys.path)
        try:
            with tempfile.TemporaryDirectory() as directory,patch.dict(sys.modules,modules):
                root=Path(directory);working=root/'kaggle/working';working.mkdir(parents=True)
                namespace['Path']=lambda value:root if str(value)=='/' else Path(value)
                namespace['gpu_preflight']=lambda:None
                namespace['k0_wheel_runtime']=lambda spec:{'scope':'stubbed runtime; no real model'}
                namespace['main_sonic'](d['c2_spec'],d['intake']['c2_files'])
                out=working/d['dft0_spec']['output_name'];out.mkdir()
                code=working/'c4-code';stage_sources(d['dft0_spec'],d['intake']['c2_files'],code)
                execute_train(d['dft0_spec'],d['intake']['c2_files'],code=code,out=out,
                    input_root=root/'kaggle/input',binding_root=working/'c4-inputs')
                self.assertEqual(len(captured),2)
                original,derived=captured
                self.assertFalse(original['no_x']);self.assertTrue(derived['no_x'])
                self.assertEqual(original['output'],str(working/'iad-train'))
                self.assertEqual(derived['output'],str(out))
                derived.update(no_x=original['no_x'],output=original['output'])
                self.assertEqual(derived,original)
                self.assertEqual(original['latent_contract_sha256'],data['contract_sha256'])
        finally:
            sys.path[:]=saved_path

    def test_exact_e3_resume_preserves_recipe_and_rejects_smoke(self):
        d=delivery();p=job(d);p.update(status='COMPLETE',private_verified=True,
            end_utc='synthetic',version=1,script_sha256='a'*64,source_hashes={'synthetic':'b'*64})
        recipe=dict(d['dft0_spec']['recipe'],manifest_sha256=d['training_contract']['manifest_sha256'],
            split_lock_sha256=d['training_contract']['split_lock_sha256'],code_commit=d['training_contract']['c2_commit'],
            architecture=dict(no_x=True,decoder_frozen=False,encoder_frozen=True))
        source=dict(ref=p['kernel_ref'],version=1,private=True,source_sha256='a'*64)
        result=dict(all_pass=True,training_complete=False,status='COMPLETE_C4_DFT0_SESSION',
            training_contract=d['training_contract'],source_hashes=p['source_hashes'],
            train_result=dict(status='RESUME_REQUIRED',no_x=True,step=50,sources=147,
                allocated_gpus=2,checkpoint_sha256='c'*64,elapsed_training_seconds=300))
        plan=build_resume_plan(d,p,result,recipe,source)
        changed=resume_spec(d,plan,'remote-own-checkpoint.pt')
        self.assertEqual(changed['recipe']['resume_sha256'],'c'*64)
        for key in d['dft0_spec']['recipe']:
            if key not in {'resume','resume_sha256'}:
                self.assertEqual(changed['recipe'][key],d['dft0_spec']['recipe'][key])
        result['train_result']['sources']=8
        with self.assertRaises(ValueError):build_resume_plan(d,p,result,recipe,source)


if __name__=='__main__':
    unittest.main()
