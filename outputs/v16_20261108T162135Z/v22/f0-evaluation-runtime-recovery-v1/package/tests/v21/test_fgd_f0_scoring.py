"""Synthetic F0 metric ownership and reuse tests; no real metric execution."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock

import sonic_panel.fgd_f0_scoring as module
from sonic_panel.fgd_f0_gates import ARMS


class ScoringTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)

    def pin(self,path):
        return dict(path=str(path),sha256=module.sha256_file(path))

    def put(self,path,value):
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(json.dumps(value,sort_keys=True)+'\n')
        return self.pin(path)

    def cache(self):
        root=self.root/'original'
        request=dict(audio='a'*64,clean='b'*64,kind='cheap',attributes=[],runtime='c'*64)
        key='metrics/'+hashlib.sha256(json.dumps(request,sort_keys=True).encode()).hexdigest()
        self.put(root/key/'intent.json',request)
        result_pin=self.put(root/key/'result.json',dict(request=request,value={'ssim':0.5}))
        self.put(root/key/'complete.json',dict(result_sha256=result_pin['sha256']))
        audit=self.put(root/'fgd-baseline-scored/metric-audit.json',dict(status='PASS',pending_intents=0,
            changed_imported_results=0,sealed_requests=1,imported_requests=0,new_requests=1,
            new_request_results={key:result_pin['sha256']}))
        result=self.put(root/'fgd-baseline-scored/result.json',dict(metric_audit_sha256=audit['sha256']))
        lock=self.put(root/'fgd-baseline-scored/run-lock.json',{})
        files=[self.pin(path) for path in sorted(root.rglob('*.json'))]
        collection=self.put(self.root/'collection.json',dict(status='COMPLETE',files=files))
        self.owner=dict(collection=collection,result=result,run_lock=lock,metric_audit=audit)
        self.key=key
        return self.owner

    def repin_cache(self):
        root=Path(self.owner['result']['path']).parent.parent
        audit=self.pin(Path(self.owner['metric_audit']['path']))
        self.owner['metric_audit']=audit
        self.owner['result']=self.put(Path(self.owner['result']['path']),dict(metric_audit_sha256=audit['sha256']))
        self.owner['collection']=self.put(Path(self.owner['collection']['path']),
            dict(status='COMPLETE',files=[self.pin(p) for p in sorted(root.rglob('*.json'))]))

    def render(self):
        root=self.root/'mount/owner/fgd-f0-rendered'
        root.mkdir(parents=True)
        rows=[dict(id='source_deg'+str(i),source_id='source',role='fgd-dev',official_split='train',
            prompt='locked prompt',specifics=['volume']) for i in range(1,8)]
        spec=dict(rows=rows)
        for name in ('manifest','checkpoint','evaluation_spec','sigma_receipt','phase_r_analysis'):
            spec[name]=dict(path='unused',sha256=hashlib.sha256(name.encode()).hexdigest())
        output=[]
        for meta in rows:
            folder=root/meta['id'];folder.mkdir()
            clean=folder/'C.wav';clean.write_bytes(b'fixed synthetic clean')
            waves={}
            for arm in ARMS:
                path=folder/(arm+'.wav');path.write_bytes(('synthetic '+arm).encode())
                waves[arm]=dict(path=str(path.relative_to(root)),sha256=module.sha256_file(path),sample_rate=44100,subtype='PCM_16')
            row=dict(sample_id=meta['id'],source_id='source',role='fgd-dev',official_split='train',
                prompt=meta['prompt'],attributes=meta['specifics'],clean_sha256=module.sha256_file(clean),
                clean_path=str(clean.relative_to(root)),waves=waves,pairing=dict(sample_id=meta['id'],
                prompt=meta['prompt'],shared_perturbed_latent=True,noise_rms_matched_to_X=True,
                training_target='C',checkpoint_selected_on_dev=False,w0_bit_exact=False))
            self.put(folder/'result.json',row);output.append(row)
        result=dict(status='COMPLETE_F0_ORACLE_RENDER_PENDING_SCORE',rows=output,sources=1,samples=7,
            official_split='train',role='fgd-dev',selection=False,fresh_test_accessed=False,
            metric_calls=0,training_steps=0,metric_binding='c'*64)
        for field,name in [('manifest_sha256','manifest'),('checkpoint_sha256','checkpoint'),
                           ('evaluation_spec_sha256','evaluation_spec'),('sigma_receipt_sha256','sigma_receipt'),
                           ('phase_r_analysis_sha256','phase_r_analysis')]:result[field]=spec[name]['sha256']
        result_pin=self.put(root/'result.json',result)
        lock=self.put(root/'run-lock.json',dict(spec=spec,metric_binding='c'*64))
        collection=self.put(self.root/'render-collection.json',dict(status='COMPLETE',
            files=[self.pin(p) for p in sorted(root.rglob('*.json'))]))
        spec['render_owners']=[dict(collection=collection,result=result_pin,run_lock=lock)]
        verified=dict(clean_rows=[dict(source_id='source',clean_sha256=output[0]['clean_sha256'])],metric_binding='c'*64)
        self.spec,self.verified,self.render_root=spec,verified,root
        return module.verify_render_owners(spec,self.root/'mount',verified)

    def test_closed_gate_refuses_before_any_cache_or_metric(self):
        with self.assertRaisesRegex(ValueError,'remains gated'):module.main({})

    def test_original_cache_import_is_hash_identical_and_idempotent(self):
        owner=self.cache();destination=self.root/'destination'
        seals,_=module.import_verified_cache(owner,destination)
        before={str(p.relative_to(destination)):p.read_bytes() for p in destination.rglob('*.json')}
        module.import_verified_cache(owner,destination)
        self.assertEqual(len(seals),1)
        self.assertEqual(before,{str(p.relative_to(destination)):p.read_bytes() for p in destination.rglob('*.json')})

    def test_changed_sealed_metric_refuses_before_import(self):
        owner=self.cache();path=Path(owner['result']['path']).parent.parent/self.key/'result.json'
        path.write_text('{}')
        with self.assertRaisesRegex(ValueError,'evidence changed'):module.import_verified_cache(owner,self.root/'destination')
        self.assertFalse((self.root/'destination').exists())

    def test_false_audit_count_is_checked_against_actual_seals(self):
        owner=self.cache();path=Path(owner['metric_audit']['path']);audit=json.loads(path.read_text())
        audit['sealed_requests']=audit['new_requests']=2
        self.put(path,audit);self.repin_cache()
        with self.assertRaisesRegex(ValueError,'seal count'):module.verified_cache_root(self.owner)

    def test_collection_must_include_every_actual_seal(self):
        owner=self.cache();collection=json.loads(Path(owner['collection']['path']).read_text())
        collection['files']=[p for p in collection['files'] if not p['path'].endswith('/intent.json')]
        owner['collection']=self.put(Path(owner['collection']['path']),collection)
        with self.assertRaisesRegex(ValueError,'absent from collection'):module.verified_cache_root(owner)

    def test_conflicting_imported_evidence_is_preserved(self):
        owner=self.cache();destination=self.root/'destination';folder=destination/self.key
        folder.mkdir(parents=True);path=folder/'result.json';path.write_bytes(b'preserve this conflict')
        with self.assertRaisesRegex(ValueError,'Conflicting'):module.import_verified_cache(owner,destination)
        self.assertEqual(path.read_bytes(),b'preserve this conflict')

    def test_whole_render_owner_and_exact_three_arms_verified(self):
        result=self.render()
        self.assertEqual(set(result),{row['id'] for row in self.spec['rows']})
        self.assertTrue(all(set(row['paths'])==set(ARMS) for row in result.values()))

    def test_changed_mounted_audio_refuses_before_scoring(self):
        records=self.render();first=records['source_deg1'];first['paths']['oracle'].write_bytes(b'changed')
        engine,extra=Mock(),Mock()
        with self.assertRaisesRegex(ValueError,'bytes changed'):module.score_sample(engine,extra,first)
        engine.score.assert_not_called();extra.visqol.assert_not_called()

    def test_render_owner_overlap_and_changed_prompts_refuse(self):
        self.render();self.spec['render_owners']*=2
        with self.assertRaisesRegex(ValueError,'overlapping'):module.verify_render_owners(self.spec,self.root/'mount',self.verified)
        self.spec['render_owners'].pop();self.spec['rows'][0]['prompt']='changed'
        with self.assertRaisesRegex(ValueError,'prompt'):module.verify_render_owners(self.spec,self.root/'mount',self.verified)

    def test_score_only_rendered_arms_never_inherited_cv(self):
        records=self.render();record=records['source_deg1'];engine,extra=Mock(),Mock()
        engine.score.return_value={'ssim':0.8};extra.visqol.return_value={'value':4.1}
        scored=module.score_sample(engine,extra,record)
        self.assertEqual(engine.score.call_count,3);self.assertEqual(extra.visqol.call_count,3)
        self.assertEqual({call.args[0] for call in engine.score.call_args_list},set(record['paths'].values()))
        self.assertTrue(all(call.args[-1]=='cheap' for call in engine.score.call_args_list))
        self.assertEqual(set(scored['scores']),set(ARMS));self.assertFalse(scored['w0_bit_exact'])

    def test_nonfinite_observation_cannot_be_a_successful_score_row(self):
        record=self.render()['source_deg1'];engine,extra=Mock(),Mock()
        engine.score.return_value={'ssim':float('nan')};extra.visqol.return_value={'value':4.1}
        with self.assertRaisesRegex(ValueError,'Nonfinite'):module.score_sample(engine,extra,record)


if __name__=='__main__':unittest.main(verbosity=2)
