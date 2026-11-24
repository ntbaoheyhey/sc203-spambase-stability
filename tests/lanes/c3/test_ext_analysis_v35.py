"""Checks for C1-163 matching, quiet references, grouped weights and historical source counts."""
import csv
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

import numpy as np

ROOT=Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT/'src/lanes/c3'), str(ROOT/'scripts/lanes/c3')]
import ext_summary_v35 as panel
import run_ext_summary_v35 as runner
from sonic_val_precision_v35 import matched


class ExternalAnalysis(unittest.TestCase):
    def test_summary_uses_each_exact_producer_before_save(self):
        same_owner = 'vanthinhh/sc203-c3-v34-ext-assess-mix-s001-blend-r1'
        slug = 'sc203-c3-v34-ext-assess-mix-s002-s004-xs-r1'
        wrong, original = 'vanthinhh/'+slug, 'cementtttt/'+slug
        spec = dict(part='matched', refs=[same_owner, wrong])
        def state(owner, ref):
            self.assertEqual(owner, ref.split('/')[0])
            return ('COMPLETE' if ref in (same_owner, original) else None), {}
        with patch.object(runner, 'exact_ref_before_submit', side_effect=state), \
             patch.object(runner, 'program', return_value='worker'), patch.object(runner, 'submit') as save:
            with self.assertRaisesRegex(ValueError, wrong):
                runner.submit_summary('vanthinhh', 'summary', spec)
            save.assert_not_called()
            spec['refs'] = [same_owner, original]
            runner.submit_summary('vanthinhh', 'summary', spec)
            save.assert_called_once_with('vanthinhh', 'summary', 'worker', kernels=[same_owner, original], timeout=2700)

    def test_all_roots_on_nonmonotone_curve(self):
        curve=np.zeros((17,3))
        curve[:,0]=np.r_[.5,[0,1,.5,.5]+[1]*12]
        curve[0,1:]=9;curve[1:,1]=np.arange(16);curve[1:,2]=np.arange(16)[::-1]
        roots=panel.all_roots(curve)
        self.assertIn((2,0),roots)
        self.assertIn((2,1),roots)
        expected=panel.independent_effect(curve)
        np.testing.assert_allclose(matched(curve[None])[0],expected)
        curve[0,0]=1.1
        self.assertTrue(np.isnan(panel.independent_effect(curve)).all())
        self.assertTrue(np.isnan(matched(curve[None])).all())

    def test_pooled_sources_keep_all_four_faults_and_artist_weights(self):
        roster={s:{'credited_artist':a} for s,a in [('song1','A'),('song2','A'),('song3','B')]}
        rows={(s,e):v for s,v in [('song1',2),('song2',2),('song3',0)] for e in panel.EFFECTS}
        ids,artists,data=panel.average_sources(rows,roster,'pooled')
        self.assertEqual(len(ids),3)
        self.assertAlmostEqual(np.mean(panel.population(data,artists,'artist')),1)
        self.assertAlmostEqual(np.mean(panel.population(data,artists,'song')),4/3)
        del rows['song2','volume']
        self.assertEqual(len(panel.average_sources(rows,roster,'pooled')[0]),2)
        self.assertEqual(len(panel.average_sources(rows,roster,'dark')[0]),3)

    def test_localisation_preserves_quiet_and_missing_rows(self):
        sources={'one':{'credited_artist':'A'},'two':{'credited_artist':'B'}}
        rows=[dict(row_id=s+'-'+e,source_id=s,effect=e) for s in sources for e in panel.EFFECTS]
        clean=[dict(source_id=s,credited_artist=source['credited_artist'],model=m,active=s=='one',
                    upstream_stem_note='bleed' if s=='one' else '',d_clean_original=.25,d_codec_original=.5)
               for s,source in sources.items() for m in panel.MODELS]
        scores={(r['row_id'],arm,m):{'distance':d} for r in rows for arm,d in [('X',.5),('S',.3)] for m in panel.MODELS}
        del scores['one-comp','X',panel.MODELS[0]]
        with patch.object(panel,'DRAWS',37):
            table,detail=panel.localise(dict(catalog=sources,rows=rows,clean=clean),scores)
        self.assertEqual(len(detail),24)
        self.assertTrue(all(r['reason']=='V_BELOW_THRESHOLD' for r in detail if r['source_id']=='two'))
        self.assertEqual(next(r for r in detail if r['row_id']=='one-comp' and r['model']==panel.MODELS[0])['reason'],'MISSING_X')
        at=lambda group:next(r for r in table if r['panel']==group and r['model']==panel.MODELS[0]
                             and r['weighting']=='song' and r['endpoint']=='S_minus_X')
        self.assertEqual(at('pooled')['n_songs'],0)
        self.assertAlmostEqual(at('dark')['estimate'],-.2)


    def test_four_versions_use_the_same_tracks_weights_and_draws(self):
        artists = dict(a='duo', b='duo', c='solo1', d='solo2', quiet='guest')
        active = ['a', 'b', 'c', 'd']
        catalog = {sid: {'credited_artist': artist} for sid, artist in artists.items()}
        rows = [dict(row_id=f'{sid}-{fault}', source_id=sid, effect=fault)
                for sid in artists for fault in panel.EFFECTS]
        clean, scores, expected = [], {}, {}
        for i, (sid, artist) in enumerate(artists.items(), 1):
            c, cv = i / 10, (i + 1) ** 2 / 100
            for model in panel.MODELS:
                clean.append(dict(source_id=sid, credited_artist=artist, model=model,
                                  active=sid != 'quiet', upstream_stem_note='', d_clean_original=c,
                                  d_codec_original=cv))
            for j, fault in enumerate(panel.EFFECTS):
                x, restored = (i + j) / 10, (2 * i + j) ** 2 / 100
                expected[sid, fault] = [c, cv, x, restored, cv - c, restored - x]
                for model in panel.MODELS:
                    for arm, value in [('X', x), ('S', restored)]:
                        scores[f'{sid}-{fault}', arm, model] = {'distance': value}

        demucs, scnet, melband = panel.MODELS
        del scores['c-comp', 'X', demucs]
        scores['d-volume', 'S', scnet] = {'distance': None}
        spec = dict(catalog=catalog, rows=rows, clean=clean)
        with patch.object(panel, 'DRAWS', 97):
            table, detail = panel.localise(spec, scores, {('d-volume', 'S', scnet): 'extraction failed'})

        self.assertEqual(len(detail), len(rows) * len(panel.MODELS))
        details = {(row['row_id'], row['model']): row for row in detail}
        self.assertEqual(details['c-comp', demucs]['reason'], 'MISSING_X')
        self.assertEqual(details['d-volume', scnet]['reason'], 'MISSING_S (extraction failed)')
        self.assertIsNotNone(details['d-volume', scnet]['d_X'])
        self.assertTrue(all(row['reason'] == 'V_BELOW_THRESHOLD' for row in detail if row['source_id'] == 'quiet'))

        endpoints = ['C', 'Cv', 'X', 'S', 'Cv_minus_C', 'S_minus_X']
        for model in (demucs, scnet, melband):
            for group in ('pooled', *panel.EFFECTS):
                tracks = active.copy()
                if model == demucs and group in ('pooled', 'comp'):
                    tracks.remove('c')
                if model == scnet and group in ('pooled', 'volume'):
                    tracks.remove('d')
                faults = panel.EFFECTS if group == 'pooled' else [group]
                rows_for_group = [r for r in detail if r['model'] == model and r['effect'] in faults]
                flag = 'eligible_pooled' if group == 'pooled' else 'eligible_per_fault'
                self.assertEqual({r['source_id'] for r in rows_for_group if r[flag]}, set(tracks))
                songs = np.array([np.mean([expected[sid, fault] for fault in faults], axis=0) for sid in tracks])
                names = sorted({artists[sid] for sid in tracks})
                by_artist = np.array([songs[[artists[sid] == name for sid in tracks]].mean(axis=0) for name in names])
                for weight, data in [('song', songs), ('artist', by_artist)]:
                    ix = np.random.default_rng(20261120).integers(len(data), size=(97, len(data)))
                    lo, hi = np.quantile(data[ix].mean(axis=1), [.025, .975], axis=0)
                    summary = {r['endpoint']: r for r in table
                               if (r['model'], r['panel'], r['weighting']) == (model, group, weight)}
                    self.assertEqual(set(summary), set(endpoints))
                    for j, endpoint in enumerate(endpoints):
                        r = summary[endpoint]
                        self.assertEqual((r['n_songs'], r['n_artists'], r['n_variants']),
                                         (len(tracks), len(names), len(tracks) * len(faults)))
                        np.testing.assert_allclose([r['estimate'], r['ci95_low'], r['ci95_high']],
                                                   [data[:, j].mean(), lo[j], hi[j]], atol=1e-14)

        clean[0]['d_clean_original'] = float('nan')
        with patch.object(panel, 'DRAWS', 17):
            _, detail = panel.localise(spec, scores)
        nonfinite = next(r for r in detail if r['row_id'] == 'a-dark' and r['model'] == demucs)
        self.assertEqual(nonfinite['reason'], 'NONFINITE_C')
        self.assertIsNone(nonfinite['d_C'])
        self.assertFalse(nonfinite['eligible_pooled'])


class VocalAgreement(unittest.TestCase):
    def test_input_binding_uses_the_published_k4_table(self):
        folder = 'outputs/lanes/c3/ext_v34'
        name = 'sc203-c3-v34-ext-vocal-signs-40-k4-r1'
        result_pin = '0a2156390f653bcc94b5ef898b8685f4385f4f11'
        result = json.loads(subprocess.check_output(['git', 'show', f'{result_pin}:{folder}/{name}/result.json'], cwd=ROOT))
        # Only the operator's environment check is a fixture. The specification reads the Git evidence.
        with patch.object(runner, 'guard', autospec=True):
            spec = runner.agreement_specification('cementtttt/'+name)
        for field in ('ref', 'source_pin', 'source_versions', 'result_sha256'):
            self.assertEqual(spec[field], result[field], field)
        self.assertEqual(list(spec['catalog']), sorted(spec['catalog']))
        self.assertEqual(list(spec['energies']), sorted(spec['energies']))
        self.assertEqual(spec['detail_sha256'], '36ce1b56440ee5d54d015e97d2756d430f16a261ad74437e97cdd586c4cef7f2')
        self.assertEqual(spec['source_versions'], {s:1 for s in [*spec['refs'],spec['agreement_parent']]})
        active = {r['source_id'] for r in spec['clean'] if r['active']}
        parent = spec['agreement_parent'].split('/')[1]
        detail = subprocess.check_output(['git', 'show', f"{spec['source_pin']}:{folder}/{parent}/per_variant.csv"],
                                         cwd=ROOT, encoding='utf-8')
        registered = {(r['row_id'], r['source_id'], r['effect'], r['credited_artist'], r['active'] == 'True')
                      for r in csv.DictReader(io.StringIO(detail))}
        packaged = {(r['row_id'], r['source_id'], r['effect'], spec['catalog'][r['source_id']]['credited_artist'],
                     r['source_id'] in active) for r in spec['rows']}
        self.assertEqual(packaged, registered)
        self.assertEqual((len(spec['rows']),len(active),len({spec['catalog'][s]['credited_artist'] for s in active})),
                         (160,38,30))

    def test_four_categories_and_unrounded_values(self):
        near = np.nextafter(1., 2.) - 1.
        for changes, label in [([near, near, near], 'positive'), ([-near]*3, 'negative'),
                               ([near, 0., -near], 'zero'), ([near, -near, near], 'mixed'),
                               ([near, None, 0.], 'missing'), ([np.inf, -near, near], 'missing')]:
            with self.subTest(changes=changes):
                self.assertEqual(panel.vocal_direction(changes), label)

    def test_shared_song_draws_and_equal_artist_sensitivity(self):
        artists = {'a':'duo','b':'duo','c':'solo','d':'quiet'}
        catalog = {s:{'credited_artist':a} for s,a in artists.items()}
        active = {s:s!='d' for s in artists}
        labels = {'a':'positive','b':'positive','c':'negative','d':'negative'}
        cells = {(s,f):label for s,label in labels.items() for f in panel.EFFECTS}
        cells['b','xband']='missing'
        cells['a','comp']='zero'
        cells['c','comp']='mixed'
        with patch.object(panel,'DRAWS',120):
            table = {(r['fault'],r['weighting']):r for r in panel.agreement_rates(cells,catalog,active)}
            idx = panel.indices(3)
        self.assertAlmostEqual(table['dark','song']['positive_rate'],2/3)
        self.assertEqual(table['dark','artist']['positive_rate'],.5)
        self.assertEqual(table['comp','song']['any_zero'],1)
        self.assertEqual(table['comp','song']['mixed'],1)
        self.assertEqual(table['xband','song']['reference_inactive'],1)
        self.assertEqual(table['xband','song']['missing_or_nonfinite'],1)
        self.assertEqual(table['xband','artist']['positive_rate'],.5)
        for fault,values in [('dark',[1.,1.,0.]),('xband',[1.,np.nan,0.])]:
            sampled=np.array(values)[idx]
            kept=sampled[np.isfinite(sampled).any(axis=1)]
            result=table[fault,'song']
            self.assertEqual(result['valid_draws'],len(kept))
            np.testing.assert_allclose([result['positive_ci95_low'],result['positive_ci95_high']],
                                       np.quantile(np.nanmean(kept,axis=1),[.025,.975]))

    def test_raw_checkpoint_disagreement_and_paired_missing_values(self):
        spec={'catalog':{'a':{'credited_artist':'A'}},'clean':[{'source_id':'a','active':True}],
              'rows':[dict(source_id='a',row_id=f,effect=f) for f in panel.EFFECTS]}
        scores, detail = {}, []
        for fault in panel.EFFECTS:
            for model in panel.MODELS:
                value=None if (fault,model)==('dark','htdemucs') else 1.1
                detail.append(dict(row_id=fault,model=model,source_id='a',effect=fault,credited_artist='A',
                                   active='True',d_X='1',d_S='' if value is None else str(value)))
                scores[fault,'X',model]={'distance':1.}
                scores[fault,'S',model]={'distance':value}
        with patch.object(panel,'DRAWS',8):
            table=panel.vocal_agreement(spec,scores,detail)
        self.assertEqual(table[0]['missing_or_nonfinite'],1)
        self.assertIsNone(table[0]['positive_rate'])
        self.assertEqual(table[0]['valid_draws'],0)
        scores['comp','S','htdemucs']['distance']=1.100001
        with self.assertRaisesRegex(ValueError,'original X/S'):
            panel.vocal_agreement(spec,scores,detail)


if __name__=='__main__':
    unittest.main()
