"""Single official-val study: at most 150 source-CV trials, never test selection."""
import argparse
import fcntl
import json
import os
import subprocess
import time
import traceback

from common import OUT, artifact, launch, now, read, record, redact, stop
from b1_val_protocol import ROOT, LOCAL, require_plan, committed_sources, verify_sources
from b1_official_plan import committed_json
from b1_official_controller import atomic_document


def prepare():
    plan = require_plan()
    sources = committed_sources()
    folds, pin = committed_json(OUT/'selection-folds-prospective/folds.json')
    if subprocess.check_output(['git','branch','--show-current'],text=True).strip()!='research-v5-panel':
        raise RuntimeError('Official work restricted to research-v5-panel')
    return dict(scope='official_val', plan_identity=plan['identity_sha256'],
        sources=sources, folds=pin, rows=plan['selection_rows'], input_pins=plan['input_pins'],
        no_test_selection=True, no_test_scores_read=True, aliases_allowed=False,
        parameters=dict(maximum_trials=150, trials_per_seed=30, seeds=list(range(20261108,20261113)),
            outer_folds=5, inner_folds=4, threads=2, new_gpu_hours=0)), folds['folds']


def run(maximum_new_trials):
    if type(maximum_new_trials) is not int or not 0<=maximum_new_trials<=150:
        raise ValueError('Batch bound must be 0..150; total study remains at most 150')
    binding, folds = prepare()  # All actual gates before new files/model imports.
    ROOT.mkdir(exist_ok=True)
    lock = (ROOT/'.controller.lock').open('a')
    try:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        atomic_document(ROOT/'binding.json',binding)
        attempts=ROOT/'attempts';attempts.mkdir(exist_ok=True)
        number=len(list(attempts.iterdir()));dest=attempts/f'{number:04d}';dest.mkdir()
        ctx=launch('official-validation-'+str(number),__file__,device='cpu-selection',
            parameters=dict(maximum_new_trials=maximum_new_trials,maximum_total=150,scope='official_val',
                source_cv=True,test_audio_read=False,new_gpu_hours=0))
        atomic_document(dest/'intent.json',dict(utc=now(),binding=artifact(ROOT/'binding.json'),
            parameters=ctx['parameters'],source_commit=ctx['commit_sha'],pid=os.getpid()))
        provider=runner=budget=None;result=None
        try:
            if maximum_new_trials:
                from audit_val_normalizer_coverage import diagnose
                coverage=diagnose(binding['rows'],folds)
                if any(r['missing_normalizers'] for r in coverage):
                    raise RuntimeError('Committed validation lacks fitting-only normalizers; no trial allocated. Inspect coverage before selection.')
            import optuna
            from b1_val_budget import StudyBudget,FIXED_LIMIT,VALIDATION_LIMIT,HEADROOM
            from b1_val_remote import OfficialRemoteProvider
            from b1_val_budgeted_journal import BudgetSelectionRunner
            from b1_val_score_cache import hash_value
            from b1_val_importance import report_journal
            optuna.logging.set_verbosity(optuna.logging.WARNING)
            budget=StudyBudget(LOCAL/'budget.lock',scope='official_val',
                roots=dict(validation=[LOCAL,ROOT],fixed_test=[OUT/'b1-official-fixed',OUT/'local-only/b1-official-fixed']),
                limits=dict(validation=VALIDATION_LIMIT,fixed_test=FIXED_LIMIT),headroom=HEADROOM)
            provider=OfficialRemoteProvider(budget=budget,directory=LOCAL/'attempts'/f'{number:04d}',sources=binding['sources'])
            control=provider.request('control')
            if control['status']!='PASS':
                raise RuntimeError('Common-prefix validation scorer control failed')
            atomic_document(ROOT/'runtime.json',dict(runtime=provider.runtime,provider=provider.binding,
                metric_packages=provider.metric_packages,selection_optuna=optuna.__version__,
                metric_optuna=provider.worker_optuna,canonical_audit=artifact(OUT/'canonical-runtime-audit-v2/result.json')))
            runner=BudgetSelectionRunner(LOCAL/'study',rows=binding['rows'],folds=folds,
                input_pins=provider.pins,runtime=provider.runtime,provider=provider,scope='official_val',
                include_clip=True,budget=budget,protocol_sha256=hash_value(binding))
            before=runner.journal.counts()['allocated']
            for fold in range(5):
                while runner.journal.counts()['per_fold'][fold]<30 or runner.journal._pending(fold):
                    verify_sources(binding['sources'])
                    new=runner.journal.counts()['allocated']-before
                    if new>=maximum_new_trials and not runner.journal._pending(fold):
                        break
                    runner.advance_fold(fold,maximum_new_allocations=1)
                    print(json.dumps(dict(phase='official_val',fold=fold,counts=runner.journal.counts())),flush=True)
                if runner.journal.counts()['per_fold'][fold]==30 and not runner.journal._pending(fold):
                    runner.evaluate_outer(fold)
                if runner.journal.counts()['allocated']-before>=maximum_new_trials:
                    break
            counts=runner.journal.counts()
            final=importance=None
            if counts['allocated']==150 and counts['pending']==0:
                for fold in range(5):
                    runner.evaluate_outer(fold)
                final=runner.final_comparison()
                importance=report_journal(runner.journal)
                atomic_document(ROOT/'selection.json',final)
                atomic_document(ROOT/'importance.json',importance)
            stats=provider.request('stats')
            atomic_document(dest/'worker-statistics.json',stats)
            atomic_document(dest/'resources.json',budget.report())
            result=dict(status='SELECTION_COMPLETE_PENDING_RETENTION_AND_FREEZE' if final else 'PARTIAL',
                counts=counts,new_allocations=counts['allocated']-before,metric_calls_this_worker=stats['metric_calls'],
                final=artifact(ROOT/'selection.json') if final else None,
                importance=artifact(ROOT/'importance.json') if importance else None,
                frozen_selection_created=False,selected_test_scored=False,new_gpu_hours=0)
        except BaseException as exc:
            result=dict(status='STOPPED' if isinstance(exc,InterruptedError) else 'FAIL',
                error_type=type(exc).__name__,error=redact(str(exc)),traceback=redact(traceback.format_exc()),
                new_gpu_hours=0,automatic_retry=False)
            raise
        finally:
            for obj in (runner,provider,budget):
                if obj is not None:
                    obj.close()
            result.update(utc=now(),wall_s=time.monotonic()-ctx['start'])
            atomic_document(dest/'result.json',result)
            record(ctx,'v16_official_validation_attempt_'+str(number),[dest/'intent.json',dest/'result.json'],
                status=result['status'],split='official_val',seed=20261108)
        return result
    finally:
        fcntl.flock(lock,fcntl.LOCK_UN);lock.close()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--maximum-new-trials',type=int,default=150)
    args=parser.parse_args()
    try:
        print(json.dumps(run(args.maximum_new_trials)),flush=True)
    except (RuntimeError,ValueError,InterruptedError) as exc:
        print(json.dumps(dict(status='REFUSED_OR_FAILED',error=redact(str(exc)))),flush=True)
        return 3
    return 0


if __name__=='__main__':
    sys_exit=__import__('sys').exit
    sys_exit(main())
