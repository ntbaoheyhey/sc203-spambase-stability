"""Validate an E2m cancelled checkpoint and normalize only its canonical ledger."""
import hashlib
import json
import math
from pathlib import Path


def normalize_checkpoint(manifest, incoming, root):
    if (manifest['status'] != 'CANCEL_ACKNOWLEDGED' or manifest.get('code') != 'E2m'
            or manifest.get('phase') != 'pilot'):
        raise ValueError('E2m checkpoint requires an acknowledged cancelled pilot')
    if manifest.get('precision_policy', {}).get('allocated_gpus') != 2:
        raise ValueError('E2m checkpoint requires pinned two-GPU allocation')

    def verified(suffix):
        entries = [r for r in manifest['outputs'] if r['path'].endswith(suffix)]
        if len(entries) != 1:
            raise ValueError('E2m checkpoint evidence missing: '+suffix)
        entry = entries[0]
        payload = (Path(root)/entry['path']).read_bytes()
        if hashlib.sha256(payload).hexdigest() != entry['sha256']:
            raise ValueError('E2m checkpoint hash mismatch')
        return payload, entry['sha256']

    payload, records_sha = verified('/ear-pair/records.jsonl')
    _, registry_sha = verified('/ear-pair/RUN_REGISTRY.csv')
    fixture_bytes, _ = verified('/ear-pair/transport-fixtures.json')
    fixture = json.loads(fixture_bytes)
    if fixture.get('status') != 'PASS' or fixture.get('tests') != 4:
        raise ValueError('E2m checkpoint transport fixtures incomplete')
    expected = {}
    controls = {'identical','gain_plus0.5','gain_minus0.5','shift_plus1','shift_minus1','PCM16'}
    for record in map(json.loads, payload.splitlines()):
        sid, substrate, case = (record[k] for k in ['source_id','substrate','case'])
        code, level, swapped = (record[k] for k in ['injection_code','level','swapped'])
        valid_case = ((case in controls and code is None and level is None)
            or (case == 'baseline' and substrate == 'Cv' and code is None and level is None)
            or (case == 'injected' and code == 'E2m' and type(level) is int and level in range(3))
            or (case == 'cross_artifact' and code in [f'E{i}' for i in range(2,10)] and level == 1))
        if (sid not in manifest['source_ids'] or substrate not in ['C','Cv']
                or record['view'] != 'whole' or type(swapped) is not bool or not valid_case):
            raise ValueError('E2m checkpoint identity mismatch')
        identity = f'{sid}:{substrate}:{case}:{code}:{level}:{int(swapped)}'
        if identity in expected:
            raise ValueError('Duplicate E2m checkpoint measurement')
        expected[identity] = record
    if not expected:
        raise ValueError('Empty E2m checkpoint')
    observed = set()
    fixture_rows = 0
    normalized = {}
    for run_id, raw in incoming.items():
        row = dict(raw)
        extra = json.loads(row['other_params_json'])
        identity = extra['item_id']
        if row['item_list_sha256'] != hashlib.sha256((identity+'\n').encode()).hexdigest():
            raise ValueError('E2m checkpoint item hash mismatch')
        if identity == 'transport-fixtures':
            fixture_rows += 1
            if (extra.get('operation') != 'transport_known_answer_fixtures'
                    or extra.get('tests') != 4 or row['split'] != 'synthetic'):
                raise ValueError('E2m checkpoint fixture registry mismatch')
        else:
            if identity not in expected or identity in observed or row['split'] != 'train':
                raise ValueError('E2m checkpoint registry coverage mismatch')
            observed.add(identity)
            record = expected[identity]
            if extra.get('operation') != 'two_family_ear_validation' or extra.get('code') != 'E2m':
                raise ValueError('E2m checkpoint registry operation mismatch')
            for field, source in [('substrate','substrate'),('case','case'),('injection','injection_code'),('level','level'),('swapped','swapped')]:
                if extra.get(field) != record[source]:
                    raise ValueError('E2m checkpoint registry identity mismatch')
            if not math.isclose(float(row['wall_s']), record['wall_s'], rel_tol=1e-12, abs_tol=1e-12):
                raise ValueError('E2m checkpoint runtime mismatch')
        wall = float(row['wall_s'])
        if row['metrics_ref'] or not math.isclose(float(row['gpu_h']), wall/3600, rel_tol=1e-12, abs_tol=1e-12):
            raise ValueError('E2m checkpoint unexpected finalized resource fields')
        extra['checkpoint_ledger'] = dict(version=1,partial=True,raw_registry_sha256=registry_sha,
            records_sha256=records_sha,raw_gpu_h=row['gpu_h'],allocated_gpus=2,
            normalization='allocated GPU-hours = 2 * measured wall_s / 3600; no validation result')
        row['other_params_json'] = json.dumps(extra, sort_keys=True)
        row['gpu_h'] = str(2*wall/3600)
        row['metrics_ref'] = manifest['kernel_ref']+'/ear-pair/records.jsonl'
        normalized[run_id] = row
    if observed != set(expected) or fixture_rows != 1:
        raise ValueError('E2m checkpoint registry coverage mismatch')
    return normalized
