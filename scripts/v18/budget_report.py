"""Merge storage-report metadata without weakening any capacity check."""


def report(budget):
    snapshot = budget.audit()
    result = dict(scope='official_val', limits_bytes=budget.limits,
                  headroom_bytes=budget.headroom, actual_allocated_bytes=budget.used,
                  maximum_conservative_charges=budget.max_charged,
                  before_write_checks=budget.write_checks,
                  actual_allocation_audits=budget.audit_count,
                  minimum_observed_free_bytes=budget.minimum_free,
                  os_quota=False, output_deleted=False, original_gates_unchanged=True)
    for key, value in snapshot.items():
        if key in result and result[key] != value:
            raise RuntimeError('Conflicting capacity/report field: '+key)
        result[key] = value
    return result
