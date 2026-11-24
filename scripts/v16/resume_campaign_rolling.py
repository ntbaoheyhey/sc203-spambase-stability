"""One diagnosed continuation; preserve all original scores, slots and bindings."""
from common import *
import argparse
import traceback


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('campaign',choices=('fixed','validation'))
    args=parser.parse_args();stop()
    from b1_official_controller import committed_source
    from prepare_rolling_recovery import snapshot
    from b1_rolling_budget import fixed_capacity,RollingStudyBudget
    pins=[committed_source('scripts/v16/'+n+'.py') for n in (
        'resume_campaign_rolling','prepare_rolling_recovery','b1_rolling_budget',
        'b1_validation_allocation_guard')]+[committed_source('docs/v16/BOUNDED_STORAGE_CONTINUATION.md')]
    proof=read(OUT/'rolling-storage-preflight-v2/result.json')
    if proof['status']!='PASS' or proof['tests_passed']!=8:
        raise RuntimeError('Reviewed bounded-storage evidence required')
    controls=read(OUT/'rolling-storage-preflight-v2/intent.json')['sources']
    if any(artifact(p['path'])!=p for p in controls):raise RuntimeError('Control implementation changed')
    def verify():
        stop()
        if any(artifact(p['path'])!=p for p in pins):raise RuntimeError('Continuation implementation changed')
    root=OUT/('b1-official-fixed' if args.campaign=='fixed' else 'b1-official-validation')
    lock=(root/'.controller.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    try:
        if args.campaign=='validation':
            # Fixed may advance after its separate launch. Validate only the
            # unchanged original validation journal and preserved lost intents.
            val=OUT/'local-only/b1-official-validation'
            if artifact(val/'study/journal/events.jsonl')!=proof['snapshot']['journal']:
                raise RuntimeError('Original pending validation study changed')
            unfinished=[artifact(p) for p in (val/'execution/metrics').glob('*/intent.json') if not (p.parent/'result.json').exists()]
            if sorted(unfinished,key=lambda p:p['path'])!=sorted(proof['snapshot']['preserved_ambiguous_intents'],key=lambda p:p['path']):
                raise RuntimeError('New ambiguous validation invocation')
        else:
            if snapshot()!=proof['snapshot']:
                raise RuntimeError('Original preflight state changed before first fixed continuation')
        storage=fixed_capacity()
        dest=OUT/('rolling-continuation-'+args.campaign);dest.mkdir()
        ctx=launch('rolling-continuation-'+args.campaign,__file__,parameters=dict(
            original_campaign=True,pending_slot=50,maximum_new_validation_slots=99,
            total_validation_cap=150,headroom_gib=15,fixed_window_gib=8,
            whole_campaign_space_guaranteed=False,numerical_recipe_changed=False,new_gpu_hours=0))
        put(dest/'intent.json',dict(utc=now(),sources=pins,proof=artifact(OUT/'rolling-storage-preflight-v2/result.json'),storage=storage,parameters=ctx['parameters']))
    finally:fcntl.flock(lock,fcntl.LOCK_UN);lock.close()
    result=None
    try:
        if args.campaign=='fixed':
            import b1_official_controller as controller
            def capacity():verify();return fixed_capacity()
            controller.capacity=capacity
            result=controller.run(1400)
        else:
            import b1_val_budget,b1_val_budgeted_journal
            from b1_validation_allocation_guard import bounded_runner
            from b1_val_controller import run
            class PinnedBudget(RollingStudyBudget):
                def capacity(self):verify();return super().capacity()
            original=b1_val_budgeted_journal.BudgetSelectionRunner
            class OriginalStudyOnly(bounded_runner(original,99)):
                def __init__(self,*args,**kwargs):
                    super().__init__(*args,**kwargs)
                    counts=self.journal.counts()
                    if counts['allocated']!=51 or counts['complete']!=48 or counts['failed']!=2 or counts['pending']!=1:
                        self.close();raise RuntimeError('Original pending-slot accounting differs')
            b1_val_budget.StudyBudget=PinnedBudget
            b1_val_budgeted_journal.BudgetSelectionRunner=OriginalStudyOnly
            result=run(99)
            if result['counts']['allocated']>150 or result['new_allocations']>99:
                raise RuntimeError('Original allocation postcondition violated')
    except BaseException as exc:
        result=dict(status='STOPPED' if isinstance(exc,InterruptedError) else 'FAIL',error=redact(str(exc)),
            traceback=redact(traceback.format_exc()),automatic_retry=False,new_gpu_hours=0)
        raise
    finally:
        put(dest/'result.json',dict(utc=now(),result=result))
        record(ctx,'v16_rolling_continuation_'+args.campaign,[dest/'intent.json',dest/'result.json'],
            status=result['status'],split='official_test' if args.campaign=='fixed' else 'official_val')
    print(json.dumps(result),flush=True)


if __name__=='__main__':main()
