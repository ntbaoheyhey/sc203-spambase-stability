"""Read the third validation refusal and compare both current storage bounds."""
from common import *
from b1_realized_storage import RealizedSavings, allocation, FIXED_ROOTS, VALIDATION_ROOTS
from b1_val_budget import FIXED_LIMIT, VALIDATION_LIMIT, HEADROOM
from collections import Counter
import shutil


def main():
    ctx = launch('validation-third-capacity-audit', __file__, device='local-audit',
                 parameters=dict(new_metrics=0, new_trials=0, new_gpu_hours=0))
    dest = OUT / 'validation-third-capacity-audit'
    dest.mkdir()
    failure = OUT / 'b1-official-validation/attempts/0003/result.json'
    journal = OUT / 'local-only/b1-official-validation/study/journal/events.jsonl'
    metric_root = OUT / 'local-only/b1-official-validation/execution/metrics'
    put(dest / 'intent.json', dict(utc=now(), failure=artifact(failure), journal=artifact(journal),
        sources=[artifact('scripts/v16/' + n + '.py') for n in ('b1_earned_budget', 'b1_realized_storage', 'b1_val_budget')]))
    fixed = allocation(FIXED_ROOTS)
    validation = allocation(VALIDATION_ROOTS)
    free = shutil.disk_usage('.').free
    original = dict(free_bytes=free, required_free_bytes=HEADROOM + FIXED_LIMIT - fixed + VALIDATION_LIMIT - validation,
                    fixed_used_bytes=fixed, validation_used_bytes=validation)
    savings = RealizedSavings()
    try:
        earned = dict(status='PASS', **savings.capacity())
    except BaseException as exc:
        earned = dict(status='FAIL', error=redact(str(exc)))
    unfinished = [artifact(p) for p in metric_root.glob('*/intent.json') if not (p.parent / 'result.json').exists()]
    events = [json.loads(s) for s in journal.read_text().splitlines()]
    slots = {}
    for event in events:
        detail = event['details']
        if 'slot_id' in detail and 'status' in detail: slots[detail['slot_id']] = detail['status']
    result = dict(utc=now(), status='DIAGNOSTIC_COMPLETE', original_capacity=original, earned_capacity=earned,
        allocated=len(slots), states=dict(Counter(slots.values())), preserved_metrics=len(list(metric_root.glob('*/result.json'))),
        unresolved_metric_intents=unfinished, original_error=read(failure)['error'],
        historical_precise_budget_exception='NOT_RECORDED_BY_REMOTE_PROTOCOL', new_metrics=0, new_trials=0,
        new_gpu_hours=0, automatic_retry=False)
    put(dest / 'result.json', result)
    record(ctx, 'v16_validation_third_capacity_audit', [dest / 'intent.json', dest / 'result.json'], status=result['status'])
    print(json.dumps(result))


if __name__ == '__main__':
    main()
