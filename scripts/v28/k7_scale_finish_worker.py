"""K7 raw verdict after all56 scalar evidence and all10000 pinned-FAD draws."""
from pathlib import Path
import hashlib
import json
import time
from k7_scale_contract import merge_fad_shards, scale_decision, finite_interval


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists()
    begin = time.perf_counter(); out = Path('k7-scale-finish'); out.mkdir()
    e = spec['expected']; ids = e['source_ids']
    assert sha('k7_scale_contract.py') == e['contract_sha256']
    for name, digest in spec['payload_hashes'].items(): assert sha(name) == digest
    desc = json.loads(Path('scalar-result.json').read_text())
    assert desc['status'] == 'COMPLETE_K7_SCALE_SCALARS' and desc['n_sources'] == 56
    for k in ['item', 'source_ids', 'selection_source_ids', 'chosen', 'baseline',
              'cohort_sha256', 'pilot_gate_sha256', 'evaluator_binding']: assert desc[k] == e[k]
    assert desc['all_source_ids'] == desc['selection_source_ids']+ids
    assert desc['target'] == 'blend_mean' and desc['support_frames'] == 3966960
    assert desc['bootstrap_draws'] == 10000 and desc['seed'] == 20261117
    assert desc['official_split'] == 'train' and desc['fresh_test_accessed'] is False
    assert desc['natural_contiguous_90s'] is False
    shards = []
    for part in range(10):
        r = json.loads(Path(f'fad-{part}-result.json').read_text()); p = Path(f'fad-{part}-draws.jsonl')
        assert sha(p) == r['draw_table_sha256'] and r['official_split'] == 'train'
        assert r['fresh_test_accessed'] is False and r['natural_contiguous_90s'] is False
        r['records'] = [json.loads(line) for line in p.read_text().splitlines()]; shards.append(r)
    fad = merge_fad_shards(shards, e)
    scalar = json.loads(Path('primary-scalars.json').read_text())
    runtime = json.loads(Path('inference-runtime.json').read_text())
    assert runtime['source_ids'] == ids and runtime['selection8_excluded']
    complete = all(finite_interval(runtime['per_arm'].get(a, {})) for a in [e['chosen'], e['baseline']])
    complete &= all(finite_interval(runtime['contrast'].get(k, {})) for k in ['seconds', 'relative_delta'])
    decisions = {}
    for alignment in ['raw', 'aligned']:
        rows = scalar[alignment]
        for region in ['blend_mean', 'whole']:
            for metric, r in rows[region].items():
                assert r['region'] == region and r['metric'] == metric and r['source_ids'] == ids
                assert r['contrast'] == e['chosen']+'-'+e['baseline'] and r['aligned'] == (alignment == 'aligned')
                assert r['support_frames'] == 3966960 and r['bootstrap_draws'] == 10000 and r['unit'] == 'source'
        decisions[alignment] = scale_decision(rows['blend_mean'], rows['whole'], fad[alignment],
            dict(complete=complete, n_sources=56), item=e['item'], chosen=e['chosen'], baseline=e['baseline'])
        if alignment == 'aligned': decisions[alignment].update(raw=False, sensitivity_only=True)
    result = dict(status='COMPLETE_K7_SCALE_VERDICT', item=e['item'], verdict=decisions['raw']['verdict'],
        decision=decisions['raw'], aligned_sensitivity=decisions['aligned'], raw_decides=True,
        n_sources=56, source_ids=ids, all_source_ids=desc['all_source_ids'], selection_source_ids=e['selection_source_ids'],
        chosen=e['chosen'], baseline=e['baseline'], cohort_sha256=e['cohort_sha256'],
        pilot_gate_sha256=e['pilot_gate_sha256'], evaluator_binding=e['evaluator_binding'],
        fad=fad, primary_scalars=scalar, runtime=runtime, provenance=spec['provenance'],
        bootstrap_draws=10000, seed=20261117, natural_contiguous_90s=False,
        aligned_limitation='Pilot intersection may include extra arms; aligned is sensitivity only',
        official_split='train', fresh_test_accessed=False, wall_s=time.perf_counter()-begin, gpu_h=0)
    (out/'result.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
