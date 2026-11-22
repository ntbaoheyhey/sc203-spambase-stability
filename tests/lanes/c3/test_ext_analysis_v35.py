"""Synthetic checks for C1-163 matching, quiet references, grouped weights and historical source counts."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'src/lanes/c3'))
import ext_summary_v35 as panel
from sonic_val_precision_v35 import matched


class ExternalAnalysis(unittest.TestCase):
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
        self.assertEqual(next(r for r in detail if r['row_id']=='one-comp' and r['model']==panel.MODELS[0])['reason'],'MISSING_X_OR_S')
        at=lambda group:next(r for r in table if r['panel']==group and r['model']==panel.MODELS[0]
                             and r['weighting']=='song' and r['endpoint']=='S_minus_X')
        self.assertEqual(at('pooled')['n_songs'],0)
        self.assertAlmostEqual(at('dark')['estimate'],-.2)


if __name__=='__main__':
    unittest.main()
