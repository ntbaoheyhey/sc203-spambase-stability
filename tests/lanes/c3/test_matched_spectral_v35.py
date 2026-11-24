import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np


class MatchedSpectral(unittest.TestCase):
    def test_opposite_directions_missing_roots_and_partial_source(self):
        modules=Path(__file__).resolve().parents[3]/'src/lanes/c3'
        with patch.object(sys,'path',[str(modules),*sys.path]):
            import matched_spectral_v35 as worker
        members,scores={},{}
        grid=['w0','w25','w50','w75','w100']
        coordinates=[0,.25,.5,.75,1]
        for i in range(2):
            for j in range(i+1):
                k=f'{i}-{j}'
                members[k]=dict(source_id=str(i))
                scores[k,'target']=dict(pq=1.,lsd=3.,visqol=4.9)
                for a,pq,lsd,visqol in zip(grid,[0,2,0,1,0],[8,4,0,5,8],[3,5,1,4.8,3]):
                    scores[k,a]=dict(pq=pq,lsd=lsd,visqol=visqol)
        sample=np.array([[0,0],[0,1],[1,0],[1,1]])
        def contrast(metric):
            return worker.contrast(members,scores,members,'target',grid,coordinates,'w',metric,lower=metric=='lsd')
        with patch.object(worker,'draws',return_value=sample):
            lsd,vis=contrast('lsd'),contrast('visqol')
            self.assertEqual((lsd['matched_control_value'],lsd['delta'],lsd['favorable_draws']),(2.,1.,0))
            self.assertAlmostEqual(vis['delta'],.1)
            self.assertEqual(vis['favorable_draws'],4)
            for row,best in [(lsd,.375),(vis,.75)]:
                roots=json.loads(row['mean_crossings'])
                self.assertEqual([r['lo'] for r in roots],[.125,.375,.75])
                self.assertEqual([r['lo'] for r in roots if r['attains_best']],[best])
                self.assertEqual(row['k4_status'],'MATCH')
            for key in ('1-0','1-1'):
                scores[key,'target']['pq']=3.
            lsd=contrast('lsd')
            self.assertEqual((lsd['delta'],lsd['supported_draws'],lsd['missing_draws'],lsd['favorable_draws']),(-1.,3,1,2))
            del scores['1-0','w50']['visqol']
            self.assertEqual((contrast('visqol')['n_sources'],contrast('visqol')['draws']),(1,0))
            self.assertEqual((contrast('lsd')['n_sources'],contrast('lsd')['n_pairs']),(2,3))
            del scores['0-0','target']['visqol']
            self.assertEqual(contrast('visqol')['status'],'MISSING_INPUT')
