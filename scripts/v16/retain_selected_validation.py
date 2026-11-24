"""Retain the completed validation winner before any committed test freeze.

No new suggestion or metric is allowed. Missing final selection refuses before
model initialization. Completed retention artifacts are verified on resume.
"""
import argparse
import fcntl
import json
import os
import time
import traceback
from pathlib import Path

from common import OUT,artifact,launch,now,read,record,redact,stop
from b1_val_controller import prepare
from b1_val_protocol import ROOT,LOCAL,verify_sources
from b1_official_controller import atomic_document
from b1_official_plan import require_execution_plan


DEST=ROOT/'selected-retention'


def run():
    stop()
    binding,folds=prepare()
    if not (ROOT/'selection.json').exists() or not (ROOT/'importance.json').exists():
        raise RuntimeError('Complete real selection and importance results required before retention')
    if read(ROOT/'binding.json') != binding:
        raise RuntimeError('Current official validation binding differs')
    lock=(ROOT/'.controller.lock').open('a')
    try:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        from b1_val_budget import FIXED_LIMIT,VALIDATION_LIMIT,HEADROOM
        from b1_earned_budget import EarnedStudyBudget as StudyBudget
        from b1_selection_finalization import validate_final,selected_branch
        from b1_val_remote import OfficialRemoteProvider
        from b1_val_budgeted_journal import BudgetSelectionRunner
        from b1_val_score_cache import hash_value
        from b1_selection_transform import SelectionConfig
        budget=provider=runner=None
        DEST.mkdir(exist_ok=True)
        attempts=DEST/'attempts';attempts.mkdir(exist_ok=True)
        number=len(list(attempts.iterdir()));attempt=attempts/f'{number:04d}';attempt.mkdir()
        ctx=launch('selected-validation-retention-'+str(number),__file__,parameters=dict(
            scope='official_val',new_trials=0,new_metrics=0,new_gpu_hours=0))
        atomic_document(attempt/'intent.json',dict(utc=now(),selection=artifact(ROOT/'selection.json'),
            importance=artifact(ROOT/'importance.json'),binding=artifact(ROOT/'binding.json'),
            implementation=artifact(__file__),pid=os.getpid()))
        result=None
        try:
            budget=StudyBudget(LOCAL/'budget.lock',scope='official_val',
                roots=dict(validation=[LOCAL,ROOT],fixed_test=[OUT/'b1-official-fixed',OUT/'local-only/b1-official-fixed']),
                limits=dict(validation=VALIDATION_LIMIT,fixed_test=FIXED_LIMIT),headroom=HEADROOM)
            provider=OfficialRemoteProvider(budget=budget,directory=LOCAL/'retention-workers'/f'{number:04d}',
                sources=binding['sources'])
            if provider.runtime != read(ROOT/'runtime.json')['runtime']:
                raise RuntimeError('Retention runtime differs from selection')
            runner=BudgetSelectionRunner(LOCAL/'study',rows=binding['rows'],folds=folds,
                input_pins=provider.pins,runtime=provider.runtime,provider=provider,scope='official_val',
                include_clip=True,budget=budget,protocol_sha256=hash_value(binding))
            summary=read(ROOT/'selection.json')
            if runner._read_index('official-validation-summary.json') != summary:
                raise RuntimeError('Published selection differs from durable final comparison')
            chosen=validate_final(summary,runner.journal.counts(),binding['rows'])
            before=provider.request('stats')
            receipts=[]
            if chosen is not None:
                config=SelectionConfig(**chosen['config'])
                for row in binding['rows']:
                    stop();verify_sources(binding['sources'])
                    sid=row['sample_id'];branch=selected_branch(config,chosen['routes'],row['attributes'])
                    directory=LOCAL/'selected-artifacts'/sid
                    if (directory/'result.json').exists():
                        saved=read(directory/'result.json')
                        for key in ('original_render','audio','floats'):
                            if artifact(saved[key]['path']) != saved[key]:
                                raise RuntimeError('Retained selected artifact changed')
                        floats=read(saved['floats']['path'])
                        if artifact(floats['archive']['path']) != floats['archive']:
                            raise RuntimeError('Retained float archive changed')
                    else:
                        if directory.exists():
                            raise RuntimeError('Incomplete retained artifact; inspect before reconstructing')
                        saved=provider.request('retain',directory=str(directory),sample_id=sid,branch=branch,
                            config=chosen['config'])
                    render=read(saved['original_render']['path'])
                    # Require the exact selected recipe/branch and original inputs.
                    spec=render['specification']
                    expected=('S' if config.alpha==0 else branch)
                    if (spec['branch']!=expected or spec['inputs']!={b:binding['input_pins'][sid][b] for b in ('X','V','S')}):
                        raise RuntimeError('Retained render is not the selected sample/branch')
                    if expected not in ('X','S'):
                        cfg=dict(chosen['config'],transfer=expected)
                        if spec['config']!=cfg:
                            raise RuntimeError('Retained configuration differs from frozen candidate')
                    receipts.append(dict(sample_id=sid,source_id=row['source_id'],branch=branch,
                        receipt=artifact(directory/'result.json')))
            after=provider.request('stats')
            if before['metric_calls']!=0 or after['metric_calls']!=0:
                raise RuntimeError('Retention must never rescore validation')
            test=require_execution_plan('fixed_test')
            if set(r['source_id'] for r in test['rows']) & {r['source_id'] for r in binding['rows']}:
                raise RuntimeError('Selection/test source overlap')
            result=dict(utc=now(),status='RETAINED_PENDING_COMMITTED_FREEZE' if chosen else 'NO_NONTRIVIAL_SELECTION',
                chosen=chosen,selection=artifact(ROOT/'selection.json'),importance=artifact(ROOT/'importance.json'),
                source_binding=artifact(ROOT/'binding.json'),runtime=artifact(ROOT/'runtime.json'),
                rows=binding['rows'],retained=receipts,counts=runner.journal.counts(),
                test_plan_identity=test['identity_sha256'],new_metrics=0,new_trials=0,new_gpu_hours=0,
                frozen_selection_created=False,selected_test_scored=False)
            atomic_document(DEST/'result.json',result)
            atomic_document(attempt/'resources.json',budget.report())
        except BaseException as exc:
            result=dict(utc=now(),status='FAIL',error=redact(str(exc)),traceback=redact(traceback.format_exc()),
                frozen_selection_created=False,selected_test_scored=False,new_gpu_hours=0)
            raise
        finally:
            for obj in (runner,provider,budget):
                if obj is not None:obj.close()
            result['wall_s']=time.monotonic()-ctx['start']
            atomic_document(attempt/'result.json',result)
            record(ctx,'v16_selected_validation_retention_'+str(number),[attempt/'intent.json',attempt/'result.json'],
                status=result['status'],split='official_val',seed=20261108)
        return result
    finally:
        fcntl.flock(lock,fcntl.LOCK_UN);lock.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.parse_args()
    print(json.dumps(run(),allow_nan=False))
