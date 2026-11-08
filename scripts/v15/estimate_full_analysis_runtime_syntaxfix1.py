"""Synthetic timing only: estimate the remaining locked bootstrap workload.

Does not open waveforms, embeddings, scored values, test targets or credentials.
No tolerance, seed, replicate count, implementation or protocol is changed.
"""
import json
import statistics
import time

import numpy as np
from threadpoolctl import threadpool_limits

import common as c
from sonic_v8.statistics import weighted_frechet


def main():
    ctx = c.launch('full-analysis-runtime-plan', 'scripts/v15/estimate_full_analysis_runtime_syntaxfix1.py',
                   parameters={'synthetic_only': True, 'changes_to_science': False})
    locks = [c.mutex('runtime-planning'), c.mutex('heavy-cpu-slot-2')]
    limits = threadpool_limits(limits=1)
    rows = [json.loads(s) for s in (c.V8 / 'r2-manifest.jsonl').read_text().splitlines()]
    single = sum(len(r['specifics']) == 1 for r in rows)
    workloads = [dict(phase='R2-' + group, sources=n, calls=4 * 10000)
                 for group, n in [('all', 474), ('single', single), ('multi', 474 - single)]]
    workloads += [dict(phase='P1-' + group, sources=n, calls=15 * 10000)
                  for group, n in [('trainval', 329), ('train', 247), ('val', 82)]]
    timings = {}
    for n in sorted({r['sources'] for r in workloads}):
        c.stop()
        random = np.random.default_rng(901517 + n)
        x = random.normal(size=(n, 512))
        y = random.normal(size=(n, 512))
        x /= np.linalg.norm(x, axis=1, keepdims=True)
        y /= np.linalg.norm(y, axis=1, keepdims=True)
        measured = []
        for i in range(11):
            counts = np.bincount(random.integers(n, size=n), minlength=n)
            start = time.perf_counter()
            distance = weighted_frechet(x, y, counts)
            elapsed = time.perf_counter() - start
            assert np.isfinite(distance)
            if i:
                measured.append(elapsed)
        timings[n] = {'median_seconds': statistics.median(measured),
                      'maximum_seconds': max(measured), 'measured_seconds': measured,
                      'synthetic_seed': 901517 + n, 'warmups': 1, 'measured_draws': 10}
    for row in workloads:
        row['estimated_median_wall_hours'] = timings[row['sources']]['median_seconds'] * row['calls'] / 3600
        row['maximum_observed_times_calls_hours'] = timings[row['sources']]['maximum_seconds'] * row['calls'] / 3600
    receipt = c.OUT / 'full-analysis-runtime-plan.json'
    c.put(receipt, {'utc': c.now(), 'status': 'ESTIMATE_ONLY', 'workloads': workloads,
                    'timings': timings, 'script': c.artifact('src/sonic_v8/statistics.py'),
                    'estimated_sequential_wall_hours': sum(r['estimated_median_wall_hours'] for r in workloads),
                    'maximum_observed_times_calls_hours': sum(r['maximum_observed_times_calls_hours'] for r in workloads),
                    'limits': 'Synthetic matrices; excludes scoring, I/O, independent QA, rendering and contention changes. '
                              'Actual runtime and completion receipts govern scheduling.',
                    'new_scientific_results': False, 'protocol_changed': False, 'network': False})
    c.record(ctx, 'v15_full_analysis_runtime_plan', [receipt])
    print(json.dumps({'status': 'ESTIMATE_ONLY', 'hours': sum(r['estimated_median_wall_hours'] for r in workloads),
                      'workloads': workloads}))


if __name__ == '__main__':
    main()
