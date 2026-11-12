"""Read-only seal union and complete-support input for the fixed Pareto report.

Execute on Kaggle. There is no metric, audio, model, download or selection API.
The launcher must pin the original plans, reports and certificates before use.
"""
import hashlib
import json
from pathlib import Path
import re

from sonic_panel.blend_request_plan import digest, require, requests_for
from sonic_panel.blend_frontier import (
    METRICS, bootstrap_report, complete_source_arrays, metric_vector,
)

CONTRACT = 'SC203_V23_PARETO_SEAL_UNION_REPORT_V1'
KEY = re.compile(r'(metrics|visqol-metrics|alignment-metrics)/[0-9a-f]{64}')


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def read_seal(root, key, expected_hash, expected_request=None):
    """Preserve raw result bytes, so a compact certificate retains the seal."""
    require(isinstance(key, str) and KEY.fullmatch(key), 'Invalid namespaced request')
    root = Path(root).resolve()
    folder = root / key
    paths = [folder / name for name in ('intent.json', 'result.json', 'complete.json')]
    require(all(p.is_file() and not p.is_symlink() and root in p.resolve().parents
                for p in paths), 'Missing, unsafe or partial metric seal')
    intent_bytes, result_bytes, seal_bytes = (p.read_bytes() for p in paths)
    intent, result, seal = map(json.loads, (intent_bytes, result_bytes, seal_bytes))
    require(key.split('/')[1] == digest(intent) and result['request'] == intent,
            'Request identity differs from sealed bytes')
    require(expected_request is None or intent == expected_request, 'Frozen request differs')
    require(sha_bytes(result_bytes) == seal['result_sha256'] == expected_hash,
            'Original result hash or seal differs')
    return dict(key=key, result_sha256=expected_hash,
                intent=intent, result_text=result_bytes.decode('utf-8'), seal=seal)


def verify_records(records, expected_hashes, expected_requests=None):
    """Merge identical reused seals; reject conflicting, extra or missing keys."""
    expected_requests = expected_requests or {}
    require(set(expected_requests) <= set(expected_hashes), 'Unowned expected request')
    observed, values, requests = {}, {}, {}
    for item in records:
        key = item['key']
        require(isinstance(key, str) and KEY.fullmatch(key) and key in expected_hashes,
                'Unknown or unsafe sealed request')
        raw = item['result_text'].encode('utf-8')
        value = json.loads(raw)
        intent = item['intent']
        require(digest(intent) == key.split('/')[1] and value['request'] == intent,
                'Certificate request identity changed')
        wanted = expected_hashes[key]
        require(sha_bytes(raw) == item['result_sha256'] == item['seal']['result_sha256'] == wanted,
                'Certificate result or complete seal changed')
        require(key not in expected_requests or intent == expected_requests[key],
                'Certificate differs from frozen request')
        require(key not in observed or observed[key] == wanted,
                'Conflicting duplicate sealed request')
        observed[key], values[key], requests[key] = wanted, value['value'], intent
    require(set(observed) == set(expected_hashes), 'Incomplete seal union')
    return dict(contract=CONTRACT, status='VERIFIED_COMPLETE_SEAL_UNION',
                hashes=observed, values=values, requests=requests, metric_calls=0)


def audit_new_owner(root, report_directory, kind, owner, plan, plan_pin, result_hash):
    """Verify exactly one frozen new owner, including its final request audit."""
    require(kind in ('blend', 'pq'), 'Unknown scorer kind')
    require(report_directory == ('blend-parallel-scored' if kind == 'blend' else 'f0-supplemental-pq'),
            'Unexpected original report directory')
    root, folder = Path(root), Path(root) / report_directory
    raw = (folder / 'result.json').read_bytes()
    require(sha_bytes(raw) == result_hash, 'Original owner report changed')
    result = json.loads(raw)
    lock = json.loads((folder / 'run-lock.json').read_text())
    audit_bytes = (folder / 'metric-audit.json').read_bytes()
    audit = json.loads(audit_bytes)
    disposition = 'SINGLE_NEW_OWNER' if kind == 'blend' else 'SINGLE_NEW_F0_PQ_OWNER'
    field = 'request_plan' if kind == 'blend' else 'pq_plan'
    expected = {e['key']: e for e in plan['requests']
                if e['disposition'] == disposition and e['owner'] == owner}
    require(expected and len(expected) == sum(e['disposition'] == disposition and e['owner'] == owner
                                             for e in plan['requests']), 'Repeated or empty owner assignment')
    status = 'COMPLETE_DISJOINT_BLEND_REQUESTS' if kind == 'blend' else 'COMPLETE_F0_SUPPLEMENTAL_PQ'
    require(result['status'] == status and result['owner'] == lock['owner'] == owner,
            'Wrong or incomplete original scorer')
    require(result[field] == lock[field] == plan_pin and lock['runtime'] == plan['runtime'],
            'Original scorer plan/runtime differs')
    require(result['official_split'] == 'train' and result['role'] == 'fgd-dev'
            and result['selection'] is result['fresh_test_accessed'] is False,
            'Only unchanged official-train dev scores')
    require(all(result[k] == 0 for k in ('reused_metric_calls', 'model_generation_calls',
                                         'training_steps', 'gpu_hours')), 'Unexpected scorer work')
    zero_fields = ('endpoint_metric_calls',) if kind == 'blend' else ('cheap_metric_calls', 'visqol_metric_calls')
    require(all(result[k] == 0 for k in zero_fields), 'Unexpected repeated metric family')
    imported = {}
    resume = result.get('postmetric_resume')
    if resume is not None:
        require(resume['recovery_number'] == 1, 'Only one post-metric recovery')
        pin = resume['manifest']
        relative = Path(pin['path'])
        require(not relative.is_absolute() and '..' not in relative.parts, 'Unsafe original resume manifest')
        proof_file = root / relative
        require(proof_file.is_file() and not proof_file.is_symlink()
                and root.resolve() in proof_file.resolve().parents, 'Original resume manifest missing')
        raw_proof = proof_file.read_bytes()
        require(sha_bytes(raw_proof) == pin['sha256'], 'Original resume manifest changed')
        proof = json.loads(raw_proof)
        require(proof['status'] == 'PASS_PARTIAL_PARETO_SEALS_PRESERVED'
                and proof['full_metric_inventory_verified'] is True
                and proof['original_ref'] == resume['original_ref'] and proof['original_version'] == 1
                and proof['render_owner'] == owner and proof['scorer_kind'] == kind
                and proof['request_freeze'] == lock['request_freeze']
                and proof['render_result'] == lock['render_result'] == result['render_result'],
                'Original partial owner binding differs')
        for record in proof['records']:
            key = record['key']
            require(key in expected and key not in imported and record['request'] == expected[key]['request'],
                    'Unowned or repeated original partial request')
            imported[key] = record['result_sha256']
        require(len(imported) == proof['completed_requests'] == result['resumed_requests'] and imported,
                'Original partial request count differs')
        expected_files = {key + '/' + leaf for key in imported
                          for leaf in ('intent.json', 'result.json', 'complete.json')}
        require(len(proof['files']) == len(expected_files)
                and {p['relative_path'] for p in proof['files']} == expected_files,
                'Original partial seal inventory incomplete')
        for pin in proof['files']:
            relative = Path(pin['path'])
            require(not relative.is_absolute() and '..' not in relative.parts, 'Unsafe original partial seal')
            path = root / relative
            require(path.is_file() and not path.is_symlink() and root.resolve() in path.resolve().parents
                    and path.stat().st_size == pin['bytes'] and sha_bytes(path.read_bytes()) == pin['sha256'],
                    'Original partial seal bytes changed')
    else:
        require(result.get('resumed_requests', 0) == 0, 'Uncertified imported request')
    require(not set(imported).intersection(audit['new_request_results']), 'Resumed request was scored again')
    all_hashes = dict(imported, **audit['new_request_results'])
    require(result['metric_audit_sha256'] == sha_bytes(audit_bytes)
            and audit['status'] == 'PASS'
            and audit['pending_intents'] == audit['changed_imported_results'] == 0
            and audit['imported_requests'] == len(imported),
            'Unfinished or changed original metric audit')
    require(len(lock['expected_keys']) == len(set(lock['expected_keys']))
            and set(lock['expected_keys']) == set(all_hashes) == set(expected)
            and audit['new_requests'] == len(audit['new_request_results'])
            and audit['new_requests'] + len(imported) == audit['sealed_requests'] == len(expected),
            'Original new owner inventory differs')
    listed = {r['key']: r for r in result['records']}
    require(len(listed) == len(result['records']) and set(listed) == set(expected),
            'Incomplete or duplicate original result records')
    records = []
    for key, entry in sorted(expected.items()):
        wanted = all_hashes[key]
        record = read_seal(root, key, wanted, entry['request'])
        value = json.loads(record['result_text'])['value']
        require(listed[key] == dict(key=key, result_sha256=wanted, value=value),
                'Scorer summary differs from original sealed result')
        records.append(record)
    return dict(contract=CONTRACT, status='VERIFIED_FROZEN_PARETO_OWNER',
                kind=kind, owner=owner, plan=plan_pin, original_result_sha256=result_hash,
                records=records, expected_keys=sorted(expected), metric_calls=0,
                model_calls=0, statistical_calls=0, gpu_hours=0)


def resolve_cells(manifest, cells, union, arm_names):
    """Resolve explicit waveform-bound cells; require all 64 whole sources."""
    require(union['contract'] == CONTRACT and union['status'] == 'VERIFIED_COMPLETE_SEAL_UNION',
            'Verified original seals required')
    require(arm_names and len(arm_names) == len(set(arm_names)) and 'blend' not in arm_names,
            'Explicit unique comparison arms required')
    expected = {r['id']: r for r in manifest['rows']}
    frontier, arms = {}, {name: {} for name in arm_names}
    used = set()
    for cell in cells:
        sample, system = cell['sample_id'], cell['system']
        require(sample in expected and cell['source_id'] == expected[sample]['source_id']
                and cell['official_split'] == 'train' and cell['role'] == manifest['role'],
                'Changed sample/source/split identity')
        require(system == 'blend' or system in arms, 'Unregistered comparison arm')
        require(set(cell['requests']) == {'cheap', 'pq', 'visqol'}, 'Incomplete metric family')
        require(cell['attributes'] == expected[sample]['specifics'], 'Original attributes changed')
        require(cell['requests'] == requests_for(cell['audio_sha256'], cell['clean_sha256'],
                    cell['attributes'], cell['runtime'], cell['visqol']),
                'Cell request differs from its original audio/reference/runtime')
        data = {}
        for kind, binding in cell['requests'].items():
            key = binding['key']
            require(key in union['values'] and union['requests'][key] == binding['request'],
                    'Cell differs from its sealed waveform request')
            data[kind] = union['values'][key]
            used.add(key)
        # These are the existing reporting keys and KL scale, without clamping.
        scores = dict(ssim=data['cheap']['ssim'], kl_x1000=data['cheap']['kl_x1000'],
                      pq=data['pq'], visqol=data['visqol']['value'])
        metric_vector(scores)
        require(all(key in METRICS and scores[key] == value
                    for key, value in cell.get('reported', {}).items()),
                'Reported value differs from original seal')
        identity = dict(sample_id=sample, source_id=cell['source_id'],
                        role=cell['role'], official_split=cell['official_split'])
        if system == 'blend':
            index = cell['alpha_index']
            require(type(index) is int and index in range(11), 'Fixed alpha grid changed')
            row = frontier.setdefault(sample, dict(identity, scores={}))
            require(str(index) not in row['scores'], 'Duplicate sample/alpha ownership')
            row['scores'][str(index)] = scores
        else:
            require(cell.get('alpha_index') is None and sample not in arms[system],
                    'Duplicate arm sample or unexpected alpha')
            arms[system][sample] = dict(identity, scores=scores)
    frontier_rows = [frontier[s] for s in sorted(frontier)]
    arm_rows = {name: [rows[s] for s in sorted(rows)] for name, rows in arms.items()}
    # The unchanged routine refuses partial support, missing variants and alphas.
    sources, grid, candidates = complete_source_arrays(manifest, frontier_rows, arm_rows)
    return dict(sources=sources, grid=grid, candidates=candidates,
                frontier_records=frontier_rows, arm_records=arm_rows, used_keys=sorted(used))


def run_report(manifest, cells, union, arm_names):
    """Run the already registered bootstrap once, only after complete validation."""
    resolved = resolve_cells(manifest, cells, union, arm_names)
    report = bootstrap_report(resolved['grid'], resolved['candidates'])
    report.update(seal_union_contract=CONTRACT, status='COMPLETE_SEALED_PARETO_REPORT',
                  source_ids=resolved['sources'], official_split='train', role=manifest['role'],
                  grid_means=[dict(alpha=i / 10, **dict(zip(METRICS, map(float, row))))
                              for i, row in enumerate(resolved['grid'].mean(axis=0))],
                  arm_means={name: dict(zip(METRICS, map(float, values.mean(axis=0))))
                             for name, values in resolved['candidates'].items()},
                  used_request_count=len(resolved['used_keys']), fresh_test_accessed=False,
                  model_calls=0, training_steps=0, gpu_hours=0,
                  scientific_gate_changes=0, self_switch_allowed=False)
    return report
