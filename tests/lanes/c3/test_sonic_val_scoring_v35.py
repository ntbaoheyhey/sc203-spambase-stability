"""Synthetic paired selector runs, frozen thresholds and metadata-only evaluation membership."""
from contextlib import redirect_stdout
import hashlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT/'src/lanes/c3'), str(ROOT/'scripts/lanes/c3')]
from sonic_selector_scores_v35 import paired, timing_evidence
from run_sonic_eval_v35 import SHARDS, stage_spec


class SonicValScoring(unittest.TestCase):
    def test_collector_checks_full_selection_identity_and_published_means(self):
        from run_sonic_selector_scores_v35 import PIN, PIPELINE_SHA, ROSTER, ROSTER_SHA, git, verify_complete_selection
        from sonic_selector_scores_v35 import write_csv

        rule = json.loads(git('show', PIN + ':docs/v35/sonic_val/pipeline.json'))['selection']
        arms = rule['input_separator_arm_ids']
        roster = json.loads(ROSTER.read_bytes())['rows']
        rows = [dict(row_id=r['row_id'], source_id=r['source_id'], model=m, arm=arm,
                     pq=6.5, visqol=3.0, mel_ssim=0.75) for r in roster for m, arm in arms.items()]
        summaries = [dict(model=m, endpoint=k, estimate=rows[0][k], n_tracks=24, n_rows=168)
                     for m in arms for k in ('pq', 'visqol', 'mel_ssim')]
        result = dict(status='COMPLETE', roster_sha256=ROSTER_SHA, pipeline_sha256=PIPELINE_SHA,
                      complete_track_ids=sorted({r['source_id'] for r in roster}),
                      paired_row_ids=[r['row_id'] for r in roster], expected_measurements=1512,
                      completed_measurements=1512, quality_survivors=[list(arms)] * 3)
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder/'result.json').write_text(json.dumps(result))
            write_csv(folder/'measurements.csv', rows[0].keys(), rows)
            write_csv(folder/'paired.csv', summaries[0].keys(), summaries)
            with redirect_stdout(io.StringIO()) as output:
                verify_complete_selection(folder)
            self.assertIn('1512 finite selector measurements and 9 means', output.getvalue())

            summaries[0]['estimate'] += 0.01
            write_csv(folder/'paired.csv', summaries[0].keys(), summaries)
            with self.assertRaisesRegex(ValueError, 'Published selector mean'):
                verify_complete_selection(folder)
            rows[0]['arm'] = rows[1]['arm']
            write_csv(folder/'measurements.csv', rows[0].keys(), rows)
            with self.assertRaisesRegex(ValueError, 'swapped'):
                verify_complete_selection(folder)

            rows[0]['arm'] = arms[rows[0]['model']]
            partial = [dict(row, visqol=row['visqol'] if i < 477 else '', mel_ssim='')
                       for i, row in enumerate(rows)]
            write_csv(folder/'measurements.csv', partial[0].keys(), partial)
            (folder/'paired.csv').unlink()
            (folder/'result.json').write_text(json.dumps(dict(
                status='PARTIAL', roster_sha256=ROSTER_SHA, pipeline_sha256=PIPELINE_SHA,
                expected_measurements=1512, completed_measurements=981)))
            with redirect_stdout(io.StringIO()) as output:
                verify_complete_selection(folder)
            self.assertIn('PARTIAL', output.getvalue())
            self.assertIn('981/1512 finite values (pq 504/504, visqol 477/504, mel_ssim 0/504)', output.getvalue())

    def test_distinct_timing_chain_never_supplies_quality(self):
        from types import SimpleNamespace
        from run_sonic_selector_scores_v35 import restored_audio, specification
        with tempfile.TemporaryDirectory() as tmp:
            manifest=Path(tmp)/'manifest.json'
            manifest.write_text(json.dumps({'selector_purpose':'timing_only'}))
            with self.assertRaisesRegex(ValueError,'quality render'):
                specification(SimpleNamespace(render_manifest=manifest))
        timing='reader/sc203-c2-v35-selector-val24-timing-r1'
        loc=dict(ref=timing,version=1,path='selector/items/test.wav',sha256='a'*64)
        with self.assertRaisesRegex(ValueError,'timing replicate'):
            restored_audio(dict(audio=loc,reused=True),'reader/sc203-c2-v35-selector-val24-r1',{'reader'})

    def test_complete_tracks_and_sequential_tolerances(self):
        models=['htdemucs','scnet_small','melband_kj']
        rows=[]
        for i in range(24):
            for variant in range(1,8):
                for j,m in enumerate(models):
                    rows.append(dict(source_id=str(i),row_id=f'{i}_deg{variant}',model=m,arm=m,
                                     pq=[7.,6.955,6.90][j]+i/1000,visqol=[3.,3.016,3.5][j],
                                     mel_ssim=[.65,.66,.76][j]))
        means,result=paired(rows,models,dict(zip(models,[.35,.32,.03])),draws=113)
        self.assertEqual(len(means),9)
        self.assertTrue(all(r['n_tracks']==24 and r['n_rows']==168 for r in means))
        self.assertEqual(result['quality_survivors'],[models[:2]]*3)
        self.assertEqual(result['fastest_supported_configuration'],'scnet_small')
        _, result=paired(rows,models,{'htdemucs':.35},draws=13)
        self.assertIsNone(result['fastest_supported_configuration'])
        rows[-1]['pq']=None
        means,result=paired(rows,models,dict(zip(models,[.35,.32,.03])),draws=17)
        self.assertEqual(len(result['paired_row_ids']),167)
        self.assertTrue(all(r['n_tracks']==23 and r['n_rows']==161 for r in means))
        self.assertFalse(result['quality_survivors'])
        self.assertIsNone(result['fastest_supported_configuration'])

    def test_reused_waveform_keeps_original_c2_producer(self):
        from run_sonic_selector_scores_v35 import restored_audio
        current='readerA/sc203-c2-v35-selector-val-r2'
        prior='readerB/sc203-c2-v35-selector-val-r1'
        owners={'readerA','readerB'}
        audio=dict(ref=prior,version=1,path='selector/items/42_deg1/htdemucs/mix.wav',sha256='a'*64)
        reused=dict(row_id='42_deg1',separator='htdemucs',audio=audio,reused=True,measurement_ref=prior,measurement_version=1)
        self.assertEqual(restored_audio(reused,current,owners),audio)
        fresh=dict(row_id='42_deg1',separator='htdemucs',audio=dict(audio,ref=current),reused=False)
        self.assertEqual(restored_audio(fresh,current,owners),fresh['audio'])
        for invalid in (dict(reused,reused=False),dict(reused,measurement_ref=current),
                        dict(reused,measurement_version=2),dict(reused,audio=dict(audio,ref='outside/sc203-c2-v35-selector-r1'))):
            with self.assertRaises(ValueError): restored_audio(invalid,current,owners)

    def test_selector_paths_bind_the_variant_and_input_separator_even_for_identical_bytes(self):
        from run_sonic_selector_scores_v35 import restored_audio
        ref='reader/sc203-c2-v35-selector-val24-r1'
        rows = []
        for key, model in [('42_deg1', 'htdemucs'), ('42_deg1', 'scnet_small'), ('43_deg2', 'htdemucs')]:
            audio = dict(ref=ref, version=1, path=f'selector/items/{key}/{model}/mix.wav', sha256='a'*64)
            row = dict(row_id=key, separator=model, reused=False, audio=audio)
            self.assertEqual(restored_audio(row, ref, {'reader'}), audio)
            rows.append(row)
        for other in rows[1:]:
            with self.subTest(locator=other['audio']['path']), self.assertRaisesRegex(ValueError, 'row and separator'):
                restored_audio(dict(rows[0], audio=other['audio']), ref, {'reader'})

    def test_timing_requires_disjoint_valid_measurements(self):
        spec=dict(models={'net':'A'},render_ref='c2/output',pr5='c3/pr5')
        data=[dict(row_id=str(i),model='net',pq=1.,visqol=1.,mel_ssim=.5) for i in range(168)]
        timings=[dict(row_id=str(i),arm='A',status='READY',reused='False',frames='1323000',
                      sample_rate='44100',measurement_ref='c2/output') for i in range(168)]
        upstream=dict(ref='c3/pr5',n_reused=0,pr5_worker_wall_s=240,setup_s=12,
                      hardware={'matches_registered_hardware':True})
        arm=dict(post_pr5_wall_s=300,reconstructed_full_pipeline_s=528,reconstructed_s_per_audio_s=528/5040)
        result=dict(pr5_stage=upstream,arms={'net':arm})
        out, seconds=timing_evidence(result,spec,data,timings)
        self.assertEqual(out[0]['native_audio_s'],5040)
        self.assertEqual(seconds['net'],528/5040)
        timings[0]['reused']='True'
        _, seconds=timing_evidence(result,spec,data,timings)
        self.assertIsNone(seconds['net'])

    def test_clean_reference_joins_by_input_bytes_and_resumes_original_locator(self):
        from sonic_val_codec_v35 import CleanReferences
        stage = 'owner/stage'
        keys = ['1_deg1', '1_deg2', '2_deg1']
        hashes = ['a'*64, 'a'*64, 'b'*64]
        staged = {k: dict(row_id=k, source_id=k.split('_')[0], status='READY',
                          c=dict(ref=stage, version=1, path=f'val_eval_stage/items/{k}/C.flac', sha256=h))
                  for k,h in zip(keys,hashes)}
        spec = dict(ref='owner/new',stage=stage,previous=[],recipe='same',design_commit='design',
                    pipeline_sha256='pipe',roster_sha256='role')
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out = root/'new'/'val_eval_pr5'
            first = CleanReferences(spec,out,root/'stage'/'manifest.json',staged,root)
            self.assertEqual(len(first.rows), 2)
            self.assertEqual(first.rows[hashes[0]]['source_ids'], ['1'])
            previous = root/'previous'/'val_eval_pr5'/'codec.json'
            previous.parent.mkdir(parents=True)
            locator=dict(ref='owner/previous', version=1, path='val_eval_pr5/clean/'+hashes[0]+'/Cv_FLOAT.wav',
                         sha256='3'*64)
            saved=dict(first.rows[hashes[0]],status='READY',reason='',cv=locator)
            previous.write_text(json.dumps(dict(ref='owner/previous', recipe='same', role='held_out_for_design',rows=[saved])))
            spec['previous']=[dict(ref='owner/previous',codec_sha256=hashlib.sha256(previous.read_bytes()).hexdigest())]
            second=CleanReferences(spec,out,root/'stage'/'manifest.json',staged,root)
            self.assertEqual(second.rows[hashes[0]]['cv'],locator)
            emitted=json.loads((out/'codec.json').read_bytes())
            self.assertEqual((emitted['n_requested'],emitted['n_ready'],emitted['n_reused']), (2,1,1))

    def test_native_cache_status_excludes_numeric_held_out_scores(self):
        import csv
        from sonic_native_cache_v35 import coverage
        loc=dict(ref='fixture/native',version=1,path='items/1/X.flac',sha256='a'*64)
        spec=dict(design='test',recipe='recipe',catalog={'1':{}},population=dict(role='held_out_for_design',scorer_sha256='z'),
                  rows={'1_deg1':dict(source_id='1',x=loc,c=loc)})
        scores={('1_deg1','X','pq'):{'values':{'pq':5.7891234}},
                ('1_deg1','X','fidelity'):{'values':{'mel_ssim':.9123456,'mmsnr':None}}}
        with tempfile.TemporaryDirectory() as directory:
            out=Path(directory)
            coverage(spec,scores,{},out,True)
            raw=(out/'status.json').read_text()+(out/'coverage.csv').read_text()
            self.assertNotIn('5.7891234',raw); self.assertNotIn('0.9123456',raw)
            status=json.loads((out/'status.json').read_bytes())
            self.assertEqual(status['n_valid_by_metric'],dict(pq=1,mel_ssim=1,mmsnr=0))
            self.assertEqual(status['n_paired_rows'],0)
            with (out/'coverage.csv').open() as f: row=next(csv.DictReader(f))
            self.assertEqual((row['mmsnr_status'],row['c_sha256']),('UNDEFINED',loc['sha256']))
            from run_sonic_native_scores_v35 import check_coverage
            check_coverage(spec,status,[row])
            with self.assertRaises(ValueError): check_coverage(spec,status,[dict(row,c_sha256='changed')])
            with self.assertRaises(ValueError): check_coverage(spec,status,[dict(row,pq=.9)])
            with self.assertRaises(ValueError): check_coverage(spec,dict(status,n_paired_rows=1),[row])

    def test_overlap_distinguishes_identical_excerpts_and_repeated_variants(self):
        from sonic_val_clean_overlap_v35 import overlap_rows
        def source(role,sid,flac,native,scored):
            return dict(role=role,source_id=sid,clean_flac_sha256=flac,native_pcm_sha256=native,
                        scored_pcm_sha256=scored)
        repeated=source('selector','a','1','u','x')
        results=overlap_rows([repeated,repeated,source('held','b','2','v','x'),source('held','c','3','v','y')])
        self.assertEqual([(row['measure'],row['n_sources'],row['crosses_roles']) for row in results],
                         [('native_pcm_sha256',2,False),('scored_pcm_sha256',2,True)])

    def test_registered_evaluation_shards_are_disjoint_from_selector(self):
        # This reads source IDs and variant metadata only.
        samples=[stage_spec(part) for part in (SHARDS[:1],SHARDS[1:4],SHARDS[4:8],SHARDS[8:])]
        keys=[r['row_id'] for group in samples for r in group['rows']]
        tracks=[s for group in samples for s in group['source_ids']]
        self.assertEqual(len(set(keys)),1580)
        self.assertEqual(len(keys),len(set(keys)))
        self.assertEqual(len(set(tracks)),279)
        self.assertEqual(len(tracks),len(set(tracks)))
        self.assertFalse(set(tracks).intersection(samples[0]['selector_source_ids']))
        self.assertEqual(sum(r['vocal_label']=='vocal' for group in samples for r in group['rows']),1491)


if __name__ == '__main__':
    unittest.main()
