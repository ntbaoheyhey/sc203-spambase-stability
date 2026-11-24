import csv
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np


class PQSupport(unittest.TestCase):
    def test_shared_knot_is_one_alpha_and_flat_segment_has_many(self):
        modules = Path(__file__).resolve().parents[3]/'src/lanes/c3'
        with patch.object(sys, 'path', [str(modules), *sys.path]):
            import pq_support_v34 as checker
        grid = np.array([[0,1,2], [0,1,1], [0,2,0], [0,1,0]], dtype=float)
        endpoints = np.column_stack(([1,1,1,2], grid[:,0], grid[:,-1]))
        result = checker.complete_grid_counts(endpoints[:,:,None],grid[:,:,None],np.arange(4)[:,None])
        self.assertEqual(result, dict(draws=4, between_ends=2, supported=3, interior_only=1,
                                      missing=1, multiple_alpha=2, flat=1))

    def test_endpoint_and_interior_counts_keep_the_same_sources(self):
        modules = Path(__file__).resolve().parents[3]/'src/lanes/c3'
        with patch.object(sys, 'path', [str(modules), *sys.path]):
            import pq_support_v34 as checker
        members = {}
        scores = {}
        for source in range(32):
            for variant in range(7):
                key = f'{source:02d}-{variant}'
                members[key] = dict(source_id=f'{source:02d}', vocal_label='vocal' if source<17 else 'instrumental',
                                    types=['dark' if source<28 and variant==0 else 'noise'], hidden_clipping=[False])
                s,x = (2.,4.) if source%2 else (4.,2.)
                grid = {arm:3. for arm in checker.BLENDS}
                grid.update(S=s, X=x, BLEND_02=5., BLEND_09=1.)
                for w,pq in zip((0,250,500,750,1000),(s,3.,5.,1.,6.)):
                    grid[f'IAD_SONIC_w{w:04d}'] = pq
                for arm,pq in grid.items():
                    scores[key,arm] = {'pq':pq}
        def sample(n):
            return np.array([np.arange(n),np.zeros(n,int),np.ones(n,int),np.arange(n)[::-1]])
        with tempfile.TemporaryDirectory() as tmp, patch.object(checker,'draws',side_effect=sample):
            out = Path(tmp)
            for missing in (False,True):
                if missing:
                    del scores['00-0','BLEND_02']
                checker.summarize(dict(rows=members,data=[[k,a,v] for (k,a),v in scores.items()]),
                                  out,include_covariance=True)
                with (out/'e3_focus_covariance.csv').open() as stream:
                    self.assertEqual(list(csv.DictReader(stream)),[])
                with (out/'e3_pq_support.csv').open() as stream:
                    rows = list(csv.DictReader(stream))
                self.assertEqual(len(rows),10)
                for row in rows:
                    strength = row['arm'][-4:]
                    self.assertEqual(int(row['grid_subset_draws']), 4)
                    self.assertEqual(int(row['grid_subset_interior_only']), 4 if strength in ('0500','0750') else 0)
                    self.assertEqual(int(row['grid_subset_missing']), 4 if strength=='1000' else 0)
                    self.assertEqual(int(row['n_sources']),32 if row['scope']=='DEV_FIT32' else 28)
                    self.assertEqual(int(row['endpoint_supported_draws']),4 if strength in ('0000','0250') else 0)
                    if strength=='0000':
                        self.assertEqual(int(row['equal_either']),4)
                    if missing:
                        self.assertEqual(int(row['n_full_grid_sources']),int(row['n_sources'])-1)
                        self.assertEqual((row['interior_only_draws'],row['no_crossing_draws']),('',''))
                    else:
                        self.assertEqual(int(row['interior_only_draws']),4 if strength in ('0500','0750') else 0)
                        self.assertEqual(int(row['no_crossing_draws']),4 if strength=='1000' else 0)
