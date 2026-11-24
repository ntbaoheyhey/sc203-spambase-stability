"""Kaggle-only compact audit of finished frozen Pareto owners; no statistics."""
import hashlib
import json
from pathlib import Path
import time


def main(spec):
    started = time.monotonic()
    assert not Path('STOP').exists()
    for name, wanted in spec['source_hashes'].items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == wanted, name
    pin = spec['certificate']
    raw = Path(pin['path']).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == pin['sha256']
    cert = json.loads(raw)
    assert cert['status'] == 'PASS_PCM16_REPORT_CONTRACTS' and cert['tests'] == 20
    assert cert['failures'] == cert['errors'] == 0
    for name, wanted in cert['source_hashes'].items():
        if name.startswith('sonic_panel/'):
            assert spec['source_hashes'][name] == wanted
    import offline_bootstrap_worker as bootstrap
    original_path = bootstrap.Path
    wheel = Path('/kaggle/input/datasets') / spec['wheel_dataset'] / 'offline-wheels.bin'
    assert wheel.is_file() and not wheel.is_symlink()
    class WheelRoot:
        def rglob(self, pattern):
            assert pattern == 'offline-wheels.bin'
            return iter([wheel])
    bootstrap.Path = lambda value: WheelRoot() if value == '/kaggle/input' else original_path(value)
    try:
        bootstrap.main(spec['offline_bootstrap'])
    finally:
        bootstrap.Path = original_path
    from sonic_panel.pareto_seal_export import original_root, write_export
    from sonic_panel.pareto_seal_report import audit_new_owner
    from sonic_panel.pareto_report_inputs import exact_json
    plan_root = original_root('/kaggle/input/notebooks', spec['plan_ref']) / 'joint-request-plan'
    plans = {name:exact_json(plan_root,name,pin['sha256']) for name,pin in spec['plans'].items()}
    freeze = plans['freeze.json']
    assert freeze['status'] == 'FROZEN_DISJOINT_BLEND_REQUESTS'
    assert freeze['request_plan_sha256'] == spec['plans']['request-plan.json']['sha256']
    assert freeze['f0_pq_plan_sha256'] == spec['plans']['f0-pq-plan.json']['sha256']
    exports, hashes, requests, owners = [], {}, {}, set()
    for group in spec['groups']:
        assert group['ref'].split('/')[0] == spec['account']
        identity = group['kind'] + ':' + group['owner']
        assert identity not in owners
        owners.add(identity)
        kind = group['kind']
        assert kind in ('blend','pq')
        plan_name = 'request-plan.json' if kind == 'blend' else 'f0-pq-plan.json'
        report_directory = 'blend-parallel-scored' if kind == 'blend' else 'f0-supplemental-pq'
        root = original_root('/kaggle/input/notebooks',group['ref'])
        proof = audit_new_owner(root,report_directory,kind,group['owner'],
            plans[plan_name],spec['plans'][plan_name],group['result']['sha256'])
        assert proof['status'] == 'VERIFIED_FROZEN_PARETO_OWNER'
        for record in proof['records']:
            key = record['key']
            assert key not in hashes, 'Overlapping frozen ownership'
            hashes[key], requests[key] = record['result_sha256'],record['intent']
        exports.append(dict(id=identity,records=proof['records']))
        print(json.dumps(dict(phase='ORIGINAL_PARETO_SEALS',owner=identity,
            requests=len(proof['records']))),flush=True)
    binding = {key:spec[key] for key in
        ('account','certificate','groups','plans','plan_ref','source_hashes')}
    result = write_export('pareto-original-seals',exports,hashes,requests,binding)
    print(json.dumps(dict(status=result['status'],requests=result['requests'],
        wall_seconds=time.monotonic()-started)),flush=True)
