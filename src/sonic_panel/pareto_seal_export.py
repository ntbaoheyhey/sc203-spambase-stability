"""Compact original seals for the Pareto report; execute only on Kaggle.

This transport has no metric, model, gate, bootstrap or audio interface.
It preserves raw result bytes and delegates seal checks to the certified reader.
"""
import json
from pathlib import Path
import re

from sonic_panel.blend_request_plan import require
from sonic_panel.pareto_report_inputs import exact_json, f0_cells
from sonic_panel.pareto_seal_report import read_seal, sha_bytes, verify_records

CONTRACT = 'SC203_V23_COMPACT_ORIGINAL_SEALS_V2_PCM16'


def original_root(mounts, ref):
    """Resolve only the named original owner; never search a mounted tree."""
    require(isinstance(ref, str) and re.fullmatch(r'[a-z0-9_-]+/[a-z0-9_-]+', ref),
            'Invalid original owner reference')
    root = Path(mounts)
    require(root.is_dir() and not root.is_symlink(), 'Unsafe notebook mount root')
    for part in ref.split('/'):
        root /= part
        require(root.is_dir() and not root.is_symlink(), 'Missing or unsafe original owner')
    return root


def export_f0(root, group, manifest, runtime, visqol, expected_hashes, requests, render):
    """Read only oracle cheap/ViSQOL requests required by the frozen report.

    The final report metadata audit supplies the exact selected key set. An
    inherited baseline alias stays with that earlier owner and is not exported
    again. F0 gate and sanity statistics are deliberately outside this function.
    """
    arm = group['arm']
    require(arm in ('FGD', 'DFT'), 'Unknown original F0 arm')
    prefix = arm.lower() + '-f0-scored/'
    report = exact_json(root, prefix + 'result.json', group['result']['sha256'])
    audit = exact_json(root, prefix + 'metric-audit.json', group['metric_audit']['sha256'])
    require(report['checkpoint_sha256'] == group['checkpoint_sha256'], 'Changed final checkpoint')
    require(report['metric_audit_sha256'] == group['metric_audit']['sha256']
            and audit['status'] == 'PASS'
            and audit['pending_intents'] == audit['changed_imported_results'] == 0,
            'Incomplete original F0 audit')
    cells = f0_cells(report, manifest, runtime, visqol, arm, render)
    candidates = {}
    for cell in cells:
        for family in ('cheap', 'visqol'):
            binding = cell['requests'][family]
            key = binding['key']
            require(key not in candidates or candidates[key] == binding['request'],
                    'Conflicting F0 request alias')
            candidates[key] = binding['request']
    selected = group['keys']
    require(selected and len(selected) == len(set(selected)), 'Empty or duplicate F0 export keys')
    require(set(selected) <= set(candidates) & set(audit['new_request_results'])
            & set(expected_hashes) & set(requests), 'Unowned F0 export key')
    records = []
    for key in selected:
        require(candidates[key] == requests[key]
                and audit['new_request_results'][key] == expected_hashes[key],
                'F0 export differs from the frozen report')
        records.append(read_seal(root, key, expected_hashes[key], requests[key]))
    return dict(contract=CONTRACT, status='VERIFIED_ORIGINAL_F0_SEALS', arm=arm,
                original_result_sha256=group['result']['sha256'], records=records,
                metric_calls=0, statistical_calls=0, gate_calls=0)


def write_export(output, groups, expected_hashes, requests, binding):
    """Seal a complete, disjoint transport after every input has verified.

    Result strings remain byte-for-byte identical. Existing or partial output
    directories refuse replay; failures leave the original partial files intact.
    """
    output = Path(output)
    require(not output.exists(), 'Preserve original export or partial evidence')
    records, owners, seen = [], set(), set()
    for group in groups:
        require(group['id'] not in owners, 'Duplicate export owner')
        owners.add(group['id'])
        for record in group['records']:
            require(record['key'] not in seen, 'Duplicate exported request ownership')
            seen.add(record['key'])
            records.append(record)
    require(records and set(expected_hashes) == set(requests), 'Empty or incomplete export binding')
    verify_records(records, expected_hashes, requests)
    output.mkdir(parents=True, exist_ok=False)
    body = (json.dumps(records, separators=(',', ':'), allow_nan=False) + '\n').encode()
    with (output / 'records.json').open('xb') as stream:
        stream.write(body)
    result = dict(contract=CONTRACT, status='COMPLETE_ORIGINAL_SEAL_EXPORT',
                  binding=binding, owners=sorted(owners), requests=len(records),
                  records_sha256=sha_bytes(body), records_bytes=len(body),
                  metric_calls=0, statistical_calls=0, gate_calls=0,
                  model_calls=0, gpu_hours=0, audio_bytes=0)
    with (output / 'result.json').open('x') as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write('\n')
    return result
