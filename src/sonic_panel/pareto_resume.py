"""Reuse verified original metric seals after a report-only failure."""
import hashlib
import json
from pathlib import Path

from sonic_panel.blend_request_plan import require
from sonic_panel.fgd_contracts import pinned_json, sha256_file
from sonic_panel.fgd_f0_assets import contained
from sonic_panel.fgd_f0_scoring import write


def restore_owned(spec, entries, cache_root=Path('.')):
    """Import only the complete metadata inventory of a terminal original owner."""
    from audit_metric_cache import snapshot
    require(snapshot(cache_root) == {}, 'Preserve any prior local intent or seal')
    binding = spec.get('postmetric_resume')
    if binding is None:
        return {}
    require(binding['recovery_number'] == 1, 'Only one post-metric recovery is authorized')
    proof = pinned_json(binding['manifest'])
    require(proof['status'] == 'PASS_PARTIAL_PARETO_SEALS_PRESERVED'
            and proof['full_metric_inventory_verified'] is True, 'Complete original seal inventory required')
    require(proof['original_ref'] == binding['original_ref']
            and proof['original_version'] == 1
            and proof['render_owner'] == spec['render_owner']
            and proof['scorer_kind'] == spec['scorer_kind']
            and proof['request_freeze'] == spec['request_freeze']
            and proof['render_result'] == spec['render_result'], 'Original request ownership changed')
    selected = {entry['key']: entry for entry in entries}
    require(len(selected) == len(entries), 'Duplicate request assignment')
    records = {item['key']: item for item in proof['records']}
    require(len(records) == len(proof['records']) == proof['completed_requests']
            and records and set(records) <= set(selected), 'Partial owner contains unassigned requests')
    expected = {key + '/' + leaf for key in records
                for leaf in ('intent.json', 'result.json', 'complete.json')}
    files = {item['relative_path']: item for item in proof['files']}
    require(len(files) == len(proof['files']) and set(files) == expected, 'Missing or extra original seal file')
    # Validate every byte before writing a local request directory.
    bodies = {}
    for name, pin in files.items():
        source = Path(pin['path'])
        require(source.is_file() and not source.is_symlink(), 'Original seal source unavailable')
        require(source.stat().st_size == pin['bytes'] and sha256_file(source) == pin['sha256'],
                'Original seal bytes changed')
        bodies[name] = source.read_bytes()
    restored = {}
    for key, item in records.items():
        request, result, seal = (json.loads(bodies[key + '/' + leaf])
                                for leaf in ('intent.json', 'result.json', 'complete.json'))
        require(key.split('/')[0] in ('metrics', 'visqol-metrics'), 'Unexpected metric root')
        require(key.split('/')[1] == hashlib.sha256(json.dumps(request, sort_keys=True).encode()).hexdigest(),
                'Original request key changed')
        digest = hashlib.sha256(bodies[key + '/result.json']).hexdigest()
        require(request == result['request'] == item['request'] == selected[key]['request']
                and digest == item['result_sha256'] == seal['result_sha256']
                and result['value'] == item['value'], 'Original request or seal differs')
        restored[key] = dict(key=key, result_sha256=digest, value=result['value'])
    for name, body in bodies.items():
        target = contained(cache_root, name)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('xb') as stream:
            stream.write(body)
    require(snapshot(cache_root) == {key: item['result_sha256'] for key, item in restored.items()},
            'Imported inventory differs from original')
    return restored


def record_owned(entry, restored, evaluate, output):
    """Persist a result without invoking a metric for an imported request."""
    owned = Path(output) / 'owned'
    owned.mkdir(parents=True, exist_ok=True)
    target = owned / (entry['key'].replace('/', '-') + '.json')
    require(not target.exists(), 'Preserve existing owned report')
    record = restored[entry['key']] if entry['key'] in restored else evaluate()
    require(record['key'] == entry['key'], 'Wrong result owner')
    write(target, record)
    return record
