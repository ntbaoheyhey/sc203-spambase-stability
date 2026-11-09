"""Prospective per-invocation allocation bound; original study stays unchanged."""


def bounded_runner(base, maximum_new_slots):
    if type(maximum_new_slots) is not int or not 0 <= maximum_new_slots <= 150:
        raise ValueError('New slot allowance must be an integer from zero to 150')

    class BoundedRunner(base):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.invocation_initial_allocated = self.journal.counts()['allocated']
            self.invocation_slot_limit = min(150, self.invocation_initial_allocated + maximum_new_slots)

        def advance_fold(self, fold, *, maximum_new_allocations=30):
            if type(maximum_new_allocations) is not int or maximum_new_allocations < 0:
                raise ValueError('Nonnegative integer allocation request required')
            allocated = self.journal.counts()['allocated']
            if allocated > self.invocation_slot_limit:
                raise RuntimeError('Invocation allocation limit already exceeded')
            remaining = self.invocation_slot_limit - allocated
            # The inherited runner may finish a pending slot and then allocate.
            # Clamp BEFORE it enters that loop, including a pending-only call.
            return super().advance_fold(fold, maximum_new_allocations=min(maximum_new_allocations, remaining))

    return BoundedRunner
