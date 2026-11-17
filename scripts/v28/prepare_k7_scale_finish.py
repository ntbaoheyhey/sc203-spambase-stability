"""Package only fully collected K7 confirmation evidence and pinned FAD draws."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
sys.path[:0] = ['scripts/v25', 'scripts/v26', 'scripts/v28']
from prepare_scale_analysis import package, verified
from prepare_scale_finish import collected_file
from prepare_k7_scale_analysis import checked_sources, write_packages, sha
from k7_scale_plan import scale_plan


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--latent', action='store_true'); args = parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    prefix = 'v26-k7-latent' if args.latent else 'v26-k7'
    cp = Path('outputs/v26/cohorts/k7_train64.json'); cohort = json.loads(cp.read_text())
    gp, _, gr = verified(prefix+'-aggregate-pilot-r1', ('latent-aggregate' if args.latent else 'stitch-aggregate')+'/result.json')
    assert gr['cohort_sha256'] == sha(cp); plan = scale_plan(cohort, gr, 0)
    proof, fm, files = checked_sources()
    dp, dm, desc = verified(prefix+'-scale-scalars-r1', 'k7-scale-scalars/result.json')
    assert desc['status'] == 'COMPLETE_K7_SCALE_SCALARS' and desc['n_sources'] == 56
    assert desc['source_ids'] == plan['confirmation_source_ids'] and desc['all_source_ids'] == cohort['source_ids']
    assert desc['cohort_sha256'] == sha(cp) and desc['pilot_gate_sha256'] == sha(gp)
    assert desc['chosen'] == plan['chosen'] and desc['baseline'] == plan['baseline'] and desc['item'] == plan['item']
    inputs = [cp, gp, proof, dp, Path('docs/v26/prereg/K7.md'), Path('docs/v26/prereg/K7_SCALE_ANALYSIS.md')]
    payload = {'scalar-result.json': dp.read_text()}
    for n in ['primary-scalars.json', 'inference-runtime.json']:
        p = collected_file(dp, dm, n); assert any(r['path'] == n and r['sha256'] == sha(p) for r in desc['files'])
        inputs.append(p); payload[n] = p.read_text()
    expected = None; provenance = []
    for part in range(10):
        p, m, r = verified(f'{prefix}-scale-fad-p{part}-r1', 'k7-scale-fad/result.json')
        assert r['status'] == 'COMPLETE_K7_SCALE_FAD_SHARD' and r['part'] == part and r['item'] == plan['item']
        assert r['source_ids'] == plan['confirmation_source_ids'] and r['selection_source_ids'] == plan['selection_source_ids']
        assert r['n_sources'] == 56 and r['cohort_sha256'] == sha(cp) and r['pilot_gate_sha256'] == sha(gp)
        assert r['chosen'] == plan['chosen'] and r['baseline'] == plan['baseline']
        assert r['evaluator_binding'] == desc['evaluator_binding']
        assert r['contract_sha256'] == sha('scripts/v28/k7_scale_contract.py')
        assert r['fad_helper_sha256'] == sha('scripts/v26/heldout_scale_contract.py')
        assert r['pinned_fad_sha256'] == fm['source_hashes']['pinned_fad.py']
        keys = ['item', 'source_ids', 'selection_source_ids', 'chosen', 'baseline', 'pilot_gate_sha256',
                'cohort_sha256', 'evaluator_binding', 'embeddings_sha256', 'pinned_fad_sha256', 'contract_sha256', 'fad_helper_sha256']
        binding = {k: r[k] for k in keys}
        if expected is None: expected = binding
        assert binding == expected
        table = collected_file(p, m, 'draws.jsonl'); assert sha(table) == r['draw_table_sha256']
        inputs.extend([p, table]); payload[f'fad-{part}-result.json'] = p.read_text()
        payload[f'fad-{part}-draws.jsonl'] = table.read_text()
        provenance.append(dict(kernel_ref=m['kernel_ref'], result_sha256=sha(p), draw_table_sha256=sha(table)))
    files.update(payload)
    spec = dict(item=plan['item'], expected=expected, source_ids=plan['confirmation_source_ids'],
        payload_hashes={n: hashlib.sha256(s.encode()).hexdigest() for n, s in payload.items()},
        provenance=dict(scalar_ref=dm['kernel_ref'], scalar_sha256=sha(dp), fad_shards=provenance, fixture_sha256=sha(proof)))
    result = package(prefix+'-scale-finish-r1', 'sirvesta128', files, spec, inputs, 'k7-scale-finish')
    write_packages([result]); print(json.dumps(dict(job=result['job'], submitted=False, local_numerical_execution=False)))


if __name__ == '__main__': main()
