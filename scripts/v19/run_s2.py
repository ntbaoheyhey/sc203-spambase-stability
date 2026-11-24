"""Exactly one authorized v19 invocation of the unchanged fixed S2 entry."""
import fcntl
import json
import os
from pathlib import Path
import resource
import time
import traceback
from common import OUT, artifact, now, read, redact, stop
from metadata import committed, fresh


def main():
    stop()
    root = OUT / 'v19'
    lock = (root / '.s2-launch.lock').open('a')
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    pins = [committed(p) for p in (
        __file__, 'scripts/v19/metadata.py', 'scripts/v16/b1_official_analysis.py',
        'docs/v16/V19_S2_BINDING_DIAGNOSIS.md', 'docs/v16/S2_BINDING_AMENDMENT_v19.md',
        'docs/v16/OPERATIONAL_DEVIATIONS.md',
        root / 's2-preflight/0001/result.json', root / 's2-fixtures/0000/result.json')]
    for p in pins[-2:]:
        assert read(p['path'])['status'] == 'PASS'
    dest = OUT / 'b1-official-analysis'
    assert sorted(p.name for p in (dest / 'attempts').iterdir()) == ['0000', '0001']
    fresh(root / 's2-official-intent.json', dict(utc=now(), pid=os.getpid(),
        authorization=artifact(root / 'authorization.json'), prerequisites=pins,
        attempt='0002', official_v19_attempts=1, fourth_attempt_authorized=False))
    start = time.monotonic()
    usage = resource.getrusage(resource.RUSAGE_SELF)
    try:
        from b1_official_analysis import run
        result = run()
        outcome = dict(status=result['status'], official_result=artifact(dest / 'attempts/0002/result.json'))
    except BaseException as exc:
        outcome = dict(status='STOPPED_PART_A', error=redact(str(exc)),
            traceback=redact(traceback.format_exc()), no_restart=True)
        if (dest / 'attempts/0002/result.json').exists():
            outcome['official_result'] = artifact(dest / 'attempts/0002/result.json')
    end = resource.getrusage(resource.RUSAGE_SELF)
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    outcome.update(utc=now(), wall_seconds=time.monotonic()-start,
        cpu_seconds_lower_bound=end.ru_utime+end.ru_stime-usage.ru_utime-usage.ru_stime+
        children.ru_utime+children.ru_stime, official_v19_attempts=1, new_gpu_hours=0)
    fresh(root / 's2-run-result.json', outcome)
    print(json.dumps(outcome), flush=True)


if __name__ == '__main__':
    main()
