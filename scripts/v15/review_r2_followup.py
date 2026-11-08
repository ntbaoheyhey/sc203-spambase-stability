"""Join the current analysis, then audit and report once in CPU slot 2.

This controller never retries inference, calls the network, scores test methods,
or issues Final Z. A failed child blocks dependent reporting.
"""
import json
import subprocess
import time
import traceback

import common as c

PYTHON = '.qa/v14-device/bin/python'
DEADLINE = '2026-11-09T00:00:00'


def guard():
    c.stop()
    assert c.now() < DEADLINE, 'Authorized deadline reached'


def run_once(name, script, arguments=()):
    guard()
    command = [PYTHON, 'scripts/v15/run_logged.py', name,
               PYTHON, '-u', 'scripts/v15/' + script, *arguments]
    receipt = c.OUT / (name + '-dispatch-intent.json')
    assert not receipt.exists(), 'Existing intent must be reconciled; no retry'
    c.put(receipt, {'utc': c.now(), 'command': command,
                    'script': c.artifact('scripts/v15/' + script),
                    'network': False, 'automatic_retries': 0})
    environment = dict(c.os.environ, PYTHONPATH='src', OMP_NUM_THREADS='1',
                       OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1',
                       VECLIB_MAXIMUM_THREADS='1', PYTHONUNBUFFERED='1')
    with (c.OUT / (name + '-dispatch.log')).open('x') as log:
        process = subprocess.Popen(['caffeinate', '-i', '-s', *command],
                                   env=environment, stdout=log, stderr=subprocess.STDOUT)
        c.put(c.OUT / (name + '-dispatch.json'),
              {'utc': c.now(), 'pid': process.pid, 'command': command,
               'intent': c.artifact(receipt)})
        while process.poll() is None:
            # The child owns its current work unit and checks STOP itself.
            time.sleep(5)
    assert process.returncode == 0, (name, process.returncode)
    result = c.OUT / (name + '-result.json')
    assert c.read(result)['returncode'] == 0
    return c.artifact(result)


def main():
    ctx = c.launch('r2-review-followup', 'scripts/v15/review_r2_followup.py',
                   device='local-controller')
    singleton = c.mutex('r2-review-followup')
    result = {'utc': c.now(), 'status': 'waiting_for_existing_analysis',
              'network': False, 'new_inference': False, 'final_z': False, 'stages': []}
    try:
        prerequisite = c.OUT / 'r2-alt-analysis-wrapper-result.json'
        while not prerequisite.exists():
            guard()
            controller = c.OUT / 'r2-continuation-result.json'
            if controller.exists():
                assert c.read(controller)['status'] != 'blocked', 'Existing continuation blocked'
            time.sleep(10)
        assert c.read(prerequisite)['returncode'] == 0
        result['stages'].append(c.artifact(prerequisite))
        # The completed analysis wrapper has released slot 2. P1 may keep slot 1.
        result['stages'].append(run_once('baseline-aggregate-slot-wrapper',
            'verify_aggregate_slot.py', ['--stage', 'baseline', '--slot', '2']))
        result['stages'].append(run_once('baseline-delta-full-wrapper',
            'verify_baseline_deltas.py'))
        result['stages'].append(run_once('report-full-baseline-wrapper',
            'report_full_results.py', ['--stage', 'baseline']))
        result['stages'].append(run_once('report-r2-comparison-details-wrapper',
            'report_r2_comparison_details.py'))
        result.update(status='complete_pending_agent_review',
                      next='Read both reports, prepare versioned manuscript and visually inspect PDF; continue P1 and deadline obligations')
    except BaseException as error:
        result.update(status='blocked', error_type=type(error).__name__,
                      reason=c.redact(str(error)), traceback=c.redact(traceback.format_exc()),
                      next='Inspect retained receipts; no automatic retry or dependent report')
    finally:
        result.update(utc_finished=c.now(), wall_s=time.monotonic() - ctx['start'])
        receipt = c.OUT / 'r2-review-followup-result.json'
        c.put(receipt, result)
        c.record(ctx, 'v15_r2_review_followup', [receipt], status=result['status'])
    print(json.dumps({k: v for k, v in result.items() if k != 'traceback'}), flush=True)
    singleton.close()


if __name__ == '__main__':
    main()
