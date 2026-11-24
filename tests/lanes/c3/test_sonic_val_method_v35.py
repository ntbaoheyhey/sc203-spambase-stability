"""C1-183 consumes the frozen arm waveforms, reuses blend endpoints and exports technical coverage."""
from copy import deepcopy
import csv
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT/'scripts/lanes/c3'),str(ROOT/'src/lanes/c3')]
from run_sonic_eval_v35 import EVALUATION_SHA,PIN
from run_sonic_selector_v35 import DESIGN,PIPELINE_SHA,REV
from run_sonic_val_method_v35 import (
    GRID, H, ROLE, SUPPORT, add_blend, add_hc1, indexed_manifests, released_rows, unresolved_releases,
)
from sonic_val_method_scores_v35 import measure_vocal_arms,public_status,waveform_identity,write_normalized
from sonic_val_population_v35 import git


class PrimaryMethodInputs(unittest.TestCase):
    def setUp(self):
        self.pipeline=json.loads(git('show',PIN+':docs/v35/sonic_val/pipeline.json'))
        native='stage/sc203-c3-v34-val-eval-stage-e001-r1'
        self.pr5='stage/sc203-c3-v34-val-eval-pr5-e001-r1'
        self.hc1='render/sc203-c2-v35-val-hc1-e001-r1'
        self.blend='control/sc203-c4-v35-val-blend-v001-fixture-r1'
        self.key='A_deg1'
        self.base=dict(row_id=self.key,source_id='A',prompt='p',types=['dark'],vocal_label='vocal')
        loc=dict(ref=native,version=1,sha256='1'*64,path='native/X.flac')
        self.pair=dict(self.base,status='READY',reason='',c=dict(loc,sha256='2'*64,path='native/C.flac'),x=loc)
        self.pred=dict(self.base,status='READY',reason='')
        for asset,name,sha in [('x','X.flac','1'),('s','S.wav','3'),('latent','latents.npz','4')]:
            self.pred[asset]=dict(loc,ref=self.pr5,sha256=sha*64,path=f'val_eval_pr5/items/{self.key}/{name}')
        self.shared=dict(role=ROLE,design_commit=DESIGN,pipeline_sha256=PIPELINE_SHA,roster_sha256=EVALUATION_SHA,
                         dataset_revision=REV,stage_ref=native,stage_sha256='stage-digest',scoring_support=SUPPORT,
                         native_frames=1323000,rows=[self.pred])
        self.native=dict(ref=native,rows=[self.pair])
        self.upstream=dict(ref=self.pr5,version=1,path='val_eval_pr5/manifest.json',sha256='5'*64)
        primary=self.pipeline['primary_method']
        w=self.pipeline['separator_set']['weight_sha256']['htdemucs']
        arm=dict(self.base,status='READY',reason='',arm=H,separator='htdemucs',w=.5,weight_sha256=w,
                 checkpoint_sha256=primary['checkpoint_sha256'],x_sha256='1'*64,latent_sha256='4'*64,
                 export='FLOAT',frames=1323000,channels=2,sample_rate=44100,reused=False,
                 measurement_ref=self.hc1,measurement_version=1,
                 audio=dict(loc,ref=self.hc1,path=f'hc1_val/items/{self.key}/htdemucs/mix.wav',sha256='6'*64))
        self.h=dict(design_commit=DESIGN,role='VAL_PRIMARY',selection_release='C1-171',pipeline_sha256=PIPELINE_SHA,
                    roster_sha256=EVALUATION_SHA,freeze=primary['freeze'],checkpoint_sha256=primary['checkpoint_sha256'],
                    w=.5,weights={'htdemucs':w},scoring_support=SUPPORT,native_frames=1323000,sample_rate=44100,
                    input_manifest=self.upstream,rows=[arm])
        self.b=dict(split='SONIC_VAL',role=ROLE,freeze_commit=self.pipeline['evaluation']['matched_comparator']['freeze'],
                    design_commit=DESIGN,dataset_revision=REV,evaluation_roster_sha256=EVALUATION_SHA,scoring_support=SUPPORT,
                    kernel_ref=self.blend,source_inputs={self.key:{a:self.pred[a] for a in ('x','s')}},rows=[])
        for level in GRID:
            alias={0:'S',100:'X'}.get(level)
            audio=self.pred[alias.lower()] if alias else dict(loc,ref=self.blend,path=f'c4-val-blend/{self.key}/a{level:03d}.wav')
            self.b['rows'].append(dict(row_id=self.key,source_id='A',alpha=level/100,status='READY',audio=audio,alias_of=alias))

    def rows(self,kind='mix'):
        return released_rows([self.base],self.native,self.shared,'stage-digest',kind,kind=='mix',{'stage'})

    def test_primary_role_and_every_interior_without_remeasuring_X(self):
        rows,missing=self.rows()
        add_hc1(rows,self.h,self.hc1,self.upstream,self.pipeline,{'render'},missing)
        for _ in range(2):
            add_blend(rows,self.b,self.pipeline,{'control'},missing)
        self.assertEqual(len(rows[self.key]['arms']),16)  # original H, S and 14 interiors
        self.assertNotIn('X',rows[self.key]['arms'])
        self.assertEqual(rows[self.key]['arms']['S'],self.pred['s'])
        v,_=self.rows('vocal')
        add_blend(v,self.b,self.pipeline,{'control'},[])
        self.assertEqual(len(v[self.key]['arms']),14)
        self.assertNotIn('S',v[self.key]['arms'])

    def test_overlapping_releases_preserve_only_unresolved_arm_reasons(self):
        partial = deepcopy(self.b)
        final = deepcopy(self.b)
        for row in partial['rows']:
            row.update(status='PENDING', reason='Awaiting waveform')
        next(row for row in final['rows'] if row['alpha'] == .10).update(
            status='ERROR', reason='Render failed')
        hc1_pending = deepcopy(self.h)
        hc1_pending['rows'][0].update(status='PENDING', reason='Awaiting H-C1')
        for manifests in ((partial, final), (final, partial)):
            rows, missing = self.rows('vocal')
            ready = add_hc1(rows, hc1_pending, self.hc1, self.upstream, self.pipeline, {'render'}, missing)
            for manifest in manifests:
                ready.update(add_blend(rows, manifest, self.pipeline, {'control'}, missing))
            ready.update(add_hc1(rows, self.h, self.hc1, self.upstream, self.pipeline, {'render'}, missing))
            self.assertIn((self.key, 'S'), ready)
            self.assertIn((self.key, 'X'), ready)
            self.assertNotIn('X', rows[self.key]['arms'])
            self.assertEqual(unresolved_releases(missing, ready),
                             [[self.key, 'BLEND_010', 'Awaiting waveform | Render failed']])

    def test_publication_index_skips_a_completed_but_unreleased_checkpoint(self):
        import hashlib
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp)
            (base/'requests').mkdir()
            idx=base/'requests/index.json'
            slug='sc203-c4-v35-val-blend-v001-0123456789ab-r1'
            file=base/'jobs'/slug.removeprefix('sc203-')/'collected/c4-val-blend/manifest.json'
            file.parent.mkdir(parents=True)
            file.write_text(json.dumps(dict(self.b,kernel_ref='control/'+slug,shard_id='v001',status='FINAL')))
            loc=dict(ref='control/'+slug,version=1,path='c4-val-blend/manifest.json',
                     sha256=hashlib.sha256(file.read_bytes()).hexdigest(),status='FINAL')
            mapping=dict(shards=[dict(shard_id='v001',manifests=[loc]),
                                 dict(shard_id='v005',manifests=[],unreleased_checkpoints=[dict(loc)])])
            idx.write_text(json.dumps(mapping))
            self.assertEqual(indexed_manifests(idx,[]),[file])
            self.assertEqual(indexed_manifests(idx,['v005']),[])
            file.write_text(file.read_text()+' ')
            with self.assertRaisesRegex(ValueError,'original manifest'):
                indexed_manifests(idx,['v001'])

    def test_reused_primary_keeps_its_original_C2_ref(self):
        other='render/sc203-c2-v35-val-hc1-e001-r2'
        rows,missing=self.rows();self.h['rows'][0]['reused']=True
        add_hc1(rows,self.h,other,self.upstream,self.pipeline,{'render'},missing)
        self.assertEqual(rows[self.key]['arms'][H]['ref'],self.hc1)
        self.h['rows'][0]['measurement_ref']=other
        with self.assertRaisesRegex(ValueError,'generating attempt'):
            add_hc1(rows,self.h,other,self.upstream,self.pipeline,{'render'},missing)

    def test_compact_primary_manifest_binds_format_to_original_waveform(self):
        original = deepcopy(self.h['rows'][0])
        compact = deepcopy(original)
        for name in ('checkpoint_sha256', 'export', 'frames', 'channels', 'sample_rate'):
            del compact[name]
        manifest = dict(self.h, rows=[compact])

        def use(report_rows):
            rows, missing = self.rows()
            report = dict(arm=H, model='htdemucs', rows=report_rows)
            add_hc1(rows, manifest, self.hc1, self.upstream, self.pipeline, {'render'}, missing,
                    read_arm=lambda: report)
            return rows[self.key]['arms'][H]

        self.assertEqual(use([original]), original['audio'])
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            use([original, original])
        with self.assertRaisesRegex(ValueError, 'differs from release'):
            use([dict(original, audio=dict(original['audio'], sha256='a'*64))])
        with self.assertRaisesRegex(ValueError, 'Wrong primary render'):
            use([dict(original, export='PCM_16')])
        with self.assertRaisesRegex(ValueError, 'Wrong primary render'):
            use([dict(original, checkpoint_sha256='a'*64)])

    def test_selector_and_changed_waveforms_are_rejected(self):
        rows,_=self.rows()
        with self.assertRaisesRegex(ValueError,'frozen primary'):
            add_hc1(rows,dict(self.h,role='VAL_SELECTOR'),self.hc1,self.upstream,self.pipeline,{'render'},[])
        wrong=deepcopy(self.b);wrong['rows'][0]['audio']=self.pred['x']
        with self.assertRaisesRegex(ValueError,'endpoint alias'):
            add_blend(rows,wrong,self.pipeline,{'control'},[])
        self.pred['x']['sha256']='f'*64
        with self.assertRaisesRegex(ValueError,'native X'):
            self.rows()

    def test_partial_mixture_persists_component_and_exposes_only_status(self):
        rows,_=self.rows();item=rows[self.key]
        scope=dict(role=ROLE,release='C1-183',ref='score/run',roster_sha256=EVALUATION_SHA,
                   pipeline_sha256=PIPELINE_SHA,scoring_support=SUPPORT,stage_ref=self.native['ref'],shared_ref=self.pr5)
        spec=dict(kind='mix',rows=rows,population=scope,components=['pq','fidelity'],recipe='r',missing_at_release=[])
        slot=self.key,'S','pq'
        records={slot:dict(values={'pq':7.123456789},reason='')}
        errors={(self.key,'S','fidelity'):'RuntimeError diagnostic'}
        summary=dict(status='PARTIAL',n_requested=2,n_complete=1,n_sources=1,n_variants=1,n_failures=1,
                     wall_s=1.,n_gpu=0,gpu_hours=0.)
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            public_status(out,spec,summary,records,errors,1,True)
            write_normalized(out,spec,records,errors)
            private=json.loads((out/'mixture.jsonl').read_text())
            self.assertEqual(private['pq'],7.123456789)
            self.assertNotIn('mmsnr',private)
            status=json.loads((out/'status.json').read_bytes())
            self.assertFalse(status['numeric_values_released'])
            self.assertEqual(status['by_metric']['pq']['READY'],1)
            self.assertEqual(status['by_metric']['mmsnr']['ERROR'],1)
            with (out/'coverage.csv').open() as f:
                coverage=list(csv.DictReader(f))
            self.assertTrue(all('value' not in r and r['reason'] in ('','RuntimeError') for r in coverage))
            self.assertNotIn('7.123456789',(out/'status.json').read_text()+(out/'coverage.csv').read_text())
            self.assertEqual(waveform_identity(item,'S',ROLE)['audio'],item['s'])

    def test_technical_collector_checks_S_origin_and_records_a_ref_once(self):
        import run_sonic_val_method_v35 as runner
        from unittest.mock import patch
        rows,_=self.rows()
        scope=dict(role=ROLE,release='C1-183',ref='score/run',roster_sha256=EVALUATION_SHA,
                   pipeline_sha256=PIPELINE_SHA,scoring_support=SUPPORT,stage_ref=self.native['ref'],shared_ref=self.pr5)
        spec=dict(kind='mix',rows=rows,population=scope,components=['pq','fidelity'],recipe='r',missing_at_release=[])
        records={(self.key,'S','pq'):dict(values={'pq':9.99127},reason=''),
                 (self.key,'S','fidelity'):dict(values={'mel_ssim':.12345,'mmsnr':2.55},reason='')}
        summary=dict(status='COMPLETE',n_requested=2,n_complete=2,n_sources=1,n_variants=1,
                     n_failures=0,wall_s=2.,n_gpu=0,gpu_hours=0.)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            out=root/'eval'
            folder=out/'run';folder.mkdir(parents=True)
            for ref,data in [(self.native['ref'],self.native),(self.pr5,self.shared)]:
                parent=out/ref.split('/')[1]
                parent.mkdir();(parent/'manifest.json').write_text(json.dumps(data))
            ledger=root/'RUNS.csv'
            ledger.write_text('id,purpose,configuration,commit,dataset,key_result,gpu_hours,claim_id,n_sources,kaggle_ref,result_path\n')
            public_status(folder,spec,summary,records,{},0,True)
            with patch.object(runner,'OUT',out):
                for _ in range(2):
                    runner.record_terminal('score','run','mix')
                with ledger.open() as stream:
                    released=list(csv.DictReader(stream))
                self.assertEqual(len(released),1)
                self.assertIn('3/3 ô READY',released[0]['key_result'])
                self.assertNotIn('9.99127',ledger.read_text())
                coverage=folder/'coverage.csv'
                coverage.write_text(coverage.read_text().replace(self.pred['s']['sha256'],'d'*64))
                with self.assertRaisesRegex(ValueError,'canonical endpoint'):
                    runner.record_terminal('score','run','mix')

    def test_vocal_uses_each_models_own_clean_and_reuses_it_per_track(self):
        rows,_=self.rows()
        row=rows[self.key];row['c']['sample']=1;row['arms']['S']=dict(row['s'],sample=4)
        rows['A_deg2']=dict(row,row_id='A_deg2',arms={H:dict(row['s'],sample=3)})
        coefficients={'m1':2.,'m2':.5}
        calls=[];records={};errors={}
        def extract(model,loc):
            calls.append((model,loc['sample']))
            return coefficients[model]*loc['sample']
        def checked(left,right):
            d=abs(left-right)
            return dict(distance=d,distance_k4=d)
        def save(slot,values,reason):
            records[slot]=values
        measure_vocal_arms(rows,coefficients,extract,checked,records,errors,save,lambda:None,float('inf'))
        self.assertFalse(errors)
        for model,multiplier in coefficients.items():
            self.assertEqual(calls.count((model,1)),1)
            self.assertEqual(records[self.key,'S',model]['distance'],3*multiplier)
            self.assertEqual(records['A_deg2',H,model]['distance'],2*multiplier)
        before=list(calls)
        measure_vocal_arms(rows,coefficients,extract,checked,records,errors,save,lambda:None,float('inf'))
        self.assertEqual(before,calls)


class MethodRuntimeTests(unittest.TestCase):
    def test_mixture_normal_entry_and_resume_with_synthetic_models(self):
        import os
        import shutil
        from unittest.mock import Mock,patch
        from types import SimpleNamespace
        import numpy as np
        import ext_assess_v35 as worker
        from sonic_val_private_tables_v35 import verify_method_checkpoint

        c=dict(ref='test/stage',version=1,path='ref.flac',sha256='c'*64)
        s=dict(ref='test/pr5',version=1,path='s.wav',sha256='e'*64)
        key='track_deg1'
        item=dict(row_id=key,source_id='track',c=c,s=s,x=dict(s,path='unused.flac'),effect='dark',arms={'S':s})
        source=dict(account='synthetic',design=PIN,kind='mix',population=dict(role=ROLE,release='C1-183',ref='test/run'),
                    rows={key:item},components=['pq','fidelity'],catalog={'track':{'credited_artist':''}},
                    recipe='same',resume=[],missing_at_release=[],files={},worker_seconds=120)
        signals={'ref.flac':np.ones((8,2),dtype='float32'),'s.wav':np.full((8,2),3.,dtype='float32')}
        written={}
        def write(path,wave,rate,subtype):
            self.assertEqual((rate,subtype),(44100,'FLOAT'))
            written[str(path)]=wave
        ns={'logmel':lambda a:a,'MEL':{'compute_ssim':lambda a,b:float(a.mean()-b.mean())}}
        model=Mock()
        model.forward.side_effect=lambda paths:[{'PQ':float(written[str(paths[0]['path'])].mean())}]
        msr=lambda a,b,rate:{'value':float(a.mean()+b.mean())}
        modules={'torch':SimpleNamespace(set_num_threads=Mock()),
                 'soundfile':SimpleNamespace(write=write),
                 'src.lanes.c3.eval.scorer_v33':SimpleNamespace(configure_runtime=lambda *a,**k:{'metric_pins':{}},
                                                                 Scorer=lambda *a,**k:SimpleNamespace(engine=SimpleNamespace(ns=ns))),
                 'src.lanes.c3.eval.sonicmaster_types':SimpleNamespace(evaluate=Mock()),
                 'src.lanes.c3.eval.msr':SimpleNamespace(multi_mel_snr=msr),
                 'src.lanes.c3.eval.lsd':SimpleNamespace(log_spectral_distance=Mock()),
                 'src.lanes.c3.devfit32_batch_v34':SimpleNamespace(load_quality_model=lambda *a:model),
                 'stage_metric_cache':SimpleNamespace(main=lambda pins:None)}
        previous_cwd=Path.cwd()
        previous_path=sys.path.copy()
        with tempfile.TemporaryDirectory() as tmp,patch.dict(sys.modules,modules),patch.object(
                worker,'native_reader',return_value=lambda ref,path,checksum:signals[path]):
            runtime=Path(tmp)/'kaggle'
            inputs=runtime/'input'
            work=runtime/'working'
            work.mkdir(parents=True)
            inputs.mkdir()
            try:
                os.chdir(work)
                output=Path('val_method_scores')
                worker.main(deepcopy(source),output)
                private=json.loads((output/'mixture.jsonl').read_bytes())
                self.assertEqual((private['pq'],private['mel_ssim'],private['mmsnr']),(3.,2.,4.))
                raw_status=json.loads((output/'result.json').read_bytes())
                self.assertEqual(verify_method_checkpoint(output/'records.jsonl',[private],raw_status,'mixture'),2)
                with self.assertRaisesRegex(ValueError,'measurement differs'):
                    verify_method_checkpoint(output/'records.jsonl',[dict(private,pq=2.)],raw_status,'mixture')
                with self.assertRaisesRegex(ValueError,'waveform differs'):
                    verify_method_checkpoint(output/'records.jsonl',[dict(private,clean_sha256='1'*64)],raw_status,'mixture')
                self.assertEqual(model.forward.call_count,1)
                snapshot=inputs/'prior'/'val_method_scores'
                snapshot.mkdir(parents=True)
                shutil.copyfile(output/'records.jsonl',snapshot/'records.jsonl')
                worker.main(dict(deepcopy(source),resume=['test/prior']),output)
                self.assertEqual(model.forward.call_count,1)
                public=json.loads((output/'status.json').read_bytes())
                self.assertEqual((public['n_reused_components'],public['n_complete']),(2,2))
                self.assertEqual(json.loads((output/'mixture.jsonl').read_bytes()),private)
                changed=deepcopy(source)
                changed['rows'][key]['c']=dict(c,sha256='9'*64)
                with self.assertRaisesRegex(ValueError,'differs from checkpoint'):
                    worker.main(dict(changed,resume=['test/prior']),output)
            finally:
                os.chdir(previous_cwd)
                sys.path[:]=previous_path
