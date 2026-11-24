"""Run frozen K2/K3/K5 scalar/FAD/decision contracts beside private scores."""
import hashlib
import json
from pathlib import Path
import time


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists()
    assert (spec['item'], spec['account']) in [('k2', 'aajayagh'), ('k3', 'aajayagh'), ('k5', 'lquangnhtt')]
    import numpy as np
    from threadpoolctl import threadpool_limits
    from heldout_plan import scale_plan
    from heldout_scalar_worker import main as summarize
    from heldout_scale_contract import heldout_fad_shard
    from heldout_finish_worker import main as finish
    started = time.perf_counter()
    for name, digest in spec['contract_source_hashes'].items():
        assert sha(name) == digest
    plan = scale_plan(spec['cohort'], spec['pilot_gate'], 0)
    ids = plan['confirmation_source_ids']
    assert ids == spec['source_ids'] and len(ids) == len(set(ids)) == 56
    assert not set(ids).intersection(plan['selection_source_ids'])
    support = plan['decision_support']
    assert support == ('full' if spec['item'] == 'k3' else 'common')
    assert spec['analysis_regions'] == ['head', 'tail', 'whole']+(['last3'] if spec['item'] == 'k3' else [])
    assert set(spec['parts_by_support']) == {support}
    if spec['item'] == 'k3':
        assert spec['common_diagnostics']['status'] == 'INCOMPLETE_COMMON_AGGREGATION'
        assert spec['common_diagnostics']['preserved_p0']['recompute'] is False
    whole, bindings, seen = {}, set(), set()
    score_bindings = {row['ref']: row for row in spec['score_bindings']}
    for pin in spec['parts_by_support'][support]:
        assert pin['ref'].startswith(spec['account'] + '/sc203-')
        hits = [p for p in Path('/kaggle/input').rglob(pin['result_path'])
                if sha(p) == pin['sha256']]
        assert len(hits) == 1
        base = hits[0].parent
        result = json.loads(hits[0].read_text())
        assert result['status'] == 'COMPLETE_FRESH_PAIRED_SCORE_PART'
        assert result['item'] == spec['item'] and result['support_id'] == support
        assert result['support_frames'] == (1323000 if support == 'full' else 1320960)
        assert result['cohort_sha256'] == spec['cohort_sha256']
        assert not seen.intersection(result['source_ids'])
        seen.update(result['source_ids'])
        binding = score_bindings[pin['ref']]
        assert sha(base/'runtime.json') == binding['runtime_sha256']
        assert json.loads((base/'runtime.json').read_text())['source_hashes'] == binding['source_hashes']
        assert result.get('scoring_profile', 'position') == binding['profile']
        bindings.add(result['evaluator_binding'])
        for entry in result['files']:
            assert sha(base/entry['path']) == entry['sha256']
            if not entry['path'].startswith('embeddings/'):
                continue
            for line in (base/entry['path']).read_text().splitlines():
                row = json.loads(line)
                if row['region'] != 'whole' or row['source_id'] not in ids:
                    continue
                if row['arm'] not in ['C', plan['chosen'], plan['baseline']]:
                    continue
                key = (row['source_id'], row['arm'], row['aligned'])
                assert key not in whole
                whole[key] = row['embedding']
    assert seen == set(spec['analysis_source_ids'])
    assert bindings == {spec['evaluator_binding']} and len(whole) == 56*3*2
    aliases = {'C': 'C', 'candidate': plan['chosen'], 'baseline': plan['baseline']}
    embeddings = {label: {alias: [whole[sid, arm, aligned] for sid in ids]
                         for alias, arm in aliases.items()}
                  for label, aligned in [('raw', False), ('aligned', True)]}
    for group in embeddings.values():
        for vectors in group.values():
            assert len(vectors) == 56 and all(len(v) == 512 for v in vectors)
    encoded = json.dumps(embeddings, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
    expected = dict(item=spec['item'], source_ids=ids, selection_source_ids=plan['selection_source_ids'],
        chosen=plan['chosen'], baseline=plan['baseline'], pilot_gate_sha256=spec['pilot_gate_sha256'],
        cohort_sha256=spec['cohort_sha256'], evaluator_binding=spec['evaluator_binding'],
        embeddings_sha256=hashlib.sha256(encoded).hexdigest(),
        pinned_fad_sha256=spec['contract_source_hashes']['pinned_fad.py'],
        contract_sha256=spec['contract_source_hashes']['heldout_scale_contract.py'])
    summarize(spec)
    scalar_root = Path('heldout-scalars')
    payload = {'scalar-result.json': (scalar_root/'result.json').read_text()}
    for name in ['primary-scalars.json', 'inference-runtime.json']:
        payload[name] = (scalar_root/name).read_text()
    out = Path('heldout-owner-aggregate')
    out.mkdir()
    # Identical draw blocks and merge function; embeddings never leave their owner.
    with threadpool_limits(limits=2):
        for part in range(10):
            begin = time.perf_counter()
            block = heldout_fad_shard(embeddings, 1000*part, 1000*(part+1))
            records = block.pop('records')
            table = ''.join(json.dumps(row, allow_nan=False)+'\n' for row in records)
            block.update(expected, status='COMPLETE_HELDOUT_SCALE_FAD_SHARD', part=part,
                numpy_version=np.__version__, draw_table_sha256=hashlib.sha256(table.encode()).hexdigest(),
                wall_s=time.perf_counter()-begin, gpu_h=0, official_split='train', fresh_test_accessed=False)
            payload[f'fad-{part}-result.json'] = json.dumps(block, indent=2, allow_nan=False)+'\n'
            payload[f'fad-{part}-draws.jsonl'] = table
            for name in [f'fad-{part}-result.json', f'fad-{part}-draws.jsonl']:
                (out/name).write_text(payload[name])
            print('HELDOUT_OWNER_FAD_BLOCK_COMPLETE', part, block['wall_s'], flush=True)
    for name, value in payload.items():
        Path(name).write_text(value)
    finish(dict(expected=expected, payload_hashes={name: sha(name) for name in payload},
        provenance=dict(owner=spec['account'], data_transfer=False,
            score_parts=spec['parts_by_support'], parity_proof=spec['parity_proof'],
            common_diagnostics=spec.get('common_diagnostics'),
            score_bindings=spec['score_bindings'], contract_source_hashes=spec['contract_source_hashes'])))
    result = json.loads(Path('heldout-finish/result.json').read_text())
    result.update(owner=spec['account'], embedding_transport=False, wall_s=time.perf_counter()-started,
        common_diagnostics=spec.get('common_diagnostics'),
        files=[dict(path=str(path), sha256=sha(path), bytes=path.stat().st_size)
               for folder in [scalar_root, out, Path('heldout-finish')]
               for path in sorted(folder.rglob('*')) if path.is_file()])
    (out/'result.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
