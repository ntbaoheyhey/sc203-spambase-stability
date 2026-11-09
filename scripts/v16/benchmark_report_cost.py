"""Time the existing FAD estimator on generated CLAP-sized arrays only.

This is planning evidence, not an official metric or a throughput guarantee.
No active scorer, policy, numerical implementation or input cache is changed.
"""
from common import *


def main():
    ctx = launch('report-cost-benchmark', __file__, device='cpu-statistics',
        parameters=dict(seed=20261109, dimensions=512, rows=[64, 200, 700, 1400],
                        repeats=5, threads=2, synthetic_only=True,
                        new_model_calls=0, new_gpu_hours=0))
    dest = OUT / 'report-cost-benchmark'
    dest.mkdir()
    pins = [artifact('scripts/v16/baseline_analysis.py'), artifact(__file__)]
    put(dest / 'intent.json', dict(utc=now(), sources=pins, parameters=ctx['parameters']))
    result = None
    try:
        import numpy as np
        import importlib.metadata
        from threadpoolctl import threadpool_limits
        from baseline_analysis import frechet
        rng = np.random.default_rng(20261109)
        rows = []
        with threadpool_limits(limits=2):
            for count in ctx['parameters']['rows']:
                stop()
                x = rng.normal(size=(count, 512))
                y = x + rng.normal(size=x.shape) * .02
                reference = frechet(x, y)
                durations = []
                for _ in range(5):
                    start = time.perf_counter()
                    actual = frechet(x, y)
                    durations.append(time.perf_counter() - start)
                    if actual != reference:
                        raise RuntimeError('Repeated estimator changed within this runtime')
                rows.append(dict(samples=count, seconds=durations,
                    median_seconds=float(np.median(durations)), bit_identical_repeats=True))
                print(json.dumps(rows[-1]), flush=True)
        if any(artifact(pin['path']) != pin for pin in pins):
            raise RuntimeError('Benchmark sources changed')
        result = dict(utc=now(), status='PASS', rows=rows,
            runtime={name: importlib.metadata.version(name) for name in ('numpy','scipy')},
            new_model_calls=0, new_gpu_hours=0,
            interpretation='Generated-array timing with both official scorers active. '
                'No official score, metric change, independent worker speedup, '
                'full-report wall-time measurement or completion guarantee.')
    except BaseException as exc:
        result = dict(utc=now(), status='FAIL', error_type=type(exc).__name__,
                      error=redact(str(exc)), new_model_calls=0, new_gpu_hours=0)
        raise
    finally:
        put(dest / 'result.json', result)
        record(ctx, 'v16_report_cost_benchmark', [dest / 'intent.json', dest / 'result.json'],
               status=result['status'], split='synthetic', seed=20261109)


if __name__ == '__main__':
    main()
