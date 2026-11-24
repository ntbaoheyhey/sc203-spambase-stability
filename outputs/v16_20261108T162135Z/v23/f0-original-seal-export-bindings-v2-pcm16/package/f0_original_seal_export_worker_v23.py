"""Kaggle-only exact original F0 seal transport; no gate/statistics/scoring."""
import hashlib
import json
from pathlib import Path
import time


def main(spec):
    started = time.monotonic()
    assert not Path('STOP').exists()
    for name, wanted in spec['source_hashes'].items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == wanted, name
    certificate = json.loads(Path(spec['certificate']['path']).read_text())
    assert hashlib.sha256(Path(spec['certificate']['path']).read_bytes()).hexdigest() == spec['certificate']['sha256']
    assert certificate['status'] == 'PASS_PCM16_REPORT_CONTRACTS' and certificate['tests'] == 20
    assert certificate['failures'] == certificate['errors'] == 0
    for name, wanted in certificate['source_hashes'].items():
        if name.startswith('sonic_panel/'):
            assert spec['source_hashes'][name] == wanted, name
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
    from sonic_panel.pareto_seal_export import export_f0, original_root, write_export
    from sonic_panel.pareto_report_inputs import exact_json, f0_cells, metadata
    manifest = exact_json('.', spec['manifest']['path'], spec['manifest']['sha256'])
    metadata(manifest)
    groups, hashes, requests, seen = [], {}, {}, set()
    for original in spec['groups']:
        assert original['ref'].split('/')[0] == spec['account']
        root = original_root('/kaggle/input/notebooks', original['ref'])
        prefix = original['arm'].lower() + '-f0-scored/'
        report = exact_json(root, prefix + 'result.json', original['result']['sha256'])
        audit = exact_json(root, prefix + 'metric-audit.json', original['metric_audit']['sha256'])
        render = exact_json('.', original['render']['path'], original['render']['sha256'])
        candidates = {}
        for cell in f0_cells(report, manifest, spec['runtime'], spec['visqol'], original['arm'], render):
            for kind in ('cheap', 'visqol'):
                binding = cell['requests'][kind]
                key = binding['key']
                assert key not in candidates or candidates[key] == binding['request']
                candidates[key] = binding['request']
        # Aliases stay with their already sealed original owner. No new request.
        keys = sorted(set(candidates).intersection(audit['new_request_results']) - seen)
        assert keys, 'Expected original owner has no unexported oracle seals'
        own_hashes = {key: audit['new_request_results'][key] for key in keys}
        own_requests = {key: candidates[key] for key in keys}
        group = dict(original, keys=keys)
        exported = export_f0(root, group, manifest, spec['runtime'], spec['visqol'], own_hashes, own_requests, render)
        groups.append(dict(id=original['ref'], records=exported['records']))
        hashes.update(own_hashes)
        requests.update(own_requests)
        seen.update(keys)
        print(json.dumps(dict(phase='ORIGINAL_F0_SEALS', owner=original['ref'], requests=len(keys))), flush=True)
    binding = dict(account=spec['account'], certificate=spec['certificate'], manifest=spec['manifest'],
                   groups=spec['groups'], runtime=spec['runtime'], source_hashes=spec['source_hashes'])
    result = write_export('f0-original-seals', groups, hashes, requests, binding)
    print(json.dumps(dict(status=result['status'], requests=result['requests'], wall_seconds=time.monotonic()-started)), flush=True)
