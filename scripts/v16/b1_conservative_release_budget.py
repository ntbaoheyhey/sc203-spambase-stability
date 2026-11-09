"""Reuse verified completed-branch reservations, conservatively, between scans.

Let U be original bounds for immutable complete branches, A their actual bytes,
and F all actual fixed bytes. The existing requirement subtracts F + (U - A).
This fast check subtracts U only. Since F >= A, it reserves at least as much.
All credited file signatures are checked on every invocation; a tight result
falls back to the unchanged full audit. No future compression is assumed.
"""
from b1_earned_budget import EarnedStudyBudget
from b1_val_budget import FIXED_LIMIT, VALIDATION_LIMIT, HEADROOM
from common import stop


def conservative_required(released_upper, validation_charge, headroom=HEADROOM):
    if any(type(x) is not int or x < 0 for x in (released_upper, validation_charge, headroom)):
        raise ValueError('Nonnegative integer storage accounting required')
    if released_upper > FIXED_LIMIT or validation_charge > VALIDATION_LIMIT or headroom < HEADROOM:
        raise RuntimeError('Original storage bounds exceeded')
    return headroom + FIXED_LIMIT - released_upper + VALIDATION_LIMIT - validation_charge


class ConservativeReleaseBudget(EarnedStudyBudget):
    def capacity(self):
        stop()
        if any(self.used[k] > self.limits[k] for k in self.limits):
            raise RuntimeError('Category capacity exceeded; preserve all artifacts')
        if self.savings.branches:
            # Never suppress mutation/missing-file errors or invent new credits.
            self.savings.verify_unchanged()
            released = sum(row['upper_bytes'] for row in self.savings.branches.values())
            required = conservative_required(released, self.used['validation'], self.headroom)
            free = self.free()
            self.minimum_free = free if self.minimum_free is None else min(self.minimum_free, free)
            if free >= required:
                self.fast_capacity_checks = getattr(self, 'fast_capacity_checks', 0) + 1
                return dict(free_bytes=free, required_free_bytes=required,
                    released_completed_upper_bytes=released,
                    verified_completed_branches=len(self.savings.branches),
                    validation_charge_preserved=self.used['validation'],
                    accounting='conservative_complete_branches_only',
                    future_compression_assumed=False, output_deleted=False)
        self.full_capacity_checks = getattr(self, 'full_capacity_checks', 0) + 1
        return super().capacity()

    def report(self):
        result = super().report()
        return dict(result, conservative_fast_checks=getattr(self, 'fast_capacity_checks', 0),
                    full_capacity_checks=getattr(self, 'full_capacity_checks', 0))
