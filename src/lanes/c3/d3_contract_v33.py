"""Immutable resource contract for the one C1-080 D3 evaluation allocation."""

CAMPAIGN = 'C4-v33-D3-probe-eval'
RESERVATION = 'C1-v33-D3-full-vocal-r1'
KERNEL_REF = 'vanthinhh/sc203-c3-v33-d3-full-vocal-r1'
REQUEST_SHA256 = '9d5be2ceefd054eb135039a5b4cc1b02ec3785b2c531af6250ea100f5fed1d63'
ARMS = ['S', 'SEP_SM', 'SEP_SM_V']
SOURCES = ['1492585', '1683638']
BUDGET = dict(
    campaign=CAMPAIGN, reservation_id=RESERVATION,
    allocated_gpu_count=2, server_timeout_seconds=3600,
    minimum_session_seconds=3600, reserved_gpu_hours=2,
    failure_refund_allowed=False, automatic_retry=False,
    requires_c1_final_approval=True)
LIMITS = dict(main=2700, vocal=600)


def validate_resource_budget(budget):
    for field, expected in BUDGET.items():
        assert type(budget[field]) is type(expected) and budget[field] == expected, field


def validate_spec(spec):
    validate_resource_budget(spec['gpu_budget'])
    assert spec['request_sha256'] == REQUEST_SHA256
    assert spec['candidate_arms'] == ARMS
    assert len(spec['items']) == 14 and len({r['row_id'] for r in spec['items']}) == 14
    assert [r['source_id'] for r in spec['items']] == [SOURCES[0]] * 7 + [SOURCES[1]] * 7
    assert spec['component_timeout_seconds'] == LIMITS
    assert spec['worker_deadline_seconds'] == 3300
    assert set(spec['components']) == {'main', 'vocal'}
    for component in spec['components'].values():
        for field in ['items', 'candidate_arms', 'request_sha256', 'split_lock_sha256']:
            assert component[field] == spec[field]
