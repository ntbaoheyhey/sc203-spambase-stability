"""Bounded disk reservation; scientific identities and retained bytes unchanged.

The former whole-remaining-campaign reservation is no longer promised. Reserve
eight GiB for imminent fixed-test growth plus the entire remaining validation
allowance and the original fifteen GiB headroom. Check before every sample and
every validation write; keep both original total category ceilings.
"""
import shutil

from common import stop
from b1_realized_storage import allocation, FIXED_ROOTS, VALIDATION_ROOTS
from b1_concurrent_budget import ConcurrentStudyBudget
from b1_val_budget import FIXED_LIMIT, VALIDATION_LIMIT, HEADROOM

FIXED_WINDOW = 8 * 2**30
SAMPLE_UPPER = 160 * 2**20


def required(fixed_used, validation_charge, *, window=FIXED_WINDOW, headroom=HEADROOM):
    for value in (fixed_used, validation_charge, window, headroom):
        if type(value) is not int or value < 0:
            raise ValueError('Nonnegative integer storage accounting required')
    if window != FIXED_WINDOW or headroom < HEADROOM:
        raise RuntimeError('Fixed eight GiB window and fifteen GiB headroom required')
    if fixed_used > FIXED_LIMIT or validation_charge > VALIDATION_LIMIT:
        raise RuntimeError('Original total category ceiling exceeded')
    return headroom + min(window, FIXED_LIMIT-fixed_used) + VALIDATION_LIMIT-validation_charge


def check(free, fixed_used, validation_charge, *, fixed_sample=False, headroom=HEADROOM):
    if type(free) is not int or free < 0:
        raise ValueError('Nonnegative integer free space required')
    need = required(fixed_used, validation_charge, headroom=headroom)
    if fixed_sample and FIXED_LIMIT-fixed_used < SAMPLE_UPPER:
        raise RuntimeError('Next fixed sample would exceed its original category ceiling')
    if free < need:
        raise RuntimeError('Bounded disk window, validation allowance and headroom do not fit')
    return dict(free_bytes=free, required_free_bytes=need, used_fixed_bytes=fixed_used,
        validation_charge_bytes=validation_charge, fixed_window_bytes=FIXED_WINDOW,
        headroom_bytes=headroom, fixed_limit_bytes=FIXED_LIMIT,
        validation_limit_bytes=VALIDATION_LIMIT, whole_campaign_space_guaranteed=False,
        future_compression_assumed=False, output_deleted=False)


def fixed_capacity():
    stop()
    fixed = allocation(FIXED_ROOTS)
    validation = allocation(VALIDATION_ROOTS)
    return check(shutil.disk_usage('.').free, fixed, validation, fixed_sample=True)


class RollingStudyBudget(ConcurrentStudyBudget):
    def capacity(self):
        stop()
        if self.limits != dict(fixed_test=FIXED_LIMIT, validation=VALIDATION_LIMIT):
            raise RuntimeError('Original category ceilings required')
        free = self.free()
        self.minimum_free = free if self.minimum_free is None else min(self.minimum_free, free)
        # Validation retains every imminent-write charge from before_write.
        # The fixed controller independently checks its own current allocation
        # before every sample. Concurrent audit refreshes it at each bundle.
        return check(free, self.used['fixed_test'], self.used['validation'], headroom=self.headroom)
