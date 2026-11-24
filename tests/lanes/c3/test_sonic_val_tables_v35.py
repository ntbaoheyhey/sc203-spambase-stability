"""Regression checks for repeated VAL variants, endpoint-specific missingness and PQ crossings."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import csv
import hashlib
import sys
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT/'src/lanes/c3'),str(ROOT/'scripts/lanes/c3')]
from run_sonic_val_tables_v35 import IDS, MODEL, credit_fixture, fixture_inputs, run_fixture
from run_sonic_val_analysis_v35 import registered_credits
from run_sonic_eval_v35 import SHARDS, stage_spec
from sonic_val_tables_v35 import ANY_FOCUS_SINGLE, ARMS, H, MODELS, SEED, WEIGHTINGS, ValTables, evaluation_tables, group_tracks, write_registered_tables
from sonic_val_eligibility_v35 import AnalysisPopulation, EXCLUDED_ROWS
from sonic_quartet_coverage_v35 import quartet_coverage


class ValTableTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.roster=stage_spec(SHARDS)['rows']

    def test_joint_quartet_counts_use_row_ids_and_require_the_floor_separately(self):
        roster = {s + str(i): dict(source_id=s, credit='' if s == 'b' else s.upper(), shard='e001')
                  for s in 'abc' for i in (1, 2)}
        models = ('htdemucs', 'scnet_small', 'melband_kj')
        common = {'a1', 'a2', 'b1', 'c1'}
        members, margins = [], []
        for model, extra in zip(models, ('c2', 'b2', 'c2')):
            for analysis in ('localisation', 'separator_floor'):
                keys = common | {extra}
                if model == 'htdemucs' and analysis == 'separator_floor':
                    keys.remove('c1')
                cell = dict(analysis=analysis, separator=model, panel='vocal', weighting='equal_track_all')
                margins.append(dict(cell, eligible_variants=len(roster), finite_paired_variants=len(keys),
                                    finite_paired_tracks=len({roster[k]['source_id'] for k in keys})))
                for key, track in roster.items():
                    members.append(dict(cell, row_id=key, source_id=track['source_id'],
                                        credited_artist=track['credit'], included=str(key in keys),
                                        finite_paired=str(key in keys)))
        total = quartet_coverage(members, margins, roster, models, ['e001'])[-1]
        self.assertEqual([total[m + '_quartet_variants'] for m in models], [5, 5, 5])
        self.assertEqual((total['common_quartet_variants'], total['common_quartet_floor_variants']), (4, 3))
        self.assertEqual((total['tracks_all_variants'], total['tracks_some_variants'], total['tracks_no_variants']),
                         (1, 1, 1))
        self.assertEqual((total['some_but_not_all_separators'], total['credit_known_variants']), (2, 2))
        self.assertNotIn('common_focus_single_variants', total)
        faults = {'a1': 'dark', 'a2': 'dark', 'b1': None, 'b2': 'xband', 'c1': 'comp', 'c2': 'volume'}
        tagged = {k: dict(r, focus_fault=faults[k], shard='e001' if r['source_id'] == 'a' else 'e002')
                  for k, r in roster.items()}
        first, second, pooled = quartet_coverage(members, margins, tagged, models, ['e001', 'e002'])
        self.assertEqual((pooled['eligible_focus_single_tracks'], pooled['eligible_focus_single_variants']), (3, 5))
        self.assertEqual((first['common_focus_single_tracks'], first['common_focus_single_variants']), (1, 2))
        self.assertEqual((second['common_focus_single_variants'], second['missing_focus_single_variants']), (0, 3))
        self.assertEqual((first['eligible_dark_tracks'], first['common_dark_tracks']), (1, 1))
        self.assertEqual((second['eligible_comp_tracks'], second['common_comp_tracks']), (1, 0))
        self.assertEqual([pooled['missing_' + fault + '_variants'] for fault in ('dark', 'xband', 'comp', 'volume')],
                         [0, 1, 1, 1])
        del tagged['b1']['focus_fault']
        with self.assertRaisesRegex(ValueError, 'Incomplete registered FOCUS'):
            quartet_coverage(members, margins, tagged, models, ['e001', 'e002'])
        mixture = {'a2': 'a', 'b1': 'b', 'c1': 'c'}
        joined = quartet_coverage(members, margins, roster, models, ['e001'], mixture_rows=mixture)[-1]
        self.assertEqual((joined['mix_17_variants'], joined['quartet_floor_mix_17_variants'],
                          joined['quartet_floor_missing_mix_17']), (3, 2, 1))
        self.assertEqual((joined['matched_credit_tracks'], joined['matched_credit_variants'],
                          joined['matched_credits']), (1, 1, 1))
        with self.assertRaisesRegex(ValueError, 'registered vocal row and track'):
            quartet_coverage(members, margins, roster, models, ['e001'], mixture_rows={'a1': 'b'})
        with self.assertRaisesRegex(ValueError, 'Incomplete'):
            quartet_coverage(members[1:], margins, roster, models, ['e001'])

    def test_c1_177_production_tables(self):
        summary,rows=run_fixture(draws=701)
        self.assertEqual(summary['repeated_single_fault_track_pairs'],25)
        self.assertEqual(summary['variants_per_track_histogram'],{1:46,2:17,3:3,7:213})
        self.assertEqual(Counter(r['case'] for r in rows),{'fixture_all_three':3,'fixture_missing_second_variant':3})
        self.assertTrue(all(r['synthetic'] for r in rows))

    def test_complementary_retry_values_preserve_waveform_identity(self):
        roster,_,mix,_=fixture_inputs(self.roster)
        baseline=mix[0]
        first=dict(baseline,mel_ssim=None,mmsnr=None,reason='FIDELITY_PENDING',audio_sha256='a'*64)
        next_attempt=dict(baseline,pq=None,reason='PQ_REUSED',audio_sha256='a'*64)
        combined=ValTables(roster,mixture=[first,next_attempt,*mix[1:]])
        self.assertEqual(combined.matched_pq(draws=31),ValTables(roster,mixture=mix).matched_pq(draws=31))
        with self.assertRaisesRegex(ValueError,'waveform or recipe'):
            ValTables(roster,mixture=[first,dict(next_attempt,audio_sha256='b'*64)])

    def test_legacy_release_notice_yields_to_an_observed_partial_measurement(self):
        roster, _, mix, _ = fixture_inputs(self.roster)
        measured = dict(mix[0], mmsnr=None, reason='FIDELITY_ERROR')
        key = measured['row_id'], measured['arm']
        notice = dict(row_id=key[0], source_id=measured['source_id'], arm=key[1],
                      reason='Awaiting waveform', release_missing=True)
        self.assertEqual(ValTables(roster, mixture=[notice]).mix[key]['reason'], 'Awaiting waveform')
        for observations in ([notice, measured], [measured, notice]):
            result = ValTables(roster, mixture=observations).mix[key]
            self.assertEqual(result['reason'], 'FIDELITY_ERROR')
            self.assertEqual(result['pq'], measured['pq'])
            self.assertIsNone(result['mmsnr'])
            self.assertNotIn('release_missing', result)

    def test_any_missing_primary_fidelity_excludes_both_on_that_row_only(self):
        roster,_,mix,voice=fixture_inputs(self.roster)
        next(r for r in mix if r['row_id']==IDS[1] and r['arm']==ARMS[4])['mmsnr']=float('inf')
        tables=ValTables(roster,mixture=mix,vocal=voice)
        outcomes,members=tables.matched_pq('dark',draws=101)
        self.assertEqual({r['endpoint'] for r in outcomes},{'mel_ssim','mmsnr'})
        self.assertTrue(all(r['n_tracks']==2 and r['n_variants']==2 for r in outcomes))
        self.assertAlmostEqual(outcomes[0]['matching_pq'],.15)
        self.assertEqual({r['row_id']:r['weight'] for r in members},{IDS[0]:.5,IDS[1]:0.,IDS[2]:.5})
        self.assertIn(ARMS[4]+'.mmsnr',next(r['reason'] for r in members if r['row_id']==IDS[1]))
        vocal,_=tables.matched_pq('dark',separator=MODEL,draws=101)
        self.assertEqual(vocal[0]['n_variants'],3)
        self.assertAlmostEqual(vocal[0]['matching_pq'],.5)

    def test_pooled_has_no_point_even_if_some_draws_cross(self):
        roster,_,mix,_=fixture_inputs(self.roster)
        count=503
        expected=np.random.default_rng(SEED).integers(2,size=(count,2))
        for r in mix:
            if r['arm']==H:
                r['pq']=.7 if r['row_id']==IDS[2] else 1.7
        results,_=ValTables(roster,mixture=mix).matched_pq(draws=count)
        for r in results:
            self.assertIsNone(r['oriented_effect'])
            self.assertEqual(r['alpha_roots'],[])
            self.assertEqual(r['n_cross'],int(np.all(expected==0,axis=1).sum()))
            self.assertEqual(r['n_missing_intersection'],count-r['n_cross'])
            self.assertIsNotNone(r['ci95_low'])
        for r in mix:
            if r['arm']==H:r['pq']=2.
        results,_=ValTables(roster,mixture=mix).matched_pq(draws=count)
        self.assertTrue(all(r['ci95_low'] is None and r['n_cross']==0 and r['n_missing_intersection']==count for r in results))

    def test_direct_B_is_required_and_each_separator_has_its_own_intersection(self):
        roster,loc,_,_=fixture_inputs(self.roster)
        other=[dict(r,separator=MODELS[1]) for r in loc]
        loc[1]['d_S_Cv']=None
        calc=ValTables(roster,localisation=[*loc,*other,*other])
        primary,member=calc.localise(MODEL,'dark',draws=99)
        self.assertTrue(all(r['n_variants']==2 for r in primary))
        self.assertIn('d_S_Cv',next(r['reason'] for r in member if r['row_id']==IDS[1]))
        b=next(r for r in primary if r['endpoint']=='B')
        self.assertAlmostEqual(b['estimate'],(.35+.42)/2)
        self.assertTrue(all(r['n_variants']==3 for r in calc.localise(MODELS[1],'dark',draws=99)[0]))
        with self.assertRaises(ValueError):
            ValTables(roster,localisation=[*loc,dict(loc[0],d_X_C=10.)])
        with self.assertRaises(ValueError):
            ValTables(roster,localisation=[dict(loc[0],reference='recorded V')])

    def shared_quartet_fixture(self):
        rows, loc, _, _ = fixture_inputs(self.roster)
        records = {}
        for i, model in enumerate(MODELS):
            for row in loc:
                key = row['row_id']
                hashes = {f: hashlib.sha256((key+f).encode()).hexdigest() for f in ('x','c','cv','s')}
                records[key, model] = dict(row, separator=model, input_sha256=hashes,
                                           d_Cv_C=row['d_Cv_C'] + i/10, floor=.25)
        return rows, records

    def test_quartet_coverage_uses_the_shared_waveform_sample(self):
        rows, records = self.shared_quartet_fixture()
        records[IDS[2], MODELS[-1]]['input_sha256']['s'] = 'f' * 64
        credits = {r['source_id']: dict(credited_artist=r['source_id'], reason='') for r in rows}
        roster = {r['row_id']: dict(source_id=r['source_id'], credit=r['source_id'], focus_fault=r['focus_fault'],
                                    shard='e004' if r['row_id'] == IDS[2] else 'e001') for r in rows}
        mixture = {key: r['source_id'] for key, r in roster.items()}
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            tables = write_registered_tables(folder, rows, localisation=records.values(), credits=credits,
                                             analyses=('localisation', 'floor'), faults=(None,),
                                             common_quartet=True, draws=11)
            with (folder / 'membership.csv').open(newline='') as stream:
                members = list(csv.DictReader(stream))
            with (folder / 'coverage.csv').open(newline='') as stream:
                margins = list(csv.DictReader(stream))
        first, fourth, pooled = quartet_coverage(members, margins, roster, MODELS, ['e001', 'e004'],
                                                 mixture_rows=mixture)
        for table in ('common_localisation', 'common_floors'):
            for row in tables[table]:
                self.assertEqual((row['n_tracks'], row['n_variants']),
                                 (pooled['common_quartet_floor_tracks'], pooled['common_quartet_floor_variants']))
        self.assertEqual([pooled[m + '_quartet_variants'] for m in MODELS], [3, 3, 3])
        self.assertEqual((pooled['common_quartet_floor_tracks'], pooled['common_quartet_floor_variants']), (1, 2))
        self.assertEqual((first['finite_outside_common_variants'], fourth['finite_outside_common_variants']), (0, 1))
        self.assertEqual((fourth['common_focus_single_tracks'], fourth['missing_dark_variants']), (0, 1))
        self.assertEqual((pooled['distinct_credits'], pooled['quartet_floor_mix_17_variants']), (1, 2))

        # For an explicitly shared parent, missing all six shared cells is an incomplete export.
        legacy_members = [r for r in members if not r['analysis'].startswith('common_')]
        legacy_margins = [r for r in margins if not r['analysis'].startswith('common_')]
        old = quartet_coverage(legacy_members, legacy_margins, roster, MODELS, ['e004'])[-1]
        self.assertEqual(old['common_quartet_floor_variants'], 3)
        self.assertNotIn('finite_outside_common_variants', old)
        with self.assertRaisesRegex(ValueError, 'Missing original quartet or floor coverage'):
            quartet_coverage(legacy_members, legacy_margins, roster, MODELS, ['e004'], require_common=True)

        # The published count for this one cell agrees with its rows, but the six sets now differ.
        def selected_floor(row):
            return (row['analysis'] == 'common_separator_floor' and row['separator'] == MODELS[0]
                    and row['weighting'] == 'equal_track_all')

        for row in members:
            if row['row_id'] == IDS[0] and selected_floor(row):
                row.update(included='False', finite_paired='False')
        for row in margins:
            if selected_floor(row):
                row['finite_paired_variants'] = '1'
        with self.assertRaisesRegex(ValueError, 'memberships disagree'):
            quartet_coverage(members, margins, roster, MODELS, ['e004'], require_common=True)

    def test_shared_quartet_intersects_all_floors_before_weighting(self):
        rows, records = self.shared_quartet_fixture()
        first, second = rows[0]['source_id'], rows[2]['source_id']
        credits = {first: dict(credited_artist='A', reason=''), second: dict(credited_artist='', reason='UNKNOWN')}
        options = dict(faults=('dark',), analyses=('localisation','floor'), draws=37, credits=credits)
        whole = evaluation_tables(rows, localisation=records.values(), common_quartet=True, **options)
        self.assertEqual(whole['common_localisation'], whole['localisation'])
        self.assertEqual(whole['common_floors'], whole['floors'])
        records[IDS[0], MODELS[0]]['d_S_Cv'] = None
        paired = evaluation_tables(rows, localisation=records.values(), common_quartet=True, **options)
        indices = np.random.default_rng(SEED).integers(2, size=(37,2))
        for r in paired['common_localisation']:
            if r['endpoint']=='A' and r['weighting']==WEIGHTINGS[0]:
                # Lexicographic track order, one retained variant of each track.
                values = np.array([records[k,r['separator']]['d_Cv_C'] for k in (IDS[2],IDS[1])])
                bounds = np.quantile(values[indices].mean(axis=1), [.025,.975])
                self.assertEqual((r['n_tracks'],r['n_variants']), (2,2))
                np.testing.assert_allclose([r['estimate'],r['ci95_low'],r['ci95_high']], [values.mean(),*bounds])
        records[IDS[1], MODELS[1]]['floor'] = None
        tables = evaluation_tables(rows, localisation=records.values(), common_quartet=True, **options)
        separate = [r for r in tables['localisation'] if r['endpoint']=='A' and r['weighting']==WEIGHTINGS[0]]
        self.assertEqual([r['n_variants'] for r in separate], [2,3,3])
        for row in tables['common_localisation'] + tables['common_floors']:
            self.assertEqual((row['n_registered_tracks'],row['n_registered_variants']), (2,3))
            self.assertEqual((row['n_primary_tracks'],row['n_primary_variants']), (1,1))
            if row['weighting'] != WEIGHTINGS[0]:
                self.assertEqual((row['n_tracks'],row['draws'],row['estimate']), (0,0,None))
            elif row['endpoint']=='A':
                value = records[IDS[2],row['separator']]['d_Cv_C']
                np.testing.assert_allclose([row['estimate'],row['ci95_low'],row['ci95_high']], value)
        for r in tables['membership']:
            if r['analysis'] in ('common_localisation','common_separator_floor'):
                self.assertEqual(r['finite_paired'], r['row_id']==IDS[2])
                self.assertEqual(r['weight'], float(r['row_id']==IDS[2] and r['weighting']==WEIGHTINGS[0]))

    def test_shared_quartet_requires_four_bound_waveforms_across_retries(self):
        rows, records = self.shared_quartet_fixture()
        for asset in ('x','c','cv','s'):
            with self.subTest(asset=asset):
                hashes = records[IDS[0], MODELS[2]]['input_sha256']
                original = hashes[asset]
                hashes[asset] = 'f'*64
                calc = ValTables(rows, localisation=records.values(), common_quartet=True)
                self.assertIn('IDENTITY_MISMATCH', calc.quartet_gaps[IDS[0]])
                hashes[asset] = original
        del records[IDS[1], MODELS[1]]['input_sha256']['c']
        partial = records[IDS[2], MODELS[0]]
        retry = dict(partial)
        partial['d_S_Cv'] = None
        unbound = {k:v for k,v in retry.items() if k!='input_sha256'}
        inputs = [*records.values(), unbound]
        for sequence in (inputs, list(reversed(inputs))):
            calc = ValTables(rows, localisation=sequence, common_quartet=True)
            self.assertEqual(set(calc.quartet_gaps), {IDS[1],IDS[2]})
            self.assertIn('MISSING_IDENTITY', calc.quartet_gaps[IDS[1]])
            restored = ValTables(rows, localisation=[*sequence,retry], common_quartet=True)
            self.assertEqual(set(restored.quartet_gaps), {IDS[1]})
        excluded = next(r for r in self.roster if r['row_id'] in EXCLUDED_ROWS)
        population = AnalysisPopulation([*rows,excluded], IDS)
        malformed = dict(unbound,row_id=excluded['row_id'],source_id=excluded['source_id'],d_X_C='excluded')
        calc = ValTables(population, localisation=[*inputs,retry,malformed], common_quartet=True)
        self.assertEqual(set(calc.quartet_gaps), {IDS[1]})

    def test_empty_panel_has_no_draws_or_confidence_interval(self):
        empty=ValTables(self.roster)
        results,members=empty.localise(MODEL,'dark',draws=10)
        self.assertTrue(all(r['n_registered_tracks']==35 and r['n_registered_variants']==38 for r in results))
        self.assertTrue(all(r['n_tracks']==r['n_variants']==r['draws']==0 and r['ci95_low'] is None for r in results))
        self.assertTrue(all(r['weight']==0 and r['reason'] for r in members))

    def test_registered_vocal_single_fault_union_and_win_denominator(self):
        tables=evaluation_tables(self.roster,faults=(ANY_FOCUS_SINGLE,),separators=(MODEL,),draws=7)
        for cell in [*tables['localisation'],*tables['matched']]:
            self.assertEqual((cell['panel'],cell['n_registered_tracks'],cell['n_registered_variants']),
                             ('vocal_any_focus_single',138,188))
        self.assertEqual(len(tables['matched']),1)
        roster,_,mix,_=fixture_inputs(self.roster)
        for cell in ValTables(roster,mixture=mix).matched_pq(draws=701)[0]:
            self.assertGreater(cell['n_missing_intersection'],0)
            self.assertEqual(cell['win_fraction_all_draws'],cell['n_positive']/701)

    def test_registered_credits_preserve_tracks_and_recompute_supported_draws(self):
        example,_ = credit_fixture(draws=701)
        self.assertEqual(example['cases']['equal_credit']['n_credits'],2)
        eligible = AnalysisPopulation(self.roster).rows
        values = {r['row_id']:np.array([0.]) for r in eligible}
        credits = registered_credits()
        counts = [group_tracks(eligible,values,{},credits,w).counts for w in WEIGHTINGS]
        self.assertEqual([(r['n_tracks'],r['n_variants'],r['n_credits']) for r in counts],
                         [(275,1562,258),(271,1534,258),(271,1534,258)])
        self.assertTrue(all(r['n_missing_credit_tracks']==4 and r['n_missing_credit_variants']==28 for r in counts))


if __name__=='__main__':
    unittest.main()
