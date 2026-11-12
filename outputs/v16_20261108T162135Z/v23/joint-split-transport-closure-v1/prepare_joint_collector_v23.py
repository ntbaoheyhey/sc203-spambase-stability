"""Adapt the existing selected-report collector; no remote or scientific calls."""
from pathlib import Path

root = Path('.qa/v21/scripts')
source = (root / 'collect_pareto_contract_v23.py').read_text()
source = source.replace("choices=['blend-certificate', 'blend-render', 'score-certificate', 'pq-certificate']", "choices=['joint-plan']")
needle = "if args.kind in ('score-certificate', 'pq-certificate'):\n"
replacement = """if args.kind == 'joint-plan':
    assert folder.name == 'blend-plan-joint-r2-v23'
    wanted = {'offline-bootstrap/result.json'} | {'joint-request-plan/' + name for name in (
        'result.json', 'request-plan.json', 'f0-pq-plan.json', 'existing-seals.json',
        'pending-f0-collisions.json', 'freeze.json', 'failure.json')}
    required_complete = wanted - {'joint-request-plan/failure.json'}
elif args.kind in ('score-certificate', 'pq-certificate'):
"""
assert needle in source
source = source.replace(needle, replacement, 1)
needle = "        if args.kind in ('score-certificate', 'pq-certificate') and status == 'COMPLETE':\n"
replacement = """        if args.kind == 'joint-plan' and status == 'COMPLETE':
            assert required_complete <= set(urls), 'Original complete joint-plan outputs absent'
            plan_root = output / 'joint-request-plan'
            value = read(plan_root / 'result.json')
            assert value['status'] in ('COMPLETE_JOINT_REQUEST_PLAN', 'PARKED_F0_COLLISION_VERIFICATION')
            for name, digest in value['outputs'].items():
                assert Path(name).name == name and sha(plan_root / name) == digest
            freeze = read(plan_root / 'freeze.json')
            assert freeze['request_plan_sha256'] == sha(plan_root / 'request-plan.json')
            assert freeze['f0_pq_plan_sha256'] == sha(plan_root / 'f0-pq-plan.json')
            assert freeze['existing_seals_sha256'] == sha(plan_root / 'existing-seals.json')
            assert value['metric_calls'] == value['model_calls'] == value['statistical_calls'] == value['gpu_hours'] == 0
            assert freeze['metric_calls'] == freeze['model_calls'] == freeze['gate_changes'] == 0
            record['verified_result_status'] = value['status']
            record['freeze_status'] = freeze['status']
            record['pending_f0_collisions'] = value['pending_f0_collisions']
        elif args.kind in ('score-certificate', 'pq-certificate') and status == 'COMPLETE':
"""
assert needle in source
source = source.replace(needle, replacement, 1)
target = root / 'collect_joint_plan_v23.py'
assert not target.exists()
target.write_text(source)
