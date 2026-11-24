"""Resume only audited slot7; no new trial allocation; retain precise refusals."""
from common import *
from b1_official_controller import committed_source
from b1_realized_storage import RealizedSavings


def main():
    stop()
    pins = [committed_source('scripts/v16/' + n + '.py') for n in
            ('resume_validation_pending', 'b1_earned_budget', 'b1_realized_storage')]
    proof = OUT / 'pending-slot7-preflight/result.json'
    preflight = read(proof)
    assert preflight['status'] == 'SAFE_PENDING_SLOT_RESUME'
    assert artifact(preflight['journal']['path']) == preflight['journal']
    assert all(artifact(p['path']) == p for p in preflight['previous_ambiguous_intents'])
    dest = OUT / 'validation-pending-resume'
    dest.mkdir()
    ctx = launch('validation-pending-resume', __file__, parameters=dict(
        maximum_new_trials=0, original_slot=7, sampler_reset=False, new_gpu_hours=0))
    storage = RealizedSavings().capacity()
    put(dest / 'intent.json', dict(utc=now(), preflight=artifact(proof), sources=pins,
                                 storage=storage, parameters=ctx['parameters']))
    import b1_val_budget
    from b1_earned_budget import EarnedStudyBudget
    import traceback
    class DiagnosticBudget(EarnedStudyBudget):
        def diagnose(self, operation, exc, **args):
            path = dest / ('budget-refusal-' + str(len(list(dest.glob('budget-refusal-*.json')))) + '.json')
            put(path, dict(utc=now(), operation=operation, error_type=type(exc).__name__,
                error=redact(str(exc)), traceback=redact(traceback.format_exc()), arguments=args,
                used=getattr(self, 'used', None), last_earned_capacity=getattr(self, 'last_earned_capacity', None)))
        def before_write(self, category, path, upper_bytes):
            try: return super().before_write(category, path, upper_bytes)
            except BaseException as exc:
                self.diagnose('before_write', exc, category=category, path=str(path), upper_bytes=upper_bytes)
                raise
        def audit(self):
            try: return super().audit()
            except BaseException as exc:
                self.diagnose('audit', exc)
                raise
        def capacity(self):
            if any(artifact(p['path']) != p for p in pins): raise RuntimeError('Wrapper source changed')
            return super().capacity()
    b1_val_budget.StudyBudget = DiagnosticBudget
    from b1_val_controller import run
    result = None
    try:
        result = run(0)
        if result['counts']['allocated'] != 8 or result['counts']['pending'] != 0:
            raise RuntimeError('Pending-only continuation changed allocation or did not resolve slot7')
    except BaseException as exc:
        result = dict(status='FAIL', error=redact(str(exc)), automatic_retry=False, new_gpu_hours=0)
        raise
    finally:
        put(dest / 'result.json', dict(utc=now(), result=result))
        record(ctx, 'v16_validation_pending_resume', [dest / 'intent.json', dest / 'result.json'],
               status=result['status'], split='official_val')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
