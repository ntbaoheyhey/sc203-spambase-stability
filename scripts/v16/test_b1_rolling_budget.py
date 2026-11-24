"""Resource-boundary controls; no official metric or model calls."""
import unittest
from unittest.mock import patch
from b1_rolling_budget import (required, check, RollingStudyBudget, FIXED_WINDOW,
    SAMPLE_UPPER, FIXED_LIMIT, VALIDATION_LIMIT, HEADROOM)
from b1_realized_storage import branch_bound


class RollingBudgetTests(unittest.TestCase):
    def test_full_next_sample_bound_and_window(self):
        # All six archives, four PCM references, and 16 MiB metadata/scratch.
        worst = 3*branch_bound(4)+3*branch_bound(8)+4*(1320960*4+65536)+16*2**20
        self.assertLess(worst, SAMPLE_UPPER)
        self.assertLess(32*SAMPLE_UPPER, FIXED_WINDOW)

    def test_does_not_reserve_unbounded_campaign(self):
        self.assertEqual(required(0, 0), HEADROOM+FIXED_WINDOW+VALIDATION_LIMIT)
        self.assertLess(required(0, 0), HEADROOM+FIXED_LIMIT+VALIDATION_LIMIT)

    def test_headroom_and_validation_allowance_remain(self):
        self.assertEqual(required(FIXED_LIMIT, VALIDATION_LIMIT), HEADROOM)
        self.assertEqual(required(1000, 2000), HEADROOM+FIXED_WINDOW+VALIDATION_LIMIT-2000)

    def test_exact_boundary_and_real_shortage(self):
        need = required(0, 0)
        self.assertFalse(check(need, 0, 0)['whole_campaign_space_guaranteed'])
        with self.assertRaises(RuntimeError): check(need-1, 0, 0)

    def test_original_category_overflow_and_next_sample(self):
        for f,v in ((FIXED_LIMIT+1,0),(0,VALIDATION_LIMIT+1)):
            with self.assertRaises(RuntimeError): required(f,v)
        with self.assertRaises(RuntimeError):
            check(100*2**30,FIXED_LIMIT-SAMPLE_UPPER+1,0,fixed_sample=True)

    def test_imminent_validation_charge_not_dropped(self):
        budget = RollingStudyBudget.__new__(RollingStudyBudget)
        budget.limits = dict(fixed_test=FIXED_LIMIT, validation=VALIDATION_LIMIT)
        budget.headroom = HEADROOM; budget.minimum_free = None
        budget.used = dict(fixed_test=50*2**30, validation=123456789)
        budget.free = lambda: 60*2**30
        self.assertEqual(budget.capacity()['validation_charge_bytes'],123456789)
        budget.used['validation'] = VALIDATION_LIMIT+1
        with self.assertRaises(RuntimeError): budget.capacity()

    def test_external_growth_triggers_real_refusal(self):
        budget = RollingStudyBudget.__new__(RollingStudyBudget)
        budget.limits = dict(fixed_test=FIXED_LIMIT, validation=VALIDATION_LIMIT)
        budget.headroom = HEADROOM; budget.minimum_free = None
        budget.used = dict(fixed_test=50*2**30, validation=0)
        budget.free = lambda: 40*2**30
        budget.capacity()
        budget.free = lambda: 38*2**30
        with self.assertRaises(RuntimeError): budget.capacity()

    def test_invalid_numbers_or_weakened_reserves(self):
        for value in (-1,True,1.5):
            with self.assertRaises(ValueError): required(value,0)
        with self.assertRaises(RuntimeError): required(0,0,window=2**30)
        with self.assertRaises(RuntimeError): required(0,0,headroom=HEADROOM-1)


if __name__ == '__main__': unittest.main()
