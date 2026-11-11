"""Integrity and ownership failures must refuse before scientific execution."""
import copy
import json
import os
from pathlib import Path
import tempfile
import unittest

from sonic_panel.fgd_f0_assets import locate
import f0_eval_transport_v22 as module


class TransportTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.previous = Path.cwd()
        os.chdir(self.root)
        self.addCleanup(os.chdir, self.previous)

    def pin(self, path, value):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value, sort_keys=True)+'\n')
        return dict(path=str(path), sha256=module.sha(path))

    def fixture(self, arm='FGD'):
        training = dict(max_steps=77)
        plans = self.pin('evidence/plans.json', {arm:dict(training=training)})
        config = self.pin('evidence/config.json',dict(arm=arm,training=training,matched_plans=plans))
        adapter = self.pin('evidence/adapter.safetensors',dict(synthetic_tensor_only=True))
        receipt = self.pin('evidence/receipt.json',dict(arm=arm,step=77,training_target='C',phase='F0-oracle',
            config_sha256=config['sha256'],adapter_sha256=adapter['sha256'],matched_plans_sha256=plans['sha256']))
        result = self.pin('evidence/result.json',dict(arm=arm,status='TRAINED_PENDING_F0_DEV_GATE',
            fixed_steps_complete=True,steps=77,checkpoint=arm.lower()+'-f0/checkpoint-000077',
            training_target='C',root_stop_observed=False,fresh_test_scored=False,metric_calls=0))
        return dict(training_result=result,training_config=config,checkpoint_receipt=receipt,
                    checkpoint=adapter,matched_plans=plans)

    def replace(self, bindings, key, **updates):
        value = module.read_pin(bindings[key]); value.update(updates)
        bindings[key] = self.pin(bindings[key]['path'],value)

    def test_final_checkpoint_independent_for_both_arms(self):
        for arm in ('FGD','DFT'):
            result = module.validate_final(arm,self.fixture(arm))
            self.assertEqual(result['steps'],77)
            self.assertEqual(result['metric_calls'],0)

    def test_partial_wrong_arm_wrong_step_and_stop_are_ineligible(self):
        for changes in (dict(status='INCOMPLETE_PRESERVE_CHECKPOINT'),dict(fixed_steps_complete=False),
                        dict(steps=76),dict(arm='DFT'),dict(root_stop_observed=True),dict(fresh_test_scored=True),
                        dict(checkpoint='fgd-f0/checkpoint-000076')):
            with self.subTest(changes=changes):
                bindings=self.fixture(); self.replace(bindings,'training_result',**changes)
                with self.assertRaises(ValueError): module.validate_final('FGD',bindings)

    def test_config_adapter_and_plan_changes_refuse(self):
        for key in ('training_config','checkpoint','matched_plans'):
            bindings=self.fixture()
            Path(bindings[key]['path']).write_text('tampered')
            with self.assertRaises(ValueError): module.validate_final('FGD',bindings)

    def test_foreign_plan_hash_refuses(self):
        bindings=self.fixture(); self.replace(bindings,'checkpoint_receipt',matched_plans_sha256='f'*64)
        with self.assertRaisesRegex(ValueError,'Matched'): module.validate_final('FGD',bindings)

    def mount(self,bindings):
        root=Path('mount/notebooks/owner/kernel/fgd-f0')
        for key,name in (('training_result','result.json'),('training_config','config.json'),
                         ('checkpoint_receipt','checkpoint-000077/receipt.json'),
                         ('checkpoint','checkpoint-000077/adapter.safetensors')):
            target=root/name; target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(Path(bindings[key]['path']).read_bytes())

    def test_native_owner_ignores_identical_echo_without_relaxing_legacy_guard(self):
        bindings=self.fixture(); self.mount(bindings)
        echo=Path('mount/other/echo/fgd-f0/result.json'); echo.parent.mkdir(parents=True)
        echo.write_bytes(Path(bindings['training_result']['path']).read_bytes())
        with self.assertRaisesRegex(ValueError,'Exactly one'):
            locate('mount','fgd-f0/result.json',bindings['training_result']['sha256'])
        self.assertEqual(locate('mount','fgd-f0/result.json',bindings['training_result']['sha256'],
                               'owner/kernel'),Path('mount/notebooks/owner/kernel/fgd-f0/result.json'))

    def test_missing_wrong_owner_hash_and_symlink_refuse(self):
        bindings=self.fixture(); self.mount(bindings)
        pin=bindings['training_result']
        for owner in ('other/kernel','../owner/kernel','owner/kernel/../other'):
            with self.assertRaises(ValueError): locate('mount','fgd-f0/result.json',pin['sha256'],owner)
        with self.assertRaises(ValueError): locate('mount','fgd-f0/result.json','f'*64,'owner/kernel')
        Path('mount/notebooks/owner/alias').symlink_to('kernel',target_is_directory=True)
        with self.assertRaises(ValueError): locate('mount','fgd-f0/result.json',pin['sha256'],'owner/alias')

    def test_staging_reuses_original_metadata_and_only_copies_missing_adapter(self):
        bindings=self.fixture(); self.mount(bindings)
        before=Path(bindings['training_config']['path']).stat().st_mtime_ns
        Path(bindings['checkpoint']['path']).unlink() # synthetic fixture only
        result=module.stage_final('owner/kernel','FGD',bindings,'mount','.')
        self.assertEqual((result['created'],result['reused']),(1,3))
        self.assertEqual(Path(bindings['training_config']['path']).stat().st_mtime_ns,before)
        module.validate_final('FGD',bindings)

    def test_stage_all_sources_preflight_before_writes(self):
        bindings=self.fixture(); self.mount(bindings)
        Path(bindings['checkpoint_receipt']['path']).unlink() # synthetic fixture only
        Path('mount/notebooks/owner/kernel/fgd-f0/checkpoint-000077/adapter.safetensors').write_bytes(b'bad')
        with self.assertRaises(ValueError): module.stage_final('owner/kernel','FGD',bindings,'mount','.')
        self.assertFalse(Path(bindings['checkpoint_receipt']['path']).exists())

    def test_stage_refuses_destination_escape_and_stop(self):
        bindings=self.fixture(); self.mount(bindings)
        bindings['checkpoint']['path']='../escape.safetensors'
        with self.assertRaises(ValueError): module.stage_final('owner/kernel','FGD',bindings,'mount','.')
        Path('STOP').touch()
        with self.assertRaisesRegex(ValueError,'STOP'): module.stage_final('owner/kernel','FGD',self.fixture(),'mount','.')

    def plan_fixture(self):
        rows=[dict(id=f'{i}_deg{j}',source_id=str(i),role='fgd-dev',official_split='train')
              for i in range(64) for j in range(1,8)]
        manifest=dict(role='fgd-dev',sources=64,rows=rows)
        owners=[dict(name=f'owner-{i}',account='synthetic',sources=[str(s) for s in range(i,i+8)])
                for i in range(0,64,8)]
        profile=dict(status='PASS_SYNTHETIC_FULL_LENGTH_CPU_RENDER_PROFILE',real_audio=False,
            training_steps=0,metric_calls=0,arms=[dict(arm=arm,seconds=seconds,cpu_threads=2,
                real_audio=False,optimizer_steps=0) for arm,seconds in (('FGD',393),('DFT',230))])
        return manifest,owners,profile

    def test_complete_disjoint_paired_plan_fits_cpu_sessions(self):
        plan=module.partition_sources(*self.plan_fixture())
        self.assertEqual(len(plan['jobs']),16)
        ids=[i for job in plan['jobs'] for i in job['sample_ids']]
        self.assertEqual(len(ids),len(set(ids)))
        self.assertEqual(len(ids),448)
        for job in plan['jobs']:
            for envelope in job['envelopes'].values():
                self.assertLessEqual(envelope['projected_session_seconds']+envelope['finalization_seconds_bound'],43200)
                self.assertFalse(envelope['real_mounted_setup_verified'])

    def test_plan_refuses_leakage_missing_duplicates_and_infeasibility(self):
        for failure in ('test','missing','duplicate','owner','duration','nan'):
            manifest,owners,profile=self.plan_fixture()
            if failure=='test': manifest['rows'][0]['official_split']='test'
            if failure=='missing': manifest['rows'].pop()
            if failure=='duplicate': manifest['rows'][0]=manifest['rows'][1]
            if failure=='owner': owners[1]['sources'][0]=owners[0]['sources'][0]
            if failure=='duration': profile['arms'][0]['seconds']=10000
            if failure=='nan': profile['arms'][0]['seconds']=float('nan')
            with self.subTest(failure=failure),self.assertRaises(ValueError):
                module.partition_sources(manifest,owners,profile)


if __name__=='__main__':
    unittest.main()
