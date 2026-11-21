import csv
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.lanes.c3.vocal_panel_v34 import main


class VocalSubset(unittest.TestCase):
    def test_reference_with_other_variants_joins_only_on_the_eq_panel(self):
        rows, distances = [], []
        model = 'synthetic'
        for i in range(9):
            for variant in (0,1):
                key, sid = f'{i}-{variant}', str(i)
                arms = {'C':{'sha256':'C'+sid},'S':{'sha256':'S'+key}}
                if variant==1:
                    arms['DEEPAFX_ST_EQ']={'sha256':'E'+key}
                rows.append(dict(row_id=key,source_id=sid,arms=arms))
                for arm, pin in arms.items():
                    if arm=='C' or (i==8 and variant==1 and arm=='S'):
                        continue
                    distances.append(dict(row_id=key,source_id=sid,model=model,arm=arm,arm_sha=pin['sha256'],
                                          clean_sha='C'+sid,recipe='recipe',distance=2. if arm=='S' else 1.,
                                          floor=.5 if arm=='S' else .6))
        with TemporaryDirectory() as temp:
            out=Path(temp)
            main(dict(rows=rows,pin={'models':[model]},recipe='recipe',resume_rows=distances,summary_only=True),out)
            with (out/'vocal_summary.csv').open() as f:
                eq=next(r for r in csv.DictReader(f) if r['arm']=='DEEPAFX_ST_EQ')
            self.assertEqual((eq['n_arm_sources'],eq['n_target'],eq['n_sources'],eq['n_pairs']),('9','9','8','8'))
            self.assertAlmostEqual(float(eq['recovery']),2/3)
            with (out/'vocal_sources.csv').open() as f:
                sources={r['source_id']:r for r in csv.DictReader(f) if r['arm']=='DEEPAFX_ST_EQ'}
            self.assertEqual(len(sources),9)
            self.assertEqual((sources['8']['n_scored'],sources['8']['d_reference']),('1',''))
            self.assertEqual((float(sources['0']['numerator']),float(sources['0']['denominator'])),(1.,1.5))
            with (out/'vocal_focus_eq.csv').open() as f:
                paired={r['reference']:r for r in csv.DictReader(f)}
            self.assertEqual((paired['S']['n_sources'],float(paired['S']['hi'])),('8',-1.))
            self.assertEqual(paired['M1']['n_sources'],'0')
