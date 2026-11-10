"""One v18-frozen exploratory pass through the unchanged selected entry point."""
import fcntl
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
    lock=(root/'.selected-launch.lock').open('a')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    part=committed(root/'part-a-result.json')
    assert read(part['path'])['status'] in ('COMPLETE','STOPPED')
    assert not (OUT/'b1-selected-test').exists()
    assert not (OUT/'local-only/b1-selected-test').exists()
    passed=[]
    for p in sorted((root/'selected-preflight').glob('*/result.json')):
        if read(p)['status']=='PASS':passed.append(committed(p))
    assert passed
    prerequisites=[committed(p) for p in (__file__,'scripts/v19/v18_freeze.py',
        'scripts/v19/metadata.py','docs/v16/OPERATIONAL_DEVIATIONS.md',
        'FROZEN_SELECTION_v18.json','docs/v16/PREREG_v18_CSTAR.md',
        root/'selected-fixtures/0000/result.json')]
    fresh(root/'selected-official-intent.json',dict(utc=now(),pid=os.getpid(),
        part_a=part,preflight=passed[-1],prerequisites=prerequisites,
        scientific_label='EXPLORATORY',selected_test_passes=1,no_automatic_restart=True))
    start=time.monotonic();cpu=time.process_time()
    try:
        import torch
        from v18_freeze import install
        install()
        from b1_selected_execution import run
        result=run()
        outcome=dict(status=result['status'],scientific_label='EXPLORATORY',
            result=artifact(OUT/'b1-selected-test/attempts/0000/result.json'))
    except BaseException as exc:
        outcome=dict(status='STOPPED_PART_B',error=redact(str(exc)),traceback=redact(traceback.format_exc()),
            scientific_label='EXPLORATORY',automatic_restart=False)
    children=resource.getrusage(resource.RUSAGE_CHILDREN)
    outcome.update(utc=now(),wall_seconds=time.monotonic()-start,
        cpu_seconds_lower_bound=time.process_time()-cpu+children.ru_utime+children.ru_stime,new_gpu_hours=0)
    fresh(root/'selected-run-result.json',outcome)
    print(json.dumps(outcome),flush=True)


if __name__=='__main__':main()
