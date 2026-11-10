"""Synthetic file/receipt faults must close F0 before inference or metrics."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from sonic_panel.fgd_f0_bindings import verify_baseline_owner, verify_f0_evaluation_bindings
from sonic_panel.fgd_f0_evaluation import NOISE_RECIPE
from sonic_panel.fgd_f0_gates import CONTRACT


class BindingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def pin(self, name, value):
        path = self.root/name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value,sort_keys=True)+'\n')
        return {'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}

    def baseline(self, rows, manifest_hash):
        request = dict(audio='synthetic-audio',kind='cheap',runtime='a'*64)
        key = hashlib.sha256(json.dumps(request,sort_keys=True).encode()).hexdigest()
        folder = 'owner/metrics/'+key+'/'
        intent = self.pin(folder+'intent.json',request)
        scored = self.pin(folder+'result.json',dict(request=request,value={'ssim':.6}))
        seal = self.pin(folder+'complete.json',dict(result_sha256=scored['sha256']))
        new = {'metrics/'+key:scored['sha256']}
        audit = self.pin('owner/fgd-baseline-scored/metric-audit.json',dict(status='PASS',
            pending_intents=0,changed_imported_results=0,sealed_requests=1,imported_requests=0,
            new_requests=1,new_request_results=new))
        lock = self.pin('owner/fgd-baseline-scored/run-lock.json',dict(manifest_sha256=manifest_hash,metric_binding='a'*64))
        result = self.pin('owner/fgd-baseline-scored/result.json',dict(status='COMPLETE_FIXED_TRAIN_DEV_BASELINES',
            manifest_sha256=manifest_hash,metric_audit_sha256=audit['sha256'],official_split='train',role='fgd-dev',
            selection=False,fresh_test_accessed=False,sources=1,samples=7,
            rows=[dict(sample_id=row['id'],source_id=row['source_id'],official_split='train',role='fgd-dev',
                attributes=row['specifics'],clean_sha256='clean') for row in rows],
            clean_rows=[dict(source_id=rows[0]['source_id'],official_split='train',audio_hashes={'clean':'clean','Cv':'cv'},
                scores={'Cv':{'ssim':.6,'visqol':{'value':4.2}}})]))
        collection = self.pin('owner/metadata-collection.json',dict(status='COMPLETE',files=[intent,scored,seal,audit,lock,result]))
        return dict(collection=collection,result=result,metric_audit=audit,run_lock=lock),scored,seal

    def fixture(self):
        evidence = self.pin('causal-source.json',dict(synthetic=True))
        common = dict(sources=40,manifest_sha256='b'*64,evidence=[evidence])
        audit = self.pin('causal-audit.json',dict(common,status='PASS',duplicate_source_shards=0,
            duplicate_record_keys=0,missing_records=0,fresh_test_samples=0,r7_hash_mismatches=0,
            duplicate_new_metric_requests=0,pending_metric_intents=0))
        analysis_data = dict(common,status='COMPLETE',scientific_label='TRAIN_ONLY_EXPLORATORY_CAUSAL_ABLATION',
            decision_branch='CODEC_G2_ALLOWED',g2_allowed=True,extension_required=False,
            measurement_check={'requires_diagnosis':False})
        analysis_data['sources'] = [str(i) for i in range(40)]
        analysis = self.pin('causal-analysis.json',analysis_data)
        all_rows = [dict(id=str(i)+'_deg'+str(j),source_id=str(i),official_split='train',role='fgd-dev',
            specifics=['volume'],prompt='Increase the volume') for i in range(64) for j in range(1,8)]
        manifest = self.pin('manifest.json',dict(role='fgd-dev',sources=64,rows=all_rows))
        sigma = self.pin('sigma.json',dict(status='VERIFIED_TRAIN_LATENT_RMS',sigma=.1,source_analysis_sha256=analysis['sha256']))
        config = self.pin('training-config.json',dict(phase_r_analysis=analysis,sigma_receipt=sigma))
        adapter = self.pin('final-adapter.fixture',dict(synthetic=True))
        training = self.pin('training.json',dict(status='TRAINED_PENDING_F0_DEV_GATE',training_target='C',
            steps=10,fresh_test_scored=False,root_stop_observed=False))
        checkpoint = self.pin('checkpoint.json',dict(step=10,training_target='C',phase='F0-oracle',
            adapter_sha256=adapter['sha256'],config_sha256=config['sha256']))
        evaluation = self.pin('evaluation.json',dict(contract=CONTRACT,noise_recipe=NOISE_RECIPE,
            checkpoint_choice='final_training_checkpoint',checkpoint_sha256=adapter['sha256'],
            training_result_sha256=training['sha256'],sigma_receipt_sha256=sigma['sha256'],
            manifest_sha256=manifest['sha256'],phase_r_analysis_sha256=analysis['sha256'],
            selection=False,fresh_test=False,metric_binding='a'*64))
        owner, self.scored, self.seal = self.baseline(all_rows[:7],manifest['sha256'])
        return dict(phase_r_audit=audit,phase_r_analysis=analysis,manifest=manifest,rows=all_rows[:7],
            sigma_receipt=sigma,training_result=training,training_config=config,checkpoint=adapter,
            checkpoint_receipt=checkpoint,evaluation_spec=evaluation,baseline_owners=[owner])

    def replace(self, spec, key, mutate):
        value = json.loads(Path(spec[key]['path']).read_text())
        mutate(value)
        spec[key] = self.pin('changed-'+key+'.json',value)

    def test_full_synthetic_bindings_reuse_cv_without_execution(self):
        result = verify_f0_evaluation_bindings(self.fixture())
        self.assertEqual(result['status'],'VERIFIED_F0_EVALUATION_INPUT_BINDINGS')
        self.assertEqual((result['metric_calls'],result['model_calls']),(0,0))
        self.assertEqual(len(result['clean_rows']),1)
        self.assertTrue(result['clean_rows'][0]['reused_sealed_reference'])

    def test_missing_prerequisites_refuse(self):
        with self.assertRaisesRegex(ValueError,'remains gated'):
            verify_f0_evaluation_bindings({})

    def test_noncodec_branch_refuses_before_missing_baseline(self):
        spec = self.fixture()
        self.replace(spec,'phase_r_analysis',lambda value:value.update(decision_branch='GENERATION'))
        spec['baseline_owners'] = [{'not_a_receipt':True}]
        with self.assertRaisesRegex(ValueError,'scientific branch'):
            verify_f0_evaluation_bindings(spec)

    def test_changed_collected_metric_bytes_refuse(self):
        spec = self.fixture()
        Path(self.scored['path']).write_text('changed')
        with self.assertRaisesRegex(ValueError,'Changed collected'):
            verify_f0_evaluation_bindings(spec)

    def test_missing_seal_cannot_be_hidden_by_collection(self):
        spec = self.fixture()
        owner = spec['baseline_owners'][0]
        collection = json.loads(Path(owner['collection']['path']).read_text())
        collection['files'] = [pin for pin in collection['files'] if pin!=self.seal]
        owner['collection'] = self.pin('missing-seal-collection.json',collection)
        with self.assertRaisesRegex(ValueError,'seal absent'):
            verify_f0_evaluation_bindings(spec)

    def test_wrong_final_checkpoint_step_refuses(self):
        spec = self.fixture()
        self.replace(spec,'checkpoint_receipt',lambda value:value.update(step=9))
        with self.assertRaisesRegex(ValueError,'final oracle'):
            verify_f0_evaluation_bindings(spec)

    def test_dev_selection_and_noise_recipe_changes_refuse(self):
        for change in [lambda value:value.update(selection=True),
                       lambda value:value.update(noise_recipe={}),
                       lambda value:value.update(checkpoint_choice='best_dev_checkpoint')]:
            spec = self.fixture()
            self.replace(spec,'evaluation_spec',change)
            with self.assertRaises(ValueError):verify_f0_evaluation_bindings(spec)

    def test_partial_source_or_changed_prompt_refuses(self):
        spec = self.fixture()
        spec['rows'] = spec['rows'][:-1]
        with self.assertRaisesRegex(ValueError,'Whole seven'):
            verify_f0_evaluation_bindings(spec)
        spec = self.fixture()
        spec['rows'][0]['prompt'] = 'changed'
        with self.assertRaisesRegex(ValueError,'Changed or duplicate'):
            verify_f0_evaluation_bindings(spec)

    def test_duplicate_metric_owner_refuses(self):
        spec = self.fixture()
        spec['baseline_owners'] *= 2
        with self.assertRaisesRegex(ValueError,'Duplicate original'):
            verify_f0_evaluation_bindings(spec)

    def test_stopped_training_and_runtime_mismatch_refuse(self):
        spec = self.fixture()
        self.replace(spec,'training_result',lambda value:value.update(root_stop_observed=True))
        with self.assertRaisesRegex(ValueError,'uninterrupted'):
            verify_f0_evaluation_bindings(spec)
        spec = self.fixture()
        self.replace(spec,'evaluation_spec',lambda value:value.update(metric_binding='c'*64))
        with self.assertRaisesRegex(ValueError,'runtimes differ'):
            verify_f0_evaluation_bindings(spec)


if __name__=='__main__':
    unittest.main(verbosity=2)
