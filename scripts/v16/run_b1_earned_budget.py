"""Continue the same fixed/validation campaigns after diagnosed capacity stops."""
import argparse
import fcntl
from pathlib import Path
import json
from common import OUT,artifact,launch,now,put,read,record,redact,stop
from b1_official_controller import committed_source
from b1_realized_storage import RealizedSavings


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('campaign',choices=('fixed','validation'))
    args=parser.parse_args();stop()
    pins=[committed_source('scripts/v16/'+n+'.py') for n in
        ('run_b1_earned_budget','b1_realized_storage','b1_earned_budget')]
    proof=read(OUT/'realized-storage-audit/result.json')
    if proof['status']!='PASS' or proof['tests_passed']!=7:
        raise RuntimeError('Reviewed realized-storage evidence required')
    def verify():
        stop()
        if any(artifact(p['path'])!=p for p in pins):raise RuntimeError('Storage wrapper changed')
    root=OUT/('b1-official-fixed' if args.campaign=='fixed' else 'b1-official-validation')
    lock=(root/'.controller.lock').open('a')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    latest=sorted((root/'attempts').glob('*/result.json'))[-1]
    expected=('Whole fixed-test/validation storage envelope no longer fits' if args.campaign=='fixed'
        else 'Model worker failed: Validation budget refused: RuntimeError')
    if read(latest).get('error')!=expected:
        raise RuntimeError('Only the diagnosed capacity stop permits this wrapper')
    if args.campaign=='fixed':
        local=OUT/'local-only/b1-official-fixed'
        if any(not(p.parent/'result.json').exists() for directory in ('renders','scores')
                for p in (local/directory).rglob('intent.json')):
            raise RuntimeError('Unresolved fixed numerical intent; inspect before continuation')
    else:
        recovery=read(OUT/'validation-second-budget-recovery-v2/result.json')
        if recovery['status']!='FAILURE_COUNTED_NO_REPLAY' or recovery['counts']['pending']:
            raise RuntimeError('Interrupted original validation slot must be resolved first')
    savings=RealizedSavings();storage=savings.capacity()
    dest=OUT/('earned-budget-'+args.campaign);dest.mkdir(exist_ok=True)
    number=len(list(dest.glob('attempt-*-intent.json')))
    ctx=launch('earned-budget-'+args.campaign+'-'+str(number),__file__,parameters=dict(
        original_campaign=True,new_gpu_hours=0,limits_unchanged=True,numerical_recipe_changed=False))
    intent=dest/f'attempt-{number}-intent.json';result_path=dest/f'attempt-{number}-result.json'
    put(intent,dict(utc=now(),sources=pins,original_failure=artifact(latest),storage=storage,
        binding=artifact(root/'binding.json'),parameters=ctx['parameters']))
    fcntl.flock(lock,fcntl.LOCK_UN);lock.close()
    result=None
    try:
        if args.campaign=='fixed':
            import b1_official_controller as controller
            def capacity():verify();return savings.capacity()
            controller.capacity=capacity
            result=controller.run(1400)
        else:
            import b1_val_budget
            from b1_earned_budget import EarnedStudyBudget
            from b1_val_controller import run
            class PinnedBudget(EarnedStudyBudget):
                def capacity(self):verify();return super().capacity()
            b1_val_budget.StudyBudget=PinnedBudget
            result=run(150-recovery['counts']['allocated'])
    except BaseException as exc:
        result=dict(status='FAIL',error=redact(str(exc)),automatic_retry=False,new_gpu_hours=0)
        raise
    finally:
        put(result_path,dict(utc=now(),result=result))
        record(ctx,'v16_earned_budget_'+args.campaign+'_'+str(number),[intent,result_path],
            status=result['status'],split='official_test' if args.campaign=='fixed' else 'official_val')
    print(json.dumps(result),flush=True)


if __name__=='__main__':main()
