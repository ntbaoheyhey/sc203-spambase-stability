"""One analysis of the completed exploratory C* pass; no score requests."""
import json
import os
import resource
import time
import traceback
from common import OUT, artifact, now, read, redact, stop
from metadata import committed, fresh


def main():
    stop()
    root=OUT/'v19'
    assert read(root/'selected-run-result.json')['status']=='SELECTED_SCORES_COMPLETE_ANALYSIS_PENDING'
    assert not (OUT/'b1-selected-analysis').exists()
    pins=[committed(p) for p in (__file__,'scripts/v19/v18_freeze.py',
        root/'selected-analysis-fixture/result.json')]
    fresh(root/'selected-analysis-intent.json',dict(utc=now(),pid=os.getpid(),sources=pins,
        scoring=artifact(root/'selected-run-result.json'),scientific_label='EXPLORATORY',holm_slots=2300))
    start=time.monotonic();cpu=time.process_time()
    try:
        import torch
        from v18_freeze import install
        install()
        from b1_selected_analysis import run
        result=run()
        outcome=dict(status=result['status'],result=artifact(OUT/'b1-selected-analysis/attempts/0000/result.json'))
    except BaseException as exc:
        outcome=dict(status='STOPPED_PART_B',error=redact(str(exc)),traceback=redact(traceback.format_exc()),no_restart=True)
    children=resource.getrusage(resource.RUSAGE_CHILDREN)
    outcome.update(utc=now(),wall_seconds=time.monotonic()-start,
        cpu_seconds_lower_bound=time.process_time()-cpu+children.ru_utime+children.ru_stime,
        scientific_label='EXPLORATORY',new_gpu_hours=0)
    fresh(root/'selected-analysis-result.json',outcome)
    print(json.dumps(outcome),flush=True)


if __name__=='__main__':main()
