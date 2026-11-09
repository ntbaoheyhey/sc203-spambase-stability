"""Attest already-durable validation completion after a resource-report failure.

Never constructs a scorer, model provider or trial runner; never recomputes the
selection/importance. Original failure receipts remain byte-for-byte unchanged.
"""
from contextlib import ExitStack
import fcntl
import json
from pathlib import Path
import resource
import shutil
import time

from common import OUT, artifact, now, read, stop
from comp_audit import STUDY, index
from b1_selection_finalization import validate_final
from b1_realized_storage import allocation, FIXED_ROOTS, VALIDATION_ROOTS
from b1_rolling_budget import check


def main():
    from close_validation import committed
    stop()
    for p in ('docs/v16/V18_VALIDATION_COMPLETION_RECOVERY.md',
              'docs/v16/OPERATIONAL_DEVIATIONS.md','scripts/v18/recover_completion.py',
              'scripts/v18/budget_report.py','scripts/v18/test_budget_report.py'):
        committed(p)
    start=time.monotonic();before=time.process_time()
    original=OUT/'v18/validation-continuation/result.json'
    failure=read(original)
    assert failure['result']['status']=='FAIL'
    assert failure['result']['error']=="dict() got multiple values for keyword argument 'headroom_bytes'"
    assert read(OUT/'v18/completion-boundaries.json')['status']=='PASS'
    controls=read(OUT/'v18/budget-report-controls.json')
    assert controls['status']=='PASS'
    for pin in controls['sources']:
        assert artifact(pin['path'])==pin
    dest=OUT/'v18/validation-completion-recovery'
    dest.mkdir()
    with ExitStack() as stack:
        for p in (OUT/'b1-official-validation/.controller.lock',STUDY/'journal/.lock',
                  OUT/'local-only/b1-official-validation/budget.lock'):
            lock=stack.enter_context(p.open('a'))
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        (dest/'intent.json').write_text(json.dumps(dict(utc=now(),original_failure=artifact(original),
            diagnosis=artifact('docs/v16/V18_VALIDATION_COMPLETION_RECOVERY.md'),
            controls=artifact(OUT/'v18/budget-report-controls.json'),new_metrics=0,new_trials=0,
            controller_restart=False,implementation=artifact(__file__)),indent=2)+'\n')
        root=OUT/'b1-official-validation'
        summary=read(root/'selection.json');importance=read(root/'importance.json')
        binding=read(root/'binding.json')
        assert index('official-validation-summary.json')==summary
        assert importance==read(OUT/'completed-validation-analysis/importance.json')
        assert importance['counts']==summary['counts']
        assert summary['evaluated']==147 and summary['unavailable']==3
        validate_final(summary,summary['counts'],binding['rows'])
        assert artifact(STUDY/'journal/events.jsonl')==read(OUT/'v18/state-check.json')['journal']
        for pin in binding['sources']:
            assert artifact(pin['path'])==pin
        resources=check(shutil.disk_usage('.').free,allocation(FIXED_ROOTS),allocation(VALIDATION_ROOTS))
        resources.update(utc=now(),scope='post_completion_snapshot_only',
                         historical_write_check_counts='UNAVAILABLE_PROCESS_EXITED',
                         fixed_test_metric_files_opened=False)
        (dest/'resources.json').write_text(json.dumps(resources,indent=2)+'\n')
        result=dict(utc=now(),status='SELECTION_COMPLETE_PENDING_RETENTION_AND_FREEZE',
            original_attempt_status='FAIL_RESOURCE_REPORT_ONLY',original_failure=artifact(original),
            counts=summary['counts'],evaluated=147,unavailable=3,new_allocations=0,new_metrics=0,
            selection=artifact(root/'selection.json'),importance=artifact(root/'importance.json'),
            runtime=artifact(root/'runtime.json'),boundaries=artifact(OUT/'v18/completion-boundaries.json'),
            resources=artifact(dest/'resources.json'),importance_matches_completed_snapshot=True,
            selected_test_scored=False,controller_restart=False,selection_recomputed=False,
            wall_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-before,new_gpu_hours=0)
        (dest/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))


if __name__=='__main__':
    main()
