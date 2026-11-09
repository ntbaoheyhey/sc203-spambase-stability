"""Continue slot10 after the diagnosed fixed-output transaction-name race.

No metric was left ambiguous by this failure. Reuse the completed per-file
receipts, preserve the original sampler/journal, then allocate at most139 slots.
"""
from common import *
import traceback
from b1_official_controller import committed_source
from b1_val_protocol import ROOT, LOCAL


def preflight():
    from b1_val_controller import prepare
    from b1_val_trial_journal import TrialJournal
    from b1_val_score_cache import hash_value
    binding, folds = prepare()
    if read(ROOT / 'binding.json') != binding:
        raise RuntimeError('Original validation binding changed')
    failure = OUT / 'validation-bounded-continuation/result.json'
    refusal = OUT / 'validation-bounded-continuation/budget-refusal-0.json'
    if (read(failure)['result'].get('error') != 'Model worker failed: Validation budget refused: FileNotFoundError' or
            read(refusal)['operation'] != 'audit' or read(refusal)['error_type'] != 'FileNotFoundError' or
            '.float.npy.gz.pending' not in read(refusal)['error']):
        raise RuntimeError('Only the diagnosed transaction-name race permits this continuation')
    journal_path = LOCAL / 'study/journal/events.jsonl'
    jp = artifact(journal_path)
    last = json.loads(journal_path.read_text().splitlines()[-1])
    if last['kind'] != 'TRIAL_INTENT' or last['details']['slot_id'] != 10:
        raise RuntimeError('Expected unchanged original pending slot10')
    slot = last['details']
    journal = TrialJournal(journal_path.parent, scope='official_val',
                           specification_hash=last['spec']['specification_hash'])
    try:
        counts = journal.counts()
        if (counts['allocated'] != 11 or counts['complete'] != 8 or counts['failed'] != 2 or
                counts['pending'] != 1 or counts['per_fold'] != [11, 0, 0, 0, 0] or
                [s['slot_id'] for s in journal.state['slots'] if s['status'] == 'FAIL'] != [0, 4]):
            raise RuntimeError('Original trial accounting differs')
        old = read(OUT / 'validation-second-budget-recovery-v2/result.json')['preserved_lost_intents']
        unfinished = [artifact(p) for p in (LOCAL / 'execution/metrics').glob('*/intent.json')
                      if not (p.parent / 'result.json').exists()]
        if sorted(unfinished, key=lambda p:p['path']) != sorted(old, key=lambda p:p['path']):
            raise RuntimeError('New ambiguous metric invocation; do not repeat')
        if any(artifact(p['path']) != p for p in old):
            raise RuntimeError('Historical ambiguous metric intent changed')
        runtime = read(ROOT / 'runtime.json')['runtime']
        fitting = set(folds[slot['fold']]['fitting_sources'])
        rows = [r for r in binding['rows'] if r['source_id'] in fitting]
        records = []
        for row in rows:
            sid = row['sample_id']
            for branch in ('X', 'S', 'B1-0', 'B1-C'):
                resolved = 'S' if branch != 'X' and slot['config']['alpha'] == 0 else branch
                spec = dict(inputs={b: binding['input_pins'][sid][b] for b in ('X', 'V', 'S')},
                    branch=resolved, runtime=hash_value(runtime),
                    config=None if resolved in ('X', 'S') else dict(slot['config'], transfer=resolved))
                rp = LOCAL / 'execution/renders' / (hash_value(spec) + '.json')
                rendered = read(rp)
                if rendered['specification'] != spec:
                    raise RuntimeError('Pending-slot render differs')
                request = dict(audio=rendered['pcm_sha256'], clean=binding['input_pins'][sid]['C'],
                               attributes=row['attributes'], runtime=hash_value(runtime))
                folder = LOCAL / 'execution/metrics' / hash_value(request)
                result, done = folder / 'result.json', folder / 'complete.json'
                saved = read(result)
                if (saved['request'] != request or saved['render'] != artifact(rp) or
                        read(done) != dict(result_sha256=sha(result))):
                    raise RuntimeError('Pending-slot metric/completion identity differs')
                records.append(dict(sample_id=sid, branch=branch, render=artifact(rp),
                                    result=artifact(result), completion=artifact(done)))
        if artifact(journal_path) != jp:
            raise RuntimeError('Journal changed during preflight')
        return dict(counts=counts, journal=jp, slot=slot, completed_metric_receipts=records,
            fitting_samples=len(rows), new_ambiguous_metrics=0, preserved_ambiguous_intents=old,
            failure=artifact(failure), refusal=artifact(refusal), binding=artifact(ROOT / 'binding.json'))
    finally:
        journal.close()


def main():
    stop()
    pins = [committed_source('scripts/v16/' + n + '.py') for n in (
        'resume_validation_after_rename', 'b1_concurrent_budget', 'b1_conservative_release_budget',
        'b1_earned_budget', 'b1_realized_storage', 'b1_validation_allocation_guard')]
    controls = OUT / 'concurrent-budget-controls/result.json'
    checked = read(controls)
    if (checked['status'] != 'PASS' or checked['passed'] != 9 or checked['total'] != 9 or
            read(OUT / 'concurrent-budget-controls/intent.json')['implementation'] != artifact('scripts/v16/b1_concurrent_budget.py')):
        raise RuntimeError('Reviewed concurrent storage accounting required')
    lock = (ROOT / '.controller.lock').open('a')
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        proof = preflight()
        dest = OUT / 'validation-rename-continuation'; dest.mkdir()
        ctx = launch('validation-rename-continuation', __file__, parameters=dict(
            pending_slot=10, maximum_new_trials=139, total_cap=150, previous_allocated=11,
            sampler_reset=False, numerical_recipe_changed=False, new_gpu_hours=0))
        put(dest / 'intent.json', dict(utc=now(), proof=proof, sources=pins,
            controls=artifact(controls), parameters=ctx['parameters']))
    finally:
        fcntl.flock(lock, fcntl.LOCK_UN); lock.close()
    import b1_val_budget
    import b1_val_budgeted_journal
    from b1_concurrent_budget import ConcurrentStudyBudget
    from b1_validation_allocation_guard import bounded_runner
    from b1_val_controller import run
    original_budget = b1_val_budget.StudyBudget
    original_runner = b1_val_budgeted_journal.BudgetSelectionRunner

    class PinnedBudget(ConcurrentStudyBudget):
        def capacity(self):
            if any(artifact(p['path']) != p for p in pins):
                raise RuntimeError('Continuation implementation changed')
            return super().capacity()

        def audit(self):
            try:
                return super().audit()
            except BaseException as exc:
                path = dest / ('budget-refusal-' + str(len(list(dest.glob('budget-refusal-*.json')))) + '.json')
                put(path, dict(utc=now(), operation='audit', error_type=type(exc).__name__,
                    error=redact(str(exc)), traceback=redact(traceback.format_exc())))
                raise

    class OriginalStudyOnly(bounded_runner(original_runner, 139)):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            if self.journal.counts() != proof['counts'] or artifact(proof['journal']['path']) != proof['journal']:
                self.close()
                raise RuntimeError('Journal changed after preflight; no allocation permitted')

    b1_val_budget.StudyBudget = PinnedBudget
    b1_val_budgeted_journal.BudgetSelectionRunner = OriginalStudyOnly
    result = None
    try:
        result = run(139)
        if result['counts']['allocated'] > 150 or result['new_allocations'] > 139:
            raise RuntimeError('Original allocation postcondition violated')
    except BaseException as exc:
        result = dict(status='STOPPED' if isinstance(exc, InterruptedError) else 'FAIL',
                      error=redact(str(exc)), automatic_retry=False, new_gpu_hours=0)
        raise
    finally:
        b1_val_budget.StudyBudget = original_budget
        b1_val_budgeted_journal.BudgetSelectionRunner = original_runner
        put(dest / 'result.json', dict(utc=now(), result=result))
        record(ctx, 'v16_validation_rename_continuation', [dest / 'intent.json', dest / 'result.json'],
               status=result['status'], split='official_val')
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
