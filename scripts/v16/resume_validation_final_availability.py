"""Resume only a completed trial budget stopped by the two known lost calls."""
from common import *
from collections import Counter
import traceback


def preflight():
    from b1_final_availability import load_diagnoses
    from b1_val_controller import prepare
    from b1_val_protocol import ROOT, LOCAL
    stop()
    lock=(ROOT/'.controller.lock').open('a')
    try:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        diagnoses,verify,pins=load_diagnoses()
        binding,_=prepare()
        if binding != read(ROOT/'binding.json'):
            raise RuntimeError('Original official validation binding changed')
        journal=LOCAL/'study/journal/events.jsonl'
        events=[json.loads(line) for line in journal.read_text().splitlines()]
        slots={e['details']['slot_id']:e['details'] for e in events if 'slot_id' in e['details']}
        if (len(slots)!=150 or any(s['status'] not in ('COMPLETE','FAIL') for s in slots.values()) or
            any(sum(s['fold']==f for s in slots.values())!=30 for f in range(5))):
            raise RuntimeError('All 150 original slots must resolve before final-stage continuation')
        if any(slots[d['slot_id']]['status']!='FAIL' or slots[d['slot_id']]['config']!=d['config'] for d in diagnoses):
            raise RuntimeError('Historical failed configurations changed')
        missing=[artifact(p) for p in (LOCAL/'execution/metrics').glob('*/intent.json')
                 if not (p.parent/'result.json').exists()]
        if sorted(missing,key=lambda p:p['path'])!=sorted([d['intent'] for d in diagnoses],key=lambda p:p['path']):
            raise RuntimeError('A new ambiguous call requires its own diagnosis')
        outer=[LOCAL/'study'/f'outer-{f}-result.json' for f in range(5)]
        if not all(p.exists() for p in outer):
            raise RuntimeError('All five original outer results must already exist')
        attempts=sorted((ROOT/'attempts').glob('*/intent.json'))
        failure_path=attempts[-1].parent/'result.json'
        if not failure_path.exists():
            raise RuntimeError('An unresolved controller attempt cannot be resumed')
        failure=read(failure_path)
        if failure.get('status')!='FAIL' or failure.get('error')!=('Model worker failed: '
                'Ambiguous metric invocation; automatic repetition refused'):
            raise RuntimeError('Only the diagnosed final-union refusal is eligible')
        if (ROOT/'selection.json').exists() or Path('FROZEN_SELECTION_v16.json').exists():
            raise RuntimeError('Existing final selection or freeze cannot be replaced')
        verify()
        return dict(binding=artifact(ROOT/'binding.json'), journal=artifact(journal),
            failure=artifact(failure_path), outer=[artifact(p) for p in outer],
            states=dict(Counter(s['status'] for s in slots.values())),
            diagnosed_intents=missing), diagnoses, verify, pins
    finally:
        fcntl.flock(lock,fcntl.LOCK_UN)
        lock.close()


def main():
    snapshot,diagnoses,verify,diagnosis_pins=preflight()
    from b1_official_controller import committed_source
    from b1_final_availability import availability_runner
    from b1_rolling_budget import RollingStudyBudget
    import b1_val_budget,b1_val_budgeted_journal
    from b1_val_controller import run
    sources=[committed_source('scripts/v16/'+name+'.py') for name in
        ('b1_final_availability','resume_validation_final_availability','b1_rolling_budget')]
    sources.append(committed_source('docs/v16/WS5_FINAL_AVAILABILITY.md'))
    proof_path=OUT/'validation-final-availability-integration-controls/result.json'
    if read(proof_path)['status']!='PASS':
        raise RuntimeError('Reviewed final-stage adapter controls are required')
    controls=read(proof_path.parent/'intent.json')['sources']
    if any(artifact(p['path'])!=p for p in controls):
        raise RuntimeError('Control implementation changed')
    def verify_all():
        stop();verify()
        if any(artifact(p['path'])!=p for p in sources):
            raise RuntimeError('Final-stage continuation implementation changed')
    dest=OUT/'validation-final-availability-continuation'
    dest.mkdir()
    ctx=launch('validation-final-availability-continuation',__file__,device='cpu-selection',
        parameters=dict(new_trials=0,maximum_total_trials=150,original_failed_slots=[0,4],
            only_final_candidate_availability_changed=True,new_gpu_hours=0))
    put(dest/'intent.json',dict(utc=now(),snapshot=snapshot,sources=sources,
        diagnosis_pins=diagnosis_pins,controls=artifact(proof_path),parameters=ctx['parameters']))
    class FinalOnly(availability_runner(b1_val_budgeted_journal.BudgetSelectionRunner,diagnoses,verify_all)):
        def advance_fold(self,*args,**kwargs):
            raise RuntimeError('No new trial or pending-trial work is authorized by this continuation')
    class VerifiedBudget(RollingStudyBudget):
        def capacity(self):
            verify_all()
            return super().capacity()
    b1_val_budget.StudyBudget=VerifiedBudget
    b1_val_budgeted_journal.BudgetSelectionRunner=FinalOnly
    result=None
    try:
        result=run(0)
        if result['new_allocations']!=0 or result['counts']['allocated']!=150:
            raise RuntimeError('Original trial-budget postcondition changed')
    except BaseException as exc:
        result=dict(status='STOPPED' if isinstance(exc,InterruptedError) else 'FAIL',
            error=redact(str(exc)),traceback=redact(traceback.format_exc()),automatic_retry=False,new_gpu_hours=0)
        raise
    finally:
        put(dest/'result.json',dict(utc=now(),result=result))
        record(ctx,'v16_validation_final_availability_continuation',
            [dest/'intent.json',dest/'result.json'],status=result['status'],split='official_val')
    print(json.dumps(result))


if __name__=='__main__':
    try:main()
    except (RuntimeError,ValueError,BlockingIOError,InterruptedError) as exc:
        print(json.dumps(dict(status='REFUSED_OR_FAILED',error=redact(str(exc)),new_gpu_hours=0)))
        raise SystemExit(3)
