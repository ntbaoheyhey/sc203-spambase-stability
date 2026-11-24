"""Resume the original study with a recorded concurrent-writer budget adapter.

This replaces storage accounting only. Original source pins, journal identity,
numerical worker, data, sampler, scores and maximum 150 allocations are intact.
"""
import argparse
import json
import time
from common import OUT, artifact, launch, now, put, read, record, redact, stop
from b1_official_controller import committed_source
from b1_val_controller import run
import b1_val_budget
from b1_live_budget import LiveStudyBudget


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--maximum-new-trials', type=int, default=150)
    args = parser.parse_args()
    stop()
    pins = [committed_source('scripts/v16/'+name+'.py') for name in
            ('run_b1_val_live_budget', 'b1_live_budget')]
    dest = OUT/'validation-live-budget'
    dest.mkdir(exist_ok=True)
    attempt = len(list(dest.glob('attempt-*-intent.json')))
    ctx = launch('validation-live-budget-'+str(attempt), __file__, parameters=dict(
        maximum_new_trials=args.maximum_new_trials, total_cap=150,
        limits_unchanged=True, numerical_code_unchanged=True, new_gpu_hours=0))
    intent = dest/f'attempt-{attempt}-intent.json'
    put(intent, dict(utc=now(), sources=pins, binding=artifact(OUT/'b1-official-validation/binding.json'),
        inherited_budget=artifact('scripts/v16/b1_val_budget.py'), parameters=ctx['parameters']))
    original = b1_val_budget.StudyBudget
    class PinnedBudget(LiveStudyBudget):
        def capacity(self):
            if any(artifact(p['path']) != p for p in pins):
                raise RuntimeError('Live budget adapter changed during execution')
            return super().capacity()
    b1_val_budget.StudyBudget = PinnedBudget
    result = None
    try:
        result = run(args.maximum_new_trials)
    except BaseException as exc:
        result = dict(status='FAIL', error=redact(str(exc)), new_gpu_hours=0)
        raise
    finally:
        b1_val_budget.StudyBudget = original
        path = dest/f'attempt-{attempt}-result.json'
        put(path, dict(utc=now(), result=result, wall_s=time.monotonic()-ctx['start']))
        record(ctx, 'v16_validation_live_budget_'+str(attempt), [intent,path], status=result['status'], split='official_val')
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
