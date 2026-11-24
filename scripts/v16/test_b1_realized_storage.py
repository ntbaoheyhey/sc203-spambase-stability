"""Accounting controls; no official scores, audio or method selection."""
import math
import unittest
from b1_realized_storage import (branch_bound,required_free,FIXED_LIMIT,
                                VALIDATION_RESERVE,HEADROOM,RealizedSavings)


class RealizedStorageTests(unittest.TestCase):
    def test_exact_original_six_branch_bound(self):
        self.assertEqual(3*branch_bound(4)+3*branch_bound(8),128022399)

    def test_without_credit_matches_original_envelope(self):
        self.assertEqual(required_free(1000,2000,0),FIXED_LIMIT+VALIDATION_RESERVE+HEADROOM-3000)

    def test_only_realized_credit_is_released(self):
        original=required_free(1000,2000,0)
        self.assertEqual(required_free(1000,2000,400),original-400)

    def test_headroom_cannot_be_released(self):
        self.assertEqual(required_free(FIXED_LIMIT-400,VALIDATION_RESERVE,400),HEADROOM)

    def test_actual_category_overflow_refused(self):
        for args in [(FIXED_LIMIT+1,0,0),(0,VALIDATION_RESERVE+1,0),(FIXED_LIMIT,0,1)]:
            with self.assertRaises(RuntimeError):required_free(*args)

    def test_invalid_credit_refused(self):
        for credit in (-1,1.5,True):
            with self.assertRaises(ValueError):required_free(0,0,credit)

    def test_no_unverified_credit(self):
        savings=RealizedSavings()
        self.assertEqual(savings.branches,{})
        self.assertEqual(savings.completed,{})


if __name__=='__main__':unittest.main()
