"""Join the existing P1 run and audit it once; never fit or open test83."""
import json
import time
import traceback

import common as c
from review_r2_followup import guard, run_once


def validate_completion(path):
    result = c.read(path)
    assert result['status'] == 'complete'
    assert result['sources'] == 329
    assert result['test_scored'] is False
    assert result['FROZEN_SELECTION_created'] is False
    assert result['gate_P1_full'] in {'PASS', 'FAIL'}
    assert bool(result['passed_candidates']) == (result['gate_P1_full'] == 'PASS')
    return result


def main():
    ctx = c.launch('p1-review-followup', 'scripts/v15/review_p1_followup.py',
                   device='local-controller')
    singleton = c.mutex('p1-review-followup')
    result = {'utc': c.now(), 'status': 'waiting_for_existing_analysis',
              'network': False, 'new_inference': False, 'final_z': False,
              'new_method_test_scored': False, 'stages': []}
    try:
        prerequisite = c.OUT / 'p1-full-statistics-wrapper-result.json'
        while not prerequisite.exists():
            guard()
            controller = c.OUT / 'r2-continuation-result.json'
            if controller.exists():
                assert c.read(controller)['status'] != 'blocked', 'Existing continuation blocked'
            time.sleep(10)
        guard()
        assert c.read(prerequisite)['returncode'] == 0
        summary = validate_completion(c.OUT / 'p1-full-statistics/result.json')
        result['stages'].append(c.artifact(prerequisite))
        # The statistics wrapper has finished and released slot 1.
        result['stages'].append(run_once('p1-aggregate-slot-wrapper',
            'verify_aggregate_slot.py', ['--stage', 'p1', '--slot', '1']))
        result['stages'].append(run_once('report-full-p1-wrapper',
            'report_full_results.py', ['--stage', 'p1']))
        result.update(status='complete_pending_agent_review',
                      gate_P1_full=summary['gate_P1_full'],
                      passed_candidates=summary['passed_candidates'],
                      next=('Review locked M3 prerequisites before any full fit; no automatic freeze or test'
                            if summary['gate_P1_full'] == 'PASS' else
                            'Report negative headroom gate; M3 full and new-method test remain closed'))
    except BaseException as error:
        result.update(status='blocked', error_type=type(error).__name__,
                      reason=c.redact(str(error)), traceback=c.redact(traceback.format_exc()),
                      next='Reconcile retained receipts; no automatic retry or dependent report')
    finally:
        result.update(utc_finished=c.now(), wall_s=time.monotonic() - ctx['start'])
        receipt = c.OUT / 'p1-review-followup-result.json'
        c.put(receipt, result)
        c.record(ctx, 'v15_p1_review_followup', [receipt], status=result['status'])
    print(json.dumps({k: v for k, v in result.items() if k != 'traceback'}), flush=True)
    singleton.close()


if __name__ == '__main__':
    main()
