import csv
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np


class FrozenDesignPowerK4(unittest.TestCase):
    def setUp(self):
        modules=Path(__file__).resolve().parents[3]/'src/lanes/c3'
        module_path=patch.object(sys,'path',[str(modules),*sys.path])
        module_path.start()
        self.addCleanup(module_path.stop)

    def test_empirical_cutoff_preserves_ties_plus_one_and_missing_draws(self):
        from frozen_power_k4_v35 import tail_rejections
        null=np.repeat(np.arange(100,dtype=float),4)
        null[::149]=np.nan
        trial=np.array([93.,97.,98.,99.,100.,np.nan])
        for divisor in (80,160,240,320):
            for effect in (0.,1.,.25):
                expected=[np.isfinite(x) and (1+sum(not np.isfinite(y) or y>=x+effect for y in null))/(1+len(null))<=1/divisor
                          for x in trial]
                np.testing.assert_array_equal(tail_rejections(null,trial,effect,divisor),expected)

    def test_independent_design_matches_source_resampling_and_detects_changed_report(self):
        import e0_focus_v34 as e0
        import frozen_power_k4_v35 as k4
        import joint_power_v34 as primary
        family='IAD_PLABELS_VSTEM_SONIC'
        arm=family+'_w0500'
        spec=dict(lock='split',focus_pin='focus',grid_points=16,e0_candidate_family=family,rows={})
        grid=e0.blend_grid(spec)
        limits={m:dict(reference='S',direction='upper',margin=.003,label=k) for k,m in primary.TYPE_ENDPOINTS.items()}
        limits.update(pq=dict(reference='DFT0_SONIC',direction='lower',margin=-.05),
                      kl=dict(reference='S',direction='upper',margin=.0002743315))
        plan=dict(arm=arm,weight=.5,checkpoint='checkpoint',freeze_commit='freeze',limits=limits)
        frozen=dict(arm=arm,weight=.5,checkpoint_sha256='checkpoint',freeze_commit='freeze',
                    type_margins={k:.003 for k in primary.TYPE_ENDPOINTS})
        rng=np.random.default_rng(427)
        raw={}
        for i,n_pairs in enumerate([7]*17+[2]*10+[1]):
            z=rng.normal(size=4)
            for j in range(n_pairs):
                key=f'{i:02}-{j}'
                label=list(primary.TYPE_ENDPOINTS)[i%4]
                spec['rows'][key]=dict(source_id=f'{i:02}',types=[label],vocal_label='vocal',hidden_clipping=[j==6])
                attribute=primary.TYPE_ENDPOINTS[label]
                for knot,baseline in enumerate(grid):
                    u=knot/(len(grid)-1)
                    raw[key,baseline]=dict(pq=7+u+.05*z[0],mel_ssim=.5+.15*u+j/1000,mmsnr=4+u+j/50,
                                           kl=.01,**{attribute:.02})
                raw[key,arm]=dict(pq=7.46+.27*z[1],mel_ssim=.59+.09*z[2]+j/400,mmsnr=4.8+z[3]+j/100,
                                  kl=.01+z[0]*.0004,**{attribute:.02+.008*z[2]})
                raw[key,'DFT0_SONIC']=dict(pq=7.48+.02*z[0],mel_ssim=.5+.07*z[1],mmsnr=4+.5*z[2])
        spec['data']=[[k,a,v] for (k,a),v in raw.items()]
        with TemporaryDirectory() as tmp,patch.object(primary,'DRAWS',800),patch.object(k4,'DRAWS',800):
            out=Path(tmp)
            primary.summarize(dict(spec,frozen_power=frozen,scalar_power_only=True),{},out)
            with (out/'frozen_scalar_power.csv').open() as stream:
                rows={r['total']:r for r in csv.DictReader(stream) if r['fidelity_scenario']=='ASSUMED_LARGE'
                      and r['guard_scenario']=='ZERO' and float(r['assumed_pq_vs_dft'])==0}
            spec['frozen_power_k4']=dict(rows=rows,commit='release')
            def check():
                k4.verify_design_power(spec,plan,spec['rows'],raw,grid,out)
                with (out/'frozen_design_power_k4.csv').open() as stream:
                    return {r['total']:r['k4_status'] for r in csv.DictReader(stream)}
            self.assertEqual(check(),{str(n):'MATCH' for n in k4.SIZES})
            self.assertTrue(any(0<int(r['ten_test_passes'])<int(r['four_fidelity_passes']) for r in rows.values()))
            rows['256']['ten_test_passes']=str(int(rows['256']['ten_test_passes'])+1)
            rows['64']['mc_hi']='1'
            self.assertEqual({n for n,s in check().items() if s=='REVIEW'},{'64','256'})
