"""Paired floor effects on synthetic raw slots, including nested weighting and a bad join."""
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT/'src/lanes/c3'),str(ROOT/'scripts/lanes/c3')]
from sonic_floor_contrasts_v35 import compute, PANELS, WEIGHTINGS
from sonic_val_tables_v35 import MODELS


class FloorContrasts(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        # Two variants in track 1, two tracks credited to A, and a track with unknown credit.
        slots = [('1',1,'dark',1.),('1',2,None,3.),('2',1,'comp',5.),
                 ('3',1,'volume',9.),('4',1,None,12.),('5',1,'xband',99.)]
        self.credits = {s:dict(credited_artist=c,reason='' if c else 'unknown') for s,c in
                        [('1','A'),('2','A'),('3','B'),('4',''),('5','C')]}
        self.roster, self.records = [], []
        for j,(sid,number,fault,delta) in enumerate(slots):
            key = f'{sid}_deg{number}'
            self.roster.append(dict(row_id=key,source_id=sid,design_role='held_out_for_design',inner_split='val',
                                    focus_union=True,focus_fault=fault,vocal_label='vocal'))
            for i,model in enumerate(MODELS):
                floor = 10 + j*2 + i
                ids = {f:hashlib.sha256((key+f).encode()).hexdigest() for f in ('x','c','cv','s')}
                if sid=='5' and i==2:
                    ids['cv'] = 'f'*64
                self.records.append(dict(row_id=key,source_id=sid,separator=model,reference='z(C)',recipe='fixture',
                                         input_sha256=ids,d_X_C=.1,d_C_C=0.,d_Cv_C=floor+delta+i,
                                         d_S_C=.9,d_S_Cv=floor-.5+i/4,floor=floor))
        self.spec = dict(roster=self.roster,analysis_row_ids=[r['row_id'] for r in self.roster],credits=self.credits,
                         draws=401,seed=20261120,recipe='fixture')
        self.members = {}
        for panel,fault in PANELS:
            for weighting in WEIGHTINGS:
                pairs = {(r['row_id'],r['source_id']) for r in self.roster
                         if (fault is None or r['focus_fault'] is not None)
                         and (weighting=='equal_track_all' or self.credits[r['source_id']]['credited_artist'])}
                for kind in ('localisation','separator_floor'):
                    self.members[kind,panel,weighting] = pairs
        self.path = Path(self.tmp.name)/'records.jsonl'

    def run_comparison(self):
        self.path.write_text(''.join(json.dumps(r)+'\n' for r in self.records))
        return compute(self.spec,[self.path],self.members)

    def test_pair_before_averaging_and_resampling(self):
        rows, members, checks = self.run_comparison()
        self.assertEqual((len(rows),len(checks)),(24,4))
        self.assertTrue(all(r['row_id']!='5_deg1' for r in members))
        for r in rows:
            i=MODELS.index(r['separator'])
            if r['contrast']=='B_minus_F':
                np.testing.assert_allclose([r[k] for k in ('estimate','ci95_low','ci95_high')], -.5+i/4, atol=1e-12)
            elif r['panel']=='vocal':
                units=np.array([2,5,9,12] if r['weighting']=='equal_track_all' else [3.5,9]) + i
                idx=np.random.default_rng(20261120).integers(len(units),size=(401,len(units)))
                lo,hi=np.quantile(units[idx].mean(axis=1),[.025,.975])
                np.testing.assert_allclose([r['estimate'],r['ci95_low'],r['ci95_high']],[units.mean(),lo,hi])
            if r['panel']=='vocal' and r['weighting']=='equal_credit':
                self.assertEqual((r['n_tracks'],r['n_variants'],r['n_units'],r['n_artists']), (3,4,2,2))
            if r['panel']=='vocal_any_focus_single':
                self.assertEqual((r['n_tracks'],r['n_variants']), (3,3))
        self.assertTrue(all(not row['parent_membership_match'] and row['draw_values_checked']==401*6 for row in checks))

    def test_missing_original_slot_and_duplicate(self):
        self.records=[r for r in self.records if (r['row_id'],r['separator'])!=('3_deg1',MODELS[1])]
        rows, members, _=self.run_comparison()
        self.assertTrue(all(r['row_id']!='3_deg1' for r in members))
        self.assertTrue(all(r['n_variants']==4 for r in rows if r['panel']=='vocal' and r['weighting']=='equal_track_all'))
        self.records.append(self.records[0])
        with self.assertRaisesRegex(ValueError,'duplicate'):
            self.run_comparison()


if __name__=='__main__':
    unittest.main()
