"""Run the frozen K7 scalar/FAD/finish contracts beside their score outputs."""
import hashlib
import json
from pathlib import Path
import time


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists()
    import numpy as np
    from threadpoolctl import threadpool_limits
    from k7_scale_plan import scale_plan
    from k7_scale_scalar_worker import main as summarize
    from heldout_scale_contract import heldout_fad_shard
    from k7_scale_finish_worker import main as finish
    started = time.perf_counter()
    for name, digest in spec['contract_source_hashes'].items():
        assert sha(name) == digest
    plan = scale_plan(spec['cohort'], spec['pilot_gate'], 0)
    ids = spec['cohort']['source_ids']; confirm = plan['confirmation_source_ids']
    assert spec['item'] == plan['item'] and spec['source_ids'] == confirm
    assert len(ids) == 64 and len(confirm) == 56 and spec['scoring_profile'] == 'decision'
    assert spec['account'] == spec['pilot_owner'] and len(spec['parts']) == 64
    selected, baseline = plan['chosen'], plan['baseline']
    records, whole, seen, bindings, provenance = [], {}, set(), set(), []
    targets = {'whole', *(f'blend_{i:02d}' for i in range(9))}
    candidates = list(Path('/kaggle/input').rglob('stitch-score/result.json'))
    by_hash = {}
    for path in candidates:
        by_hash.setdefault(sha(path), []).append(path)
    for pin in spec['parts']:
        assert pin['ref'].startswith(spec['account'] + '/sc203-')
        hits = by_hash.get(pin['sha256'], []); assert len(hits) == 1
        path = hits[0]; base = path.parent; result = json.loads(path.read_text())
        sid = pin['source_id']
        assert result['status'] == 'COMPLETE_K7_PAIRED_SCORE_PART'
        assert result['source_ids'] == [sid] and sid in ids and sid not in seen
        assert result['n_sources'] == 1 and result['support_frames'] == 3966960
        assert result['cohort_sha256'] == spec['cohort_sha256']
        assert result['scoring_profile'] == 'decision' and result['arms'] == pin['arms']
        assert result['official_split'] == 'train' and result['fresh_test_accessed'] is False
        assert sha(base / 'runtime.json') == pin['runtime_sha256']
        assert json.loads((base / 'runtime.json').read_text())['source_hashes'] == spec['score_source_hashes']
        seen.add(sid); bindings.add(result['evaluator_binding'])
        for entry in result['files']:
            file = base / entry['path']; assert sha(file) == entry['sha256']
            if 'bytes' in entry: assert file.stat().st_size == entry['bytes']
            if not entry['path'].startswith(('rows/', 'embeddings/')): continue
            for line in file.read_text().splitlines():
                row = json.loads(line); assert row['source_id'] == sid
                if entry['path'].startswith('rows/'):
                    if row['arm'] in [selected, baseline] and row['region'] in targets:
                        records.append(row)
                elif sid in confirm and row['arm'] in ['C', selected, baseline] and row['region'] == 'whole':
                    key = (sid, row['arm'], row['aligned']); assert key not in whole
                    whole[key] = row['embedding']
        provenance.append(dict(kernel_ref=pin['ref'], result_sha256=pin['sha256'], source_id=sid))
    assert seen == set(ids) and bindings == {spec['evaluator_binding']}
    assert len(whole) == 56 * 3 * 2
    aliases = {'C': 'C', 'candidate': selected, 'baseline': baseline}
    embeddings = {label: {alias: [whole[sid, arm, aligned] for sid in confirm] for alias, arm in aliases.items()}
                  for label, aligned in [('raw', False), ('aligned', True)]}
    for group in embeddings.values():
        for vectors in group.values():
            assert len(vectors) == 56 and all(len(v) == 512 for v in vectors)
    encoded = json.dumps(embeddings, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
    scalar_payload = json.dumps(dict(records=records, provenance=provenance,
        runtime=spec['inference_runtime']), allow_nan=False)
    Path('scalar-payload.json').write_text(scalar_payload)
    summarize(dict(spec, payload_sha256=sha('scalar-payload.json')))
    expected = dict(item=spec['item'], source_ids=confirm, selection_source_ids=plan['selection_source_ids'],
        chosen=selected, baseline=baseline, pilot_gate_sha256=spec['pilot_gate_sha256'],
        cohort_sha256=spec['cohort_sha256'], evaluator_binding=spec['evaluator_binding'],
        embeddings_sha256=hashlib.sha256(encoded).hexdigest(),
        pinned_fad_sha256=spec['contract_source_hashes']['pinned_fad.py'],
        contract_sha256=spec['contract_source_hashes']['k7_scale_contract.py'],
        fad_helper_sha256=spec['contract_source_hashes']['heldout_scale_contract.py'])
    scalar_root = Path('k7-scale-scalars')
    payload = {'scalar-result.json': (scalar_root / 'result.json').read_text()}
    for name in ['primary-scalars.json', 'inference-runtime.json']:
        payload[name] = (scalar_root / name).read_text()
    out = Path('k7-owner-aggregate'); out.mkdir()
    with threadpool_limits(limits=2):
        for part in range(10):
            begin = time.perf_counter()
            block = heldout_fad_shard(embeddings, 1000 * part, 1000 * (part + 1))
            draws = block.pop('records')
            table = ''.join(json.dumps(row, allow_nan=False) + '\n' for row in draws)
            block.update(expected, status='COMPLETE_K7_SCALE_FAD_SHARD', part=part,
                numpy_version=np.__version__, draw_table_sha256=hashlib.sha256(table.encode()).hexdigest(),
                wall_s=time.perf_counter()-begin, gpu_h=0, official_split='train',
                fresh_test_accessed=False, natural_contiguous_90s=False)
            payload[f'fad-{part}-result.json'] = json.dumps(block, indent=2, allow_nan=False) + '\n'
            payload[f'fad-{part}-draws.jsonl'] = table
            for name in [f'fad-{part}-result.json', f'fad-{part}-draws.jsonl']:
                (out / name).write_text(payload[name])
            print('K7_OWNER_FAD_BLOCK_COMPLETE', part, block['wall_s'], flush=True)
    for name, value in payload.items():
        Path(name).write_text(value)
    finish(dict(expected=expected, payload_hashes={name: sha(name) for name in payload},
        provenance=dict(owner=spec['account'], embedding_transport=False, score_parts=spec['parts'],
            score_source_hashes=spec['score_source_hashes'], source_acceptance=spec['source_acceptance'],
            contract_source_hashes=spec['contract_source_hashes'])))
    result = json.loads(Path('k7-scale-finish/result.json').read_text())
    result.update(owner=spec['account'], embedding_transport=False, scoring_profile='decision',
        wall_s=time.perf_counter()-started, files=[dict(path=str(path), sha256=sha(path), bytes=path.stat().st_size)
        for folder in [scalar_root, out, Path('k7-scale-finish')]
        for path in sorted(folder.rglob('*')) if path.is_file()])
    (out / 'result.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
