"""Bitwise frozen-transfer equivalence to the actual WS5 transform on fixtures."""
import unittest
import numpy as np
from b1_selected_transfer import _arithmetic,apply_frozen
from b1_selection_transform import SelectionConfig,render


class FrozenTransferTests(unittest.TestCase):
    def test_exact_ws5_arithmetic(self):
        rng=np.random.default_rng(20261109)
        signals=[rng.normal(0,.05,(8192,2)) for _ in range(3)]
        for variant in ('B1-0','B1-C'):
            for alpha in (0.,.17,1.):
                for widths,clamp in (((1,1),30),((3,9),5),((9,5),20)):
                    cfg=SelectionConfig(variant,alpha,*widths,clamp)
                    expected,_=render(*signals,cfg,scope='synthetic')
                    actual=_arithmetic(*signals,cfg,variant)
                    self.assertTrue(np.array_equal(actual,expected),(variant,alpha,widths,clamp))

    def test_routing_and_s_identity(self):
        rng=np.random.default_rng(41);signals=[rng.normal(0,.05,(4096,2)) for _ in range(3)]
        cfg=SelectionConfig('route',.3,5,3,10)
        for branch in ('S','B1-0','B1-C'):
            expected,_=render(*signals,cfg,scope='synthetic',resolved_route=branch)
            self.assertTrue(np.array_equal(expected,_arithmetic(*signals,cfg,branch)))

    def test_no_uncommitted_application(self):
        with self.assertRaises(TypeError):
            apply_frozen(None,{},None,None,None)


if __name__=='__main__':unittest.main()
