"""Crash/resume, budget and importance controls over fabricated objectives only."""
from common import *
import copy
import math
import warnings
import optuna
from b1_trial_journal import TrialJournal, canonical, digest

SPEC = digest(b'v16 synthetic trial scheduler controls; no dataset or audio')


def values(slot):
    c=slot['config']
    objective=.5+.2*c['alpha']+.02*(c['transfer']=='B1-C')-.001*c['time_width']+.0001*c['clamp_factor']
    return dict(config_sha256=slot['config_sha256'],objective=objective,
        constraint_values=[c['alpha']-.7,-.05,-.01,-.04],
        evidence=dict(scope='fabricated_objective',configuration_hash=slot['config_sha256']))


def sequence(path, interrupted):
    controller=TrialJournal(path,scope='synthetic',specification_hash=SPEC)
    for i in range(16):
        controller.reserve(0)
        if i==5 and interrupted:
            controller.close();controller=TrialJournal(path,scope='synthetic',specification_hash=SPEC)
        slot=controller.sample(0)
        if i==8 and interrupted:
            controller.close();controller=TrialJournal(path,scope='synthetic',specification_hash=SPEC)
            assert controller.sample(0)==slot
        if i in (3,10):
            controller.fail(0,reason='Synthetic failure counted toward budget')
            continue
        controller.store_result(0,**values(slot))
        if i==12 and interrupted:
            controller.close();controller=TrialJournal(path,scope='synthetic',specification_hash=SPEC)
            assert controller.sample(0)['status']=='RESULT_READY'
        controller.finalize(0)
    result=copy.deepcopy(controller.state['slots'])
    controller.close()
    return result


def main():
    ctx=launch('b1-trial-journal-controls-v2',__file__,parameters=dict(scope='synthetic_only',
        no_audio_or_dataset=True,real_trials=0,maximum_synthetic_allocations=150,
        failure_and_interruption_injection=True))
    dest=OUT/'b1-trial-journal-controls-v2';dest.mkdir()
    local=OUT/'local-only/b1-trial-journal-controls-v2';local.mkdir()
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],
        implementation=artifact('scripts/v16/b1_trial_journal.py'),specification_hash=SPEC))
    checks=[]
    def check(name,ok):checks.append(dict(name=name,passed=bool(ok)))
    def reject(name,fn):
        try:fn();ok=False
        except (ValueError,RuntimeError,OSError):ok=True
        check(name,ok)
    with warnings.catch_warnings(record=True) as notices:
        warnings.simplefilter('always')
        uninterrupted=sequence(local/'uninterrupted',False)
        resumed=sequence(local/'resumed',True)
        check('resume_preserves_configs_results_and_TPE_state',uninterrupted==resumed)
        check('interrupted_slots_not_replaced',len(resumed)==16 and sum(s['status']=='FAIL' for s in resumed)==2)
        controller=TrialJournal(local/'budget',scope='synthetic',specification_hash=SPEC)
        reject('singleton_excludes_second_writer',lambda:TrialJournal(local/'budget',scope='synthetic',specification_hash=SPEC))
        first=controller.sample(0);modified=copy.deepcopy(first)
        reject('unfinished_slot_blocks_all_other_folds',lambda:controller.reserve(1))
        modified['config']['alpha']=-9
        first['config']['alpha']=-8
        check('caller_cannot_mutate_reserved_config',controller.sample(0)['config']['alpha']>=0)
        reject('wrong_config_result_rejected',lambda:controller.store_result(0,**dict(values(controller.sample(0)),config_sha256='0'*64)))
        reject('nonfinite_objective_rejected',lambda:controller.store_result(0,**dict(values(controller.sample(0)),objective=float('nan'))))
        reject('missing_constraint_rejected',lambda:controller.store_result(0,**dict(values(controller.sample(0)),constraint_values=[0.])))
        controller.fail(0,reason='Initial synthetic failure after intent')
        for fold in range(5):
            for i in range(1 if fold==0 else 0,30):
                controller.reserve(fold)
                if i%3==0:
                    if i%6==0:controller.sample(fold)
                    controller.fail(fold,reason='Synthetic pre- or post-sampling failure')
                else:
                    slot=controller.sample(fold)
                    controller.store_result(fold,**values(slot))
                    controller.finalize(fold)
            reject('fold_'+str(fold)+'_cannot_allocate_31',lambda f=fold:controller.reserve(f))
        counts=controller.counts()
        check('total_allocation_150_including_failures',counts['allocated']==150 and counts['failed']==50)
        check('exact_30_allocations_each_seed',counts['per_fold']==[30]*5)
        check('100_complete_no_pending',counts['complete']==100 and counts['pending']==0)
        check('all_real_trial_counts_zero',counts['real_trials']==0)
        importance=[]
        for fold,study in enumerate(controller.state['studies']):
            row=dict(fold=fold,scope='synthetic_only',complete=sum(t.state==optuna.trial.TrialState.COMPLETE for t in study.trials),
                feasible=sum(t.state==optuna.trial.TrialState.COMPLETE and all(c<=0 for c in t.user_attrs['constraint_values']) for t in study.trials))
            for label,evaluator in [
                ('fanova',optuna.importance.FanovaImportanceEvaluator(seed=20261108+fold)),
                ('ped_anova',optuna.importance.PedAnovaImportanceEvaluator())]:
                try:
                    scores=optuna.importance.get_param_importances(study,evaluator=evaluator)
                    row[label]=dict(status='COMPUTED',importance=scores)
                    check(f'{label}_fold{fold}_finite_normalized',set(scores)=={'transfer','alpha','time_width','frequency_width','clamp_factor'} and
                          all(math.isfinite(v) and v>=0 for v in scores.values()) and abs(sum(scores.values())-1)<1e-9)
                except Exception as exc:
                    row[label]=dict(status='UNAVAILABLE',error_type=type(exc).__name__,message=redact(str(exc)))
                    check(f'{label}_fold{fold}_computed',False)
            importance.append(row)
        journal_copy=dest/'synthetic-events.jsonl';journal_copy.write_bytes(controller.path.read_bytes())
        # Result immutability and completion cannot be overwritten by another callback.
        reject('completed_result_cannot_be_replaced',lambda:controller.store_result(0,**values(resumed[0])))
        controller.close()
        restored=TrialJournal(local/'budget',scope='synthetic',specification_hash=SPEC)
        check('budget_survives_reopen',restored.counts()==counts)
        restored.close()
        reject('specification_change_blocks_resume',lambda:TrialJournal(local/'budget',scope='synthetic',specification_hash='1'*64))
        reject('real_scope_is_not_connected',lambda:TrialJournal(local/'real-forbidden',scope='official_val',specification_hash=SPEC))
        check('rejected_real_scope_writes_nothing',not (local/'real-forbidden').exists())
        corrupt=TrialJournal(local/'corrupt-fixture',scope='synthetic',specification_hash=SPEC)
        pin=corrupt.events[-1];corrupt.close()
        path=local/'corrupt-fixture'/pin['snapshot']
        # Deliberate corruption is confined to this generated throwaway fixture.
        path.write_bytes(b'corrupt fixture, never deserialize')
        reject('snapshot_hash_checked_before_pickle_load',lambda:TrialJournal(local/'corrupt-fixture',scope='synthetic',specification_hash=SPEC))

        # Crash before/after a journal append. Neither uncertain process may
        # continue. A reopened controller follows durable receipts exactly.
        for position in ('before', 'after'):
            path=local/('write-failure-'+position)
            uncertain=TrialJournal(path,scope='synthetic',specification_hash=SPEC)
            original_save=uncertain._save
            def fail_write(kind, details, save=original_save, when=position):
                if when=='after':save(kind,details)
                raise OSError('Injected journal write/acknowledgement failure')
            uncertain._save=fail_write
            reject(position+'_append_failure_surfaces',lambda:uncertain.reserve(0))
            reject(position+'_append_failure_blocks_same_process',lambda:uncertain.sample(0))
            uncertain.close()
            recovered=TrialJournal(path,scope='synthetic',specification_hash=SPEC)
            check(position+'_append_reopens_from_durable_count',recovered.counts()['allocated']==int(position=='after'))
            recovered.sample(0)
            check(position+'_append_no_double_allocation',recovered.counts()['allocated']==1)
            recovered.fail(0,reason='End injected interrupted slot without replacement')
            recovered.close()

        uncertain=TrialJournal(local/'tell-failure',scope='synthetic',specification_hash=SPEC)
        slot=uncertain.sample(0);uncertain.store_result(0,**values(slot))
        study=uncertain.state['studies'][0];original_tell=study.tell
        def fail_tell(*args,**kwargs):
            original_tell(*args,**kwargs)
            raise OSError('Injected failure after in-memory Optuna completion')
        study.tell=fail_tell
        reject('tell_failure_surfaces',lambda:uncertain.finalize(0))
        reject('tell_failure_blocks_same_process',lambda:uncertain.finalize(0))
        uncertain.close()
        recovered=TrialJournal(local/'tell-failure',scope='synthetic',specification_hash=SPEC)
        check('tell_failure_restores_stored_result',recovered.sample(0)['status']=='RESULT_READY')
        recovered.finalize(0)
        check('tell_failure_completes_same_slot_once',recovered.counts()['allocated']==recovered.counts()['complete']==1)
        check('every_durable_event_has_utc',all(e.get('utc','').endswith('+00:00') for e in recovered.events))
        recovered.close()
        reject('closed_controller_cannot_reserve',lambda:recovered.reserve(1))

        torn=TrialJournal(local/'torn-fixture',scope='synthetic',specification_hash=SPEC)
        torn.close()
        with (local/'torn-fixture/events.jsonl').open('ab') as stream:stream.write(b'{"partial":')
        reject('torn_append_requires_explicit_recovery',lambda:TrialJournal(local/'torn-fixture',scope='synthetic',specification_hash=SPEC))
    put(dest/'importance.json',dict(scope='synthetic_only_not_hyperparameter_evidence',folds=importance,
        warnings=sorted({redact(str(w.message)) for w in notices})))
    result=dict(utc=now(),status='PASS' if all(c['passed'] for c in checks) else 'FAIL',
        total=len(checks),passed=sum(c['passed'] for c in checks),checks=checks,synthetic_budget_counts=counts,
        real_trials=0,new_scores=0,selected_configuration=None,frozen_selection_created=False)
    put(dest/'result.json',result)
    record(ctx,'v16_b1_trial_journal_controls_v2',[dest/'intent.json',dest/'result.json',dest/'importance.json',journal_copy],
           status=result['status'],split='synthetic',seed=20261108)
    print(json.dumps({k:v for k,v in result.items() if k!='checks'}))
    assert result['status']=='PASS'


if __name__=='__main__':main()
