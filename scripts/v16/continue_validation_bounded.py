"""Continue the original study after the diagnosed pending-only allocation error.

This one-use continuation preserves all scorer and journal identities. It adds
an invocation allocation bound and detailed resource refusals, without replacing
failed trials or changing the 150-slot, five-seed study.
"""
import traceback

from common import *
from b1_official_controller import committed_source
from b1_realized_storage import RealizedSavings
from b1_val_protocol import ROOT, LOCAL


def inspect_resolved_pending():
    """Read only, under both campaign and journal locks; never replay a call."""
    from b1_val_controller import prepare
    from b1_val_trial_journal import TrialJournal

    binding, _ = prepare()
    if read(ROOT / 'binding.json') != binding:
        raise RuntimeError('Original validation binding changed')
    wrapper = OUT / 'validation-pending-resume/result.json'
    expected = 'Pending-only continuation changed allocation or did not resolve slot7'
    if read(wrapper)['result'].get('error') != expected:
        raise RuntimeError('This continuation only handles the diagnosed allocation error')
    latest = sorted((ROOT / 'attempts').glob('*/result.json'))[-1]
    prior = read(latest)
    if prior.get('status') != 'PARTIAL' or prior.get('new_allocations') != 1:
        raise RuntimeError('The inherited controller must have completed its one extra slot')
    path = LOCAL / 'study/journal/events.jsonl'
    last = json.loads(path.read_text().splitlines()[-1])
    journal = TrialJournal(path.parent, scope='official_val',
                           specification_hash=last['spec']['specification_hash'])
    try:
        counts = journal.counts()
        if (counts != prior['counts'] or counts['allocated'] != 9 or
                counts['complete'] != 7 or counts['failed'] != 2 or counts['pending']):
            raise RuntimeError('Expected nine original slots, seven complete and two retained failures')
        if [s['slot_id'] for s in journal.state['slots'] if s['status'] == 'FAIL'] != [0, 4]:
            raise RuntimeError('Historical failed-trial identities changed')
        old = read(OUT / 'validation-second-budget-recovery-v2/result.json')['preserved_lost_intents']
        unfinished = [artifact(p) for p in (LOCAL / 'execution/metrics').glob('*/intent.json')
                      if not (p.parent / 'result.json').exists()]
        if sorted(unfinished, key=lambda p: p['path']) != sorted(old, key=lambda p: p['path']):
            raise RuntimeError('New unresolved metric intent requires a separate diagnosis')
        if any(artifact(p['path']) != p for p in old):
            raise RuntimeError('Historical ambiguous metric intent changed')
        return dict(counts=counts, journal=artifact(path), prior_controller=artifact(latest),
                    prior_wrapper=artifact(wrapper), preserved_ambiguous_intents=old,
                    binding=artifact(ROOT / 'binding.json'))
    finally:
        journal.close()


def main():
    stop()
    pins = [committed_source('scripts/v16/' + name + '.py') for name in
            ('continue_validation_bounded', 'b1_validation_allocation_guard',
             'b1_earned_budget', 'b1_realized_storage', 'b1_conservative_release_budget')]
    controls_path = OUT / 'validation-allocation-guard-controls/result.json'
    controls = read(controls_path)
    implementation = read(OUT / 'validation-allocation-guard-controls/intent.json')['implementation']
    if (controls['status'] != 'PASS' or controls['passed'] != controls['total'] or
            controls['passed'] != 11 or artifact(implementation['path']) != implementation):
        raise RuntimeError('The tested allocation guard is required before continuation')
    lock = (ROOT / '.controller.lock').open('a')
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        proof = inspect_resolved_pending()
        storage = RealizedSavings().capacity()
        remaining = 150 - proof['counts']['allocated']
        dest = OUT / 'validation-bounded-continuation'
        dest.mkdir()
        ctx = launch('validation-bounded-continuation', __file__, parameters=dict(
            maximum_new_trials=remaining, total_cap=150, prior_allocated=9,
            sampler_reset=False, numerical_recipe_changed=False, new_gpu_hours=0))
        put(dest / 'intent.json', dict(utc=now(), proof=proof, storage=storage,
            sources=pins, controls=artifact(controls_path), parameters=ctx['parameters']))
    finally:
        fcntl.flock(lock, fcntl.LOCK_UN)
        lock.close()

    import b1_val_budget
    import b1_val_budgeted_journal
    from b1_conservative_release_budget import ConservativeReleaseBudget
    from b1_validation_allocation_guard import bounded_runner
    from b1_val_controller import run

    original_budget = b1_val_budget.StudyBudget
    original_runner = b1_val_budgeted_journal.BudgetSelectionRunner

    class DiagnosticBudget(ConservativeReleaseBudget):
        def diagnose(self, operation, exc, **arguments):
            path = dest / ('budget-refusal-' + str(len(list(dest.glob('budget-refusal-*.json')))) + '.json')
            put(path, dict(utc=now(), operation=operation, error_type=type(exc).__name__,
                error=redact(str(exc)), traceback=redact(traceback.format_exc()), arguments=arguments,
                used=getattr(self, 'used', None),
                last_earned_capacity=getattr(self, 'last_earned_capacity', None)))

        def before_write(self, category, path, upper_bytes):
            try:
                return super().before_write(category, path, upper_bytes)
            except BaseException as exc:
                self.diagnose('before_write', exc, category=category,
                              path=portable_path(path), upper_bytes=upper_bytes)
                raise

        def audit(self):
            try:
                return super().audit()
            except BaseException as exc:
                self.diagnose('audit', exc)
                raise

        def capacity(self):
            if any(artifact(p['path']) != p for p in pins):
                raise RuntimeError('Committed continuation source changed')
            return super().capacity()

    class OriginalStudyOnly(bounded_runner(original_runner, remaining)):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            if self.journal.counts() != proof['counts'] or artifact(proof['journal']['path']) != proof['journal']:
                self.close()
                raise RuntimeError('Journal changed after preflight; no new allocation permitted')

    b1_val_budget.StudyBudget = DiagnosticBudget
    b1_val_budgeted_journal.BudgetSelectionRunner = OriginalStudyOnly
    result = None
    try:
        result = run(remaining)
        if result['counts']['allocated'] > 150 or result['new_allocations'] > remaining:
            raise RuntimeError('Allocation postcondition violated')
    except BaseException as exc:
        result = dict(status='STOPPED' if isinstance(exc, InterruptedError) else 'FAIL',
                      error=redact(str(exc)), automatic_retry=False, new_gpu_hours=0)
        raise
    finally:
        b1_val_budget.StudyBudget = original_budget
        b1_val_budgeted_journal.BudgetSelectionRunner = original_runner
        put(dest / 'result.json', dict(utc=now(), result=result))
        record(ctx, 'v16_validation_bounded_continuation',
               [dest / 'intent.json', dest / 'result.json'], status=result['status'], split='official_val')
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
