"""Storage inequality and refusal tests; no official metric or trial is run."""
from common import *
import random
from types import SimpleNamespace
from unittest.mock import Mock, patch
from b1_conservative_release_budget import ConservativeReleaseBudget, conservative_required
from b1_earned_budget import EarnedStudyBudget
from b1_val_budget import FIXED_LIMIT, VALIDATION_LIMIT, HEADROOM


def main():
    ctx = launch('conservative-release-budget-controls', __file__, parameters=dict(
        synthetic=True, new_metrics=0, new_trials=0, new_gpu_hours=0, seed=20261109))
    dest = OUT / 'conservative-release-budget-controls'; dest.mkdir()
    put(dest / 'intent.json', dict(utc=now(),
        implementation=artifact('scripts/v16/b1_conservative_release_budget.py')))
    checks = []
    def check(name, condition):
        checks.append(dict(name=name, passed=bool(condition))); assert condition, name
    rng = random.Random(20261109)
    safe = []
    for _ in range(1000):
        upper = rng.randrange(FIXED_LIMIT + 1)
        actual = rng.randrange(upper + 1)
        extra = rng.randrange(FIXED_LIMIT - upper + 1)
        validation = rng.randrange(VALIDATION_LIMIT + 1)
        full = HEADROOM + FIXED_LIMIT - (actual + extra) - (upper - actual) + VALIDATION_LIMIT - validation
        safe.append(conservative_required(upper, validation) >= full)
    check('1000_valid_envelopes_are_at_least_as_conservative', all(safe))
    for upper, validation, headroom in [(-1, 0, HEADROOM), (True, 0, HEADROOM),
            (FIXED_LIMIT + 1, 0, HEADROOM), (0, VALIDATION_LIMIT + 1, HEADROOM), (0, 0, HEADROOM - 1)]:
        try: conservative_required(upper, validation, headroom); refused = False
        except (ValueError, RuntimeError): refused = True
        check('invalid_bounds_' + str(len(checks)), refused)
    budget = ConservativeReleaseBudget.__new__(ConservativeReleaseBudget)
    budget.used = dict(validation=12, fixed_test=110)
    budget.limits = dict(validation=VALIDATION_LIMIT, fixed_test=FIXED_LIMIT)
    budget.headroom = HEADROOM; budget.minimum_free = None
    budget.savings = SimpleNamespace(branches={'complete': dict(upper_bytes=100, actual_bytes=40)},
                                     verify_unchanged=Mock())
    enough = conservative_required(100, 12)
    budget.free = Mock(return_value=enough)
    with patch.object(EarnedStudyBudget, 'capacity', return_value=dict(full_audit=True)) as full:
        result = budget.capacity()
        check('exact_boundary_allows_without_full_rescan', result['required_free_bytes'] == enough and full.call_count == 0)
        check('immutable_signatures_checked_before_fast_pass', budget.savings.verify_unchanged.call_count == 1)
        check('validation_reservations_and_fixed_charge_unchanged', budget.used == dict(validation=12, fixed_test=110))
        budget.free.return_value = enough - 1
        check('one_byte_tight_falls_back_to_original_audit', budget.capacity() == dict(full_audit=True) and full.call_count == 1)
        budget.savings.verify_unchanged.side_effect = RuntimeError('Changed completed output')
        try: budget.capacity(); refused = False
        except RuntimeError as exc: refused = str(exc) == 'Changed completed output'
        check('changed_output_never_falls_back_or_passes', refused and full.call_count == 1)
        budget.savings.verify_unchanged.side_effect = None
        budget.savings.branches = {}
        check('no_verified_branches_requires_original_audit', budget.capacity() == dict(full_audit=True) and full.call_count == 2)
        budget.used['fixed_test'] = FIXED_LIMIT + 1
        try: budget.capacity(); refused = False
        except RuntimeError: refused = True
        check('original_fixed_category_limit_still_refuses', refused and full.call_count == 2)
    result = dict(utc=now(), status='PASS', checks=checks, passed=len(checks), total=len(checks),
                  randomized_envelopes=1000, new_metrics=0, new_trials=0, new_gpu_hours=0)
    put(dest / 'result.json', result)
    record(ctx, 'v16_conservative_release_budget_controls', [dest / 'intent.json', dest / 'result.json'],
           status='PASS', split='synthetic', seed=20261109)
    print(json.dumps({k:v for k,v in result.items() if k != 'checks'}))


if __name__ == '__main__': main()
