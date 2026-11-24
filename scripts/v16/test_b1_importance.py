"""Check importance failure reporting against already-generated fake trials."""
from common import *
import copy
import math
import optuna
from b1_trial_journal import TrialJournal
from b1_importance import report_journal, report_study, PARAMETERS
from test_b1_trial_journal import SPEC


def main():
    ctx = launch('b1-importance-controls', __file__, parameters=dict(scope='synthetic_only',
        real_trials=0, reuse_completed_synthetic_journal=True, official_audio_read=False))
    dest = OUT/'b1-importance-controls'; dest.mkdir()
    put(dest/'intent.json', dict(utc=now(), parameters=ctx['parameters'],
        implementation=artifact('scripts/v16/b1_importance.py'),
        journal=artifact(OUT/'local-only/b1-trial-journal-controls-v2/budget/events.jsonl')))
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    journal = TrialJournal(OUT/'local-only/b1-trial-journal-controls-v2/budget',
                           scope='synthetic', specification_hash=SPEC)
    before = journal.path.read_bytes()
    report = report_journal(journal)
    checks = []
    def check(name, condition): checks.append(dict(name=name, passed=bool(condition)))
    check('no_suggestions_or_event_mutation', before == journal.path.read_bytes())
    check('counts_include_fifty_failed_allocations', report['counts']['allocated']==150 and report['counts']['failed']==50)
    check('no_homogeneous_pool_claim', report['pooled_raw_objectives'] is False)
    for fold in report['folds']:
        for method in ('fanova','ped_anova'):
            value=fold[method]
            check(f'fold{fold["fold"]}_{method}_finite',value['status']=='COMPUTED' and
                set(value['importance'])==set(PARAMETERS) and
                abs(sum(value['importance'].values())-1)<1e-9 and
                all(math.isfinite(v) and v>=0 for v in value['importance'].values()))
        check(f'fold{fold["fold"]}_constraint_counts',0<fold['feasible']<fold['complete']==20)
    empty=optuna.create_study(direction='maximize')
    r=report_study(empty,seed=0,allocated_slots=0)
    check('empty_study_has_no_zero_importance',all(r[m]['status']=='UNDEFINED' and r[m]['importance'] is None for m in ('fanova','ped_anova')))
    constant=optuna.create_study(direction='maximize')
    for trial in journal.state['studies'][0].trials:
        if trial.state==optuna.trial.TrialState.COMPLETE:
            constant.add_trial(optuna.trial.create_trial(params=trial.params, distributions=trial.distributions,
                value=.5,user_attrs=trial.user_attrs))
    r=report_study(constant,seed=0,allocated_slots=20)
    check('constant_objective_has_no_uniform_fabrication',all(r[m]['reason']=='CONSTANT_OBJECTIVE' and r[m]['importance'] is None for m in ('fanova','ped_anova')))
    frozen=copy.deepcopy(journal.state['studies'][0])
    one=optuna.create_study(direction='maximize')
    first=next(t for t in frozen.trials if t.state==optuna.trial.TrialState.COMPLETE)
    one.add_trial(first)
    r=report_study(one,seed=0,allocated_slots=1)
    check('single_trial_is_undefined',all(r[m]['reason']=='FEWER_THAN_TWO_COMPLETE_TRIALS' for m in ('fanova','ped_anova')))
    journal.close()
    put(dest/'importance.json',report)
    result=dict(utc=now(),status='PASS' if all(c['passed'] for c in checks) else 'FAIL',
        total=len(checks),passed=sum(c['passed'] for c in checks),checks=checks,
        real_trials=0,new_scores=0,new_suggestions=0)
    put(dest/'result.json',result)
    record(ctx,'v16_b1_importance_controls',[dest/'intent.json',dest/'result.json',dest/'importance.json'],
           status=result['status'],split='synthetic',seed=20261108)
    print(json.dumps({k:v for k,v in result.items() if k!='checks'}))
    assert result['status']=='PASS'


if __name__=='__main__': main()
