"""One diagnosed final-union continuation after approved historical STOP loss."""
from pathlib import Path
import collections
import fcntl
import json
import os
import resource
import traceback

from common import OUT, artifact, launch, now, read, record, redact, stop
from b1_val_protocol import ROOT, LOCAL
from final_availability import load_three, three_request_runner

DEST = OUT / 'v18/validation-continuation'


def preflight():
    from b1_val_controller import prepare
    stop()
    if DEST.exists():
        raise RuntimeError('v18 continuation already has an attempt; no automatic restart')
    with (ROOT/'.controller.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        old, third, verify, pins = load_three()
        binding, _ = prepare()
        if binding != read(ROOT/'binding.json'):
            raise RuntimeError('Original official validation binding changed')
        state = read(OUT/'v18/state-check.json')
        journal = LOCAL/'study/journal/events.jsonl'
        if artifact(journal) != state['journal']:
            raise RuntimeError('Trial journal changed since the verified state check')
        events = [json.loads(line) for line in journal.read_text().splitlines()]
        slots = {e['details']['slot_id']: e['details'] for e in events if 'slot_id' in e['details']}
        counts = collections.Counter(s['status'] for s in slots.values())
        if (dict(counts) != {'FAIL': 2, 'COMPLETE': 148}
                or any(sum(s['fold'] == f for s in slots.values()) != 30 for f in range(5))):
            raise RuntimeError('Original 150-slot budget is not completely resolved')
        if any(slots[d['slot_id']]['status'] != 'FAIL' or slots[d['slot_id']]['config'] != d['config'] for d in old):
            raise RuntimeError('Original failed slots changed')
        if slots[37]['status'] != 'COMPLETE' or slots[37]['config'] != third['config']:
            raise RuntimeError('Original slot 37 changed')
        missing = [artifact(p) for p in (LOCAL/'execution/metrics').glob('*/intent.json')
                   if not (p.parent/'result.json').exists()]
        expected = [d['intent'] for d in old] + [third['intent']]
        if sorted(missing, key=lambda p: p['path']) != sorted(expected, key=lambda p: p['path']):
            raise RuntimeError('An additional ambiguous call requires a new diagnosis')
        for p in read(OUT/'validation-final-availability-continuation/intent.json')['snapshot']['outer']:
            if artifact(p['path']) != p:
                raise RuntimeError('Original outer result changed')
        attempts = sorted((ROOT/'attempts').glob('*/intent.json'))
        failure_path = attempts[-1].parent/'result.json'
        failure = read(failure_path)
        if (failure_path.parent.name != '0008' or failure.get('status') != 'FAIL'
                or failure.get('error') != 'Model worker failed: STOP requested; retain all partial files'):
            raise RuntimeError('Only the audited historical STOP is eligible')
        if ((ROOT/'selection.json').exists() or Path('FROZEN_SELECTION_v16.json').exists()
                or Path('FROZEN_SELECTION_v18.json').exists()):
            raise RuntimeError('Existing final selection or freeze cannot be replaced')
        verify()
        return dict(binding=artifact(ROOT/'binding.json'), journal=artifact(journal),
                    failure=artifact(failure_path), diagnosed_intents=missing,
                    counts=dict(counts)), old, third, verify, pins


def main():
    snapshot, old, third, verify, pins = preflight()
    from b1_official_controller import committed_source
    from b1_rolling_budget import RollingStudyBudget
    import b1_val_budget
    import b1_val_budgeted_journal
    from b1_val_controller import run
    sources = [committed_source(p) for p in (
        'scripts/v18/resume_validation.py', 'scripts/v18/final_availability.py',
        'scripts/v16/b1_final_availability.py', 'scripts/v16/b1_rolling_budget.py',
        'docs/v16/V18_FINAL_AVAILABILITY_AMENDMENT.md')]
    controls = OUT/'v18/final-availability-controls-ready.json'
    proof = read(controls)
    if proof['status'] != 'PASS' or any(artifact(p['path']) != p for p in proof['sources']):
        raise RuntimeError('Committed generated-data controls required')

    def verify_all():
        stop()
        verify()
        if any(artifact(p['path']) != p for p in sources):
            raise RuntimeError('v18 continuation source changed')

    class FinalOnly(three_request_runner(b1_val_budgeted_journal.BudgetSelectionRunner, old, third, verify_all)):
        def advance_fold(self, *args, **kwargs):
            raise RuntimeError('No new or pending trial work authorized')

    class VerifiedBudget(RollingStudyBudget):
        def capacity(self):
            verify_all()
            return super().capacity()

    DEST.mkdir()
    ctx = launch('v18-final-availability-continuation', __file__, device='cpu-selection',
                 parameters=dict(new_trials=0, maximum_total_trials=150, unavailable_slots=[0, 4, 37],
                                 original_failed_slots=[0, 4], new_gpu_hours=0))
    intent = dict(utc=now(), snapshot=snapshot, sources=sources, diagnosis_pins=pins,
                  controls=artifact(controls), parameters=ctx['parameters'], pid=os.getpid())
    with (DEST/'intent.json').open('x') as stream:
        stream.write(json.dumps(intent, indent=2)+'\n')
        stream.flush()
        os.fsync(stream.fileno())
    b1_val_budget.StudyBudget = VerifiedBudget
    b1_val_budgeted_journal.BudgetSelectionRunner = FinalOnly
    result = None
    cpu_before = [resource.getrusage(who) for who in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN)]
    try:
        result = run(0)
        if result['new_allocations'] != 0 or result['counts'] != dict(
                allocated=150, per_fold=[30]*5, complete=148, failed=2, pending=0,
                real_trials=150, scope='official_val'):
            raise RuntimeError('Original trial-budget postcondition changed')
        final = read(ROOT/'selection.json')
        if final['evaluated'] != 147 or final['unavailable'] != 3:
            raise RuntimeError('Approved final-union coverage postcondition changed')
    except BaseException as exc:
        result = dict(status='STOPPED' if isinstance(exc, InterruptedError) else 'FAIL',
                      error=redact(str(exc)), error_type=type(exc).__name__,
                      traceback=redact(traceback.format_exc()), automatic_retry=False, new_gpu_hours=0)
        raise
    finally:
        cpu_after = [resource.getrusage(who) for who in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN)]
        cpu = {label: (after.ru_utime + after.ru_stime) - (before.ru_utime + before.ru_stime)
               for label, before, after in zip(('controller_seconds','waited_children_seconds'), cpu_before, cpu_after)}
        cpu['total_cpu_hours'] = sum(cpu.values()) / 3600
        (DEST/'result.json').write_text(json.dumps(dict(utc=now(), result=result, cpu_usage=cpu), indent=2)+'\n')
        record(ctx, 'v18_final_availability_continuation', [DEST/'intent.json', DEST/'result.json'],
               status=result['status'], split='official_val')
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
