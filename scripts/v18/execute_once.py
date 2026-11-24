"""Durable, non-retrying execution and CPU accounting for authorized v18 steps."""
import argparse
import json
import os
from pathlib import Path
import resource
import subprocess
import time

from common import OUT, artifact, now, stop


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['retention', 'retention-recovery', 's2'])
    args = parser.parse_args()
    stop()
    if args.stage in ('retention', 'retention-recovery'):
        command = ['.qa/v16-metrics311/bin/python', 'scripts/v18/retain_validation.py']
        assert (OUT/'b1-official-validation/selection.json').is_file()
        assert (OUT/'v18/validation-continuation/result.json').is_file()
        if args.stage == 'retention-recovery':
            from close_validation import committed
            committed('docs/v16/V18_RETENTION_DIAGNOSIS.md')
            committed('docs/v16/OPERATIONAL_DEVIATIONS.md')
            committed('scripts/v18/retain_validation.py')
            previous = json.loads((OUT/'v18/retention-execution/result.json').read_text())
            failure = json.loads((OUT/'b1-official-validation/selected-retention/attempts/0000/result.json').read_text())
            assert previous['status'] == failure['status'] == 'FAIL'
            assert failure['error'] == "Model worker failed: [Errno 2] No such file or directory: 'outputs/v16_20261108T162135Z/local-only/b1-official-validation/selected-artifacts/1516185_deg2'"
            assert not (OUT/'local-only/b1-official-validation/selected-artifacts').exists()
            controls = json.loads((OUT/'v18/retention-controls.json').read_text())
            assert controls['status'] == 'PASS'
            for pin in controls['sources']:
                assert artifact(pin['path']) == pin
    else:
        from close_validation import committed
        committed('docs/v16/V18_FINAL_COMPARISON.md')
        selection = json.loads((OUT/'b1-official-validation/selection.json').read_text())
        if selection['status'] != 'NO_NONTRIVIAL_SELECTION':
            committed('docs/v16/PREREG_v18_CSTAR.md')
            committed('FROZEN_SELECTION_v18.json')
        else:
            assert not Path('FROZEN_SELECTION_v18.json').exists()
        committed('docs/v16/V18_S2_DIAGNOSIS.md')
        committed('docs/v16/OPERATIONAL_DEVIATIONS.md')
        command = ['.qa/v14-device/bin/python', 'scripts/v16/b1_official_analysis.py']
    source = command[1]
    assert Path(source).read_bytes() == subprocess.check_output(['git', 'show', 'HEAD:'+source])
    destination = OUT/'v18'/(args.stage+'-execution')
    destination.mkdir()  # An existing attempt is a hard refusal, including a failed one.
    intent = dict(utc=now(), stage=args.stage, command=command, pid=os.getpid(),
                  implementation=artifact(__file__), child_source=artifact(source),
                  source_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
                  automatic_retry=False, new_gpu_hours=0, cstar_test_scoring=False)
    with (destination/'intent.json').open('x') as stream:
        stream.write(json.dumps(intent,indent=2)+'\n')
        stream.flush()
        os.fsync(stream.fileno())
    started = time.monotonic()
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    with (destination/'stdout.log').open('xb') as log:
        process = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT)
        (destination/'child.json').write_text(json.dumps(dict(utc=now(),pid=process.pid,command=command),indent=2)+'\n')
        code = process.wait()
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu = after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime
    result = dict(utc=now(),stage=args.stage,status='PASS' if code==0 else 'FAIL',
                  exit_code=code,wall_seconds=time.monotonic()-started,
                  waited_children_cpu_seconds=cpu,waited_children_cpu_hours=cpu/3600,
                  automatic_retry=False,new_gpu_hours=0,cstar_test_scoring=False,
                  log=artifact(destination/'stdout.log'))
    (destination/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))
    raise SystemExit(code)


if __name__ == '__main__':
    main()
