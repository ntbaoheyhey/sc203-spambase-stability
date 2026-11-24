"""After committed selection locks, record access and expose only old S2 errors."""
import json
import subprocess
from close_validation import committed
from common import OUT, artifact, now, read, stop


if __name__ == '__main__':
    stop()
    prereg = committed('docs/v16/PREREG_v18_CSTAR.md')
    frozen = committed('FROZEN_SELECTION_v18.json')
    report = committed('docs/v16/V18_FINAL_COMPARISON.md')
    subprocess.run(['git','merge-base','--is-ancestor',prereg['commit'],frozen['commit']],check=True)
    destination = OUT/'v18/s2-diagnosis'
    destination.mkdir()
    paths = sorted((OUT/'b1-official-analysis/attempts').glob('*/result.json'))
    assert len(paths) == 1, 'Exactly one original S2 failure is expected'
    intent = dict(utc=now(), first_v18_fixed_test_result_access=True,
        intended_read='Only original failure status/error/traceback; no metric field exposed',
        preregistration=prereg, freeze=frozen, selection_report=report,
        source=artifact(__file__), path=str(paths[0]),
        limitation='Instrumented access plus agent attestation, not an OS-wide access log')
    with (destination/'access-intent.json').open('x') as stream:
        json.dump(intent, stream, indent=2)
        stream.write('\n')
        stream.flush()
        import os
        os.fsync(stream.fileno())
    original = read(paths[0])
    assert original['status'] == 'FAIL'
    result = {k:original[k] for k in ('status','error','error_type','traceback') if k in original}
    result.update(utc=now(), original=artifact(paths[0]), no_metric_fields_exposed=True)
    with (destination/'original-error.json').open('x') as stream:
        json.dump(result, stream, indent=2)
        stream.write('\n')
    print(json.dumps(result,indent=2))
