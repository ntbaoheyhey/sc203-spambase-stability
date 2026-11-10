"""Planted effects verify the locked branch, source weighting and refusal rules."""
import copy
import unittest
import numpy as np
from analyze_ablation import analyze, ratio_interval, estimate


def fixture(r2=.6,r3=.5):
    sources=['source'+str(i) for i in range(4)];records=[];latents=[]
    counts={'R0':1,'R1':1,'R2':1,'R3':3,'R4':7,'R5':7,'R6':7,'R7':7,
        'R2-MS':1,'R2-MS-GPU':1,'R3-steps25':1,'R3-float':3,'R7-float':7,'R3-steps25-float':1}
    points={'R0':1.,'R1':1.,'R2':r2,'R3':r3,'R4':r3-.05,'R5':.9,'R6':.6682,'R7':.65,
        'R2-MS':r2-.03,'R2-MS-GPU':r2-.0301,'R3-steps25':r3+.01,
        'R3-float':r3+.001,'R7-float':.651,'R3-steps25-float':r3+.011}
    for si,s in enumerate(sources):
        for row,n in counts.items():
            for j in range(n):
                v=points[row]+si*.0001
                scores=dict(ssim=v,kl_x1000=1-v,pq=v*4+1,lsd=1-v,mr_stft=1-v,
                    visqol=dict(value=v*4+1),alignment=dict(aligned_ssim=v+.001),clap=[1.,si*.1])
                records.append(dict(source_id=s,key=row+'-'+str(j),row=row,seed=j,scores=scores,official_split='train'))
        for row,n in [('R3',3),('R7',7),('R3-steps25',1)]:
            for j in range(n):
                latents.append(dict(source_id=s,key=row+'-'+str(j),row=row,
                    z_vs_ec=dict(l2=2.,relative_l2=.2,cosine_distance=.03),
                    ex_vs_ec=dict(l2=1.,relative_l2=.1,cosine_distance=.01),pcm16_bit_identical=True))
    return records,latents,sources


class Controls(unittest.TestCase):
    def test_codec_branch_and_paired_shares(self):
        result=analyze(*fixture())
        self.assertEqual(result['decision_branch'],'CODEC_G2_ALLOWED')
        self.assertAlmostEqual(result['component_shares']['codec']['mean'],.8)
        self.assertAlmostEqual(result['component_shares']['generation']['mean'],.2)
        self.assertTrue(result['hypotheses']['H1']['supported'])
        self.assertFalse(result['hypotheses']['H3']['supported'])
        self.assertAlmostEqual(result['side_contrasts']['R3-steps25-minus-R3']['mean'],.01)
        self.assertAlmostEqual(result['float_minus_pcm16']['R3']['ssim']['mean'],.001)

    def test_generation_wait_and_boundary_extension(self):
        result=analyze(*fixture(r2=.95,r3=.6))
        self.assertEqual(result['decision_branch'],'GENERATION_SDEDIT_DESIGN_WAIT_USER')
        result=analyze(*fixture(r2=.6,r3=.575))
        self.assertEqual(result['decision_branch'],'REGISTERED_EXTENSION_REQUIRED')
        self.assertFalse(result['g2_allowed'])

    def test_complete_source_refusals(self):
        r,l,s=fixture()
        with self.assertRaises(AssertionError):analyze(r+[r[0]],l,s)
        with self.assertRaises(AssertionError):analyze(r[1:],l,s)
        r[0]['official_split']='test'
        with self.assertRaises(AssertionError):analyze(r,l,s)

    def test_nonpositive_denominator(self):
        draws=np.array([[0,1],[1,0]])
        r=ratio_interval([1,1],[0,0],draws)
        self.assertIsNone(r['mean'])


if __name__=='__main__':unittest.main()
