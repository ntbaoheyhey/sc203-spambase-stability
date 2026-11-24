"""Kaggle-only assembly of certified exports for the unchanged Pareto report.

No metric, model, audio or F0-gate API is exposed. Numerical routines remain in
the previously certified pareto_seal_report and blend_frontier modules.
"""
import json
from pathlib import Path

from sonic_panel.blend_request_plan import require
from sonic_panel.pareto_report_inputs import ARMS, exact_json
from sonic_panel.pareto_seal_export import CONTRACT as EXPORT_CONTRACT
from sonic_panel.pareto_seal_report import (
    resolve_cells, run_report, sha_bytes, verify_records,
)

CONTRACT = 'SC203_V23_FINAL_PARETO_ASSEMBLY_V1'
ZERO_FIELDS = ('metric_calls', 'statistical_calls', 'gate_calls', 'model_calls',
               'gpu_hours', 'audio_bytes')


def assemble(metadata_root, metadata_sha256, exports):
    """Verify all frozen ownership and raw bytes before any statistics."""
    proof = exact_json(metadata_root, 'result.json', metadata_sha256)
    require(proof['status'] == 'PASS_COMPLETE_PARETO_REPORT_METADATA'
            and (proof['sources'], proof['samples'], proof['cells']) == (64, 448, 6720)
            and proof['arms'] == list(ARMS), 'Incomplete original report metadata')
    require(all(proof[key] == 0 for key in
                ('metric_calls', 'statistical_calls', 'model_calls', 'gpu_hours'))
            and proof['f0_gate_repeated'] is False
            and proof['full_seal_union_complete'] is False, 'Changed metadata contract')
    wanted_files = {'manifest.json', 'cells.json', 'original-records.json', 'remaining-audit.json'}
    require(set(proof['files']) == wanted_files, 'Unexpected metadata inventory')
    data = {name: exact_json(metadata_root, name, proof['files'][name]) for name in wanted_files}
    manifest, cells = data['manifest.json'], data['cells.json']
    records = list(data['original-records.json'])
    remaining = data['remaining-audit.json']
    requests, assigned = remaining['requests'], remaining['assigned']
    f0_hashes = remaining['expected_existing']
    original_hashes = {record['key']: record['result_sha256'] for record in records}
    require(len(original_hashes) == len(records) == proof['original_records'],
            'Duplicate original metadata seals')
    require(len(f0_hashes) == proof['f0_requests_pending_seal_audit']
            and len(assigned) == proof['new_owner_requests'], 'Changed remaining inventory')
    require(not (set(original_hashes) & set(f0_hashes)
                 or set(original_hashes) & set(assigned) or set(f0_hashes) & set(assigned)),
            'Overlapping frozen request classes')
    require(set(requests) == set(original_hashes) | set(f0_hashes) | set(assigned),
            'Incomplete frozen request classes')
    require(all(cell['runtime'] == proof['metric_binding'] for cell in cells)
            and len(cells) == proof['cells'], 'Cell runtime or count changed')

    f0_groups = {}
    for group in remaining['f0_groups']:
        identity = (group['arm'], group['result']['sha256'])
        require(identity not in f0_groups, 'Repeated original F0 partition')
        f0_groups[identity] = group
    require({key for group in f0_groups.values() for key in group['keys']} == set(f0_hashes),
            'F0 partitions do not cover frozen keys')
    expected_owners = {(entry['kind'], entry['owner']) for entry in assigned.values()}
    seen_groups, seen_owners, seen_exports, new_hashes = set(), set(), set(), {}
    seen_f0_keys, seen_new_keys = set(), set()
    evidence = []
    for export in exports:
        require(export['kind'] in ('f0', 'pareto'), 'Unknown export kind')
        identity = str(Path(export['root']).resolve())
        require(identity not in seen_exports, 'Repeated export mount')
        seen_exports.add(identity)
        result = exact_json(export['root'], 'result.json', export['result_sha256'])
        require(result['status'] == 'COMPLETE_ORIGINAL_SEAL_EXPORT'
                and result['contract'] == EXPORT_CONTRACT
                and result['binding'] == export['binding'], 'Changed certified export binding')
        require(all(result[key] == 0 for key in ZERO_FIELDS), 'Export performed scientific work')
        exported = exact_json(export['root'], 'records.json', result['records_sha256'])
        raw = (Path(export['root']) / 'records.json').read_bytes()
        require(len(raw) == result['records_bytes'] and len(exported) == result['requests'],
                'Export byte or request count changed')
        keys = {record['key'] for record in exported}
        require(len(keys) == len(exported), 'Duplicate request inside export')
        groups = result['binding']['groups']
        allowed = set()
        if export['kind'] == 'f0':
            require(result['binding']['runtime'] == proof['metric_binding'], 'F0 runtime changed')
            require(result['owners'] == sorted(group['ref'] for group in groups), 'F0 owners changed')
            for group in groups:
                owner = (group['arm'], group['result']['sha256'])
                require(owner in f0_groups and owner not in seen_groups, 'Missing or repeated F0 owner')
                original = f0_groups[owner]
                require(all(group[key] == original[key] for key in ('arm', 'result', 'metric_audit')),
                        'Original F0 report/audit binding changed')
                allowed.update(original['keys'])
                seen_groups.add(owner)
            require(keys == allowed and not keys & seen_f0_keys, 'F0 export ownership differs')
            require(all(record['result_sha256'] == f0_hashes[record['key']] for record in exported),
                    'Frozen original F0 hash changed')
            seen_f0_keys.update(keys)
        else:
            owners = {(group['kind'], group['owner']) for group in groups}
            require(len(owners) == len(groups) and owners <= expected_owners
                    and not owners & seen_owners, 'Missing or repeated Pareto owner')
            require(result['owners'] == sorted(kind + ':' + owner for kind, owner in owners),
                    'Pareto owner labels changed')
            allowed = {key for key, owner in assigned.items() if (owner['kind'], owner['owner']) in owners}
            require(keys == allowed and not keys & seen_new_keys, 'New export ownership differs')
            new_hashes.update({record['key']: record['result_sha256'] for record in exported})
            seen_new_keys.update(keys)
            seen_owners.update(owners)
        records.extend(exported)
        evidence.append(dict(kind=export['kind'], result_sha256=export['result_sha256'],
                             records_sha256=result['records_sha256'], requests=len(exported)))
    require(seen_groups == set(f0_groups) and seen_owners == expected_owners
            and seen_f0_keys == set(f0_hashes) and seen_new_keys == set(assigned),
            'Original seal exports incomplete')
    hashes = dict(original_hashes, **f0_hashes, **new_hashes)
    union = verify_records(records, hashes, requests)
    resolved = resolve_cells(manifest, cells, union, list(ARMS))
    require(set(resolved['used_keys']) == set(requests), 'Unused or missing frozen request')
    audit = dict(contract=CONTRACT, status='PASS_COMPLETE_FINAL_PARETO_ASSEMBLY',
                 sources=len(resolved['sources']), samples=proof['samples'], cells=len(cells),
                 requests=len(hashes), original_f0_partitions=len(seen_groups),
                 new_owners=len(seen_owners), exports=evidence,
                 metadata_sha256=metadata_sha256, metric_calls=0, statistical_calls=0,
                 f0_gate_calls=0, audio_bytes=0, gpu_hours=0)
    return manifest, cells, union, audit


def execute(output, metadata_root, metadata_sha256, exports, binding):
    """Persist one intent; preserve every partial failure and refuse replay."""
    output = Path(output)
    require(not output.exists(), 'Preserve existing report or partial intent')
    output.mkdir(parents=True, exist_ok=False)

    def write(name, value):
        with (output / name).open('x') as stream:
            json.dump(value, stream, indent=2, allow_nan=False)
            stream.write('\n')

    write('intent.json', dict(contract=CONTRACT, binding=binding,
                             metadata_sha256=metadata_sha256, scientific_gate_changes=0))
    stage = 'complete-seal-assembly'
    try:
        manifest, cells, union, audit = assemble(metadata_root, metadata_sha256, exports)
        write('audit.json', audit)
        stage = 'registered-pareto-bootstrap'
        report = run_report(manifest, cells, union, list(ARMS))
        write('report.json', report)
        result = dict(contract=CONTRACT, status='COMPLETE_ORIGINAL_SEALED_PARETO_REPORT',
                      binding=binding, sources=audit['sources'], samples=audit['samples'],
                      requests=audit['requests'], arms=list(ARMS),
                      files={name: sha_bytes((output / name).read_bytes())
                             for name in ('intent.json', 'audit.json', 'report.json')},
                      metric_calls=0, statistical_calls=1, f0_gate_calls=0, model_calls=0,
                      audio_bytes=0, gpu_hours=0, fresh_test_accessed=False,
                      scientific_gate_changes=0, self_switch_allowed=False)
        write('result.json', result)
        return result
    except BaseException as exc:
        write('failure.json', dict(contract=CONTRACT, status='PRESERVED_FINAL_REPORT_FAILURE',
                                  stage=stage, error_type=type(exc).__name__,
                                  guard=str(exc)[:1000], metric_calls=0, f0_gate_calls=0))
        raise
