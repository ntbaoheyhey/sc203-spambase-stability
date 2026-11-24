"""Bound K7 target/whole metadata -> paired source intervals on Kaggle."""
from pathlib import Path
import json
import math
import time
from stitch_aggregate import sha, dump, index_rows, delta_summary, METRICS
from stitch_contract import TARGETS, N, add_target_mean
from pilot_contract import interval
from k7_scale_plan import scale_plan


def main(spec):
    assert Path('/kaggle/input').exists()
    begin = time.perf_counter(); out = Path('k7-scale-scalars'); out.mkdir()
    assert sha('scalar-payload.json') == spec['payload_sha256']
    data = json.loads(Path('scalar-payload.json').read_text())
    plan = scale_plan(spec['cohort'], spec['pilot_gate'], 0)
    ids = spec['cohort']['source_ids']; confirm = plan['confirmation_source_ids']
    assert spec['item'] == plan['item'] and len(confirm) == 56
    arms = plan['arms']; chosen = plan['chosen']; baseline = plan['baseline']
    rows, regions = index_rows(data['records'], ids, arms)
    assert set(regions) == {'whole', *TARGETS}
    assert len(rows) == 64*2*2*(len(TARGETS)+1)
    assert regions['whole']['start'] == 0 and regions['whole']['stop'] == N
    add_target_mean(rows, ids, arms)
    scalars = {}; descriptive = {}
    for key, aligned in [('raw', False), ('aligned', True)]:
        for table, sources in [(scalars, confirm), (descriptive, ids)]:
            table[key] = {}
            for region in ['blend_mean', 'whole', *TARGETS]:
                metrics = METRICS if region == 'whole' else ['pq', 'visqol']
                table[key][region] = {m: dict(region=region, metric=m, aligned=aligned,
                    contrast=chosen+'-'+baseline, source_ids=sources, support_frames=N,
                    **delta_summary(rows, sources, chosen, baseline, aligned, region, m)) for m in metrics}
    dump(out/'primary-scalars.json', scalars)
    dump(out/'all64-descriptive.json', descriptive)
    runtime = data['runtime']; rt = {r['source_id']: r for r in runtime['rows']}
    assert len(rt) == len(runtime['rows']) == 64 and set(rt) == set(ids)
    for r in rt.values():
        assert all(math.isfinite(r['arms'][a]) and r['arms'][a] > 0 for a in arms)
        assert math.isfinite(r['input_assembly_s']) and r['input_assembly_s'] >= 0
    report = dict(source_ids=confirm, selection8_excluded=True,
        per_arm={a: interval([rt[s]['arms'][a] for s in confirm]) for a in arms},
        contrast=dict(seconds=interval([rt[s]['arms'][chosen]-rt[s]['arms'][baseline] for s in confirm]),
            relative_delta=interval([rt[s]['arms'][chosen]/rt[s]['arms'][baseline]-1 for s in confirm])),
        assembly_s=interval([rt[s]['input_assembly_s'] for s in confirm]),
        model_load_s_by_worker=runtime['model_load_s_by_worker'],
        worker_wall_s_by_job=runtime['worker_wall_s_by_job'], scope=runtime['scope'])
    dump(out/'inference-runtime.json', report)
    dump(out/'result.json', dict(status='COMPLETE_K7_SCALE_SCALARS', item=spec['item'],
        n_sources=56, source_ids=confirm, all_source_ids=ids, selection_source_ids=ids[:8],
        chosen=chosen, baseline=baseline, target='blend_mean', support_frames=N,
        cohort_sha256=spec['cohort_sha256'], pilot_gate_sha256=spec['pilot_gate_sha256'],
        evaluator_binding=spec['evaluator_binding'], bootstrap_draws=10000, seed=20261117,
        natural_contiguous_90s=False, official_split='train', fresh_test_accessed=False,
        confirmatory_WIN=False, verdict='AWAIT_PINNED_FAD_CI', wall_s=time.perf_counter()-begin, gpu_h=0,
        files=[dict(path=p.name, sha256=sha(p)) for p in sorted(out.iterdir())]))
