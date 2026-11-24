"""Real synthetic journal tests for pending-only and global invocation limits."""
from common import *
import copy
import warnings
import optuna
from b1_validation_allocation_guard import bounded_runner
from b1_selection_runner import SelectionRunner
from test_b1_selection_runner import fixture, FakeProvider


def main():
    ctx=launch('validation-allocation-guard-controls',__file__,parameters=dict(
        synthetic=True,new_metrics=0,new_real_trials=0,new_gpu_hours=0))
    dest=OUT/'validation-allocation-guard-controls';dest.mkdir()
    local=OUT/'local-only/validation-allocation-guard-controls';local.mkdir()
    put(dest/'intent.json',dict(utc=now(),implementation=artifact('scripts/v16/b1_validation_allocation_guard.py')))
    checks=[]
    def check(name,value):checks.append(dict(name=name,passed=bool(value)));assert value,name
    optuna.logging.set_verbosity(optuna.logging.ERROR)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        args=fixture();provider=FakeProvider()
        runner=SelectionRunner(local/'pending',provider=provider,**args)
        original=runner.journal.sample(0);runner.close()
        cls=bounded_runner(SelectionRunner,0)
        runner=cls(local/'pending',provider=provider,**args)
        runner.advance_fold(0,maximum_new_allocations=1)  # Reproduce controller call.
        counts=runner.journal.counts()
        check('pending_only_never_allocates_next_slot',counts['allocated']==1 and counts['complete']==1 and counts['pending']==0)
        check('original_pending_identity_retained',runner.journal.state['slots'][0]['config']==original['config'])
        check('one_synthetic_provider_call',len(provider.calls)==1)
        runner.advance_fold(0,maximum_new_allocations=30)
        runner.advance_fold(1,maximum_new_allocations=30)
        check('repeated_or_other_fold_requests_cannot_exceed_zero',runner.journal.counts()['allocated']==1 and len(provider.calls)==1)
        runner.close()
        runner=bounded_runner(SelectionRunner,1)(local/'pending',provider=provider,**args)
        runner.advance_fold(0,maximum_new_allocations=30)
        runner.advance_fold(1,maximum_new_allocations=30)
        check('one_new_slot_limit_is_global',runner.journal.counts()['allocated']==2 and len(provider.calls)==2)
        runner.close()
        # A diagnosed unavailable trial still consumes the allowance.
        unavailable=FakeProvider();unavailable.unavailable_next=True
        runner=bounded_runner(SelectionRunner,1)(local/'failed',provider=unavailable,**args)
        runner.advance_fold(0,maximum_new_allocations=30)
        check('failed_slot_not_replaced',runner.journal.counts()['allocated']==runner.journal.counts()['failed']==1)
        runner.close()
        # A stored result can complete without a new provider call or allocation.
        p=FakeProvider();runner=SelectionRunner(local/'ready',provider=p,**args)
        original_store=runner.journal.store_result
        def interrupt(*a,**kw):
            original_store(*a,**kw);raise InterruptedError('Generated interruption after durable result')
        runner.journal.store_result=interrupt
        try:runner.advance_fold(0,maximum_new_allocations=1)
        except InterruptedError:pass
        runner.close();before=len(p.calls)
        runner=cls(local/'ready',provider=p,**args)
        runner.advance_fold(0,maximum_new_allocations=1)
        check('ready_result_recovered_without_provider_or_new_slot',len(p.calls)==before and runner.journal.counts()['allocated']==runner.journal.counts()['complete']==1)
        runner.close()
        for invalid in (-1,151,True,1.5):
            try:bounded_runner(SelectionRunner,invalid);passed=False
            except ValueError:passed=True
            check('invalid_allowance_'+repr(invalid),passed)
    result=dict(utc=now(),status='PASS',checks=checks,passed=len(checks),total=len(checks),
        new_metrics=0,new_real_trials=0,new_gpu_hours=0,official_audio_read=False)
    put(dest/'result.json',result)
    record(ctx,'v16_validation_allocation_guard_controls',[dest/'intent.json',dest/'result.json'],
        status='PASS',split='synthetic',seed=20261108)
    print(json.dumps({k:v for k,v in result.items() if k!='checks'}))


if __name__=='__main__':main()
