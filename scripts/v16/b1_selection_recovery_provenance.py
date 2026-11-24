"""Bind any diagnosed final-selection continuation into the future test freeze.

This module never imports a scorer, changes a trial, or repeats a metric.
It is used only after the real validation result has been completed.
"""
from pathlib import Path


def validate_recovery(summary, selection_pin, importance_pin, intent, result):
    parameters = intent['parameters']
    if (parameters.get('new_trials') != 0 or
            parameters.get('maximum_total_trials') != 150 or
            parameters.get('original_failed_slots') != [0, 4] or
            parameters.get('only_final_candidate_availability_changed') is not True or
            parameters.get('new_gpu_hours') != 0):
        raise RuntimeError('Unexpected final-selection continuation scope')
    outcome = result['result']
    if (outcome.get('status') != 'SELECTION_COMPLETE_PENDING_RETENTION_AND_FREEZE' or
            outcome.get('counts') != summary['counts'] or
            outcome.get('new_allocations') != 0 or
            outcome.get('final') != selection_pin or
            outcome.get('importance') != importance_pin or
            outcome.get('frozen_selection_created') is not False or
            outcome.get('selected_test_scored') is not False or
            outcome.get('new_gpu_hours') != 0):
        raise RuntimeError('Completed continuation must bind this exact selection and importance')
    snapshot = intent['snapshot']
    if (snapshot['states'].get('FAIL', 0) != summary['counts']['failed'] or
            snapshot['states'].get('COMPLETE', 0) != summary['counts']['complete'] or
            snapshot['states'].get('INTENT', 0) != 0 or
            len(snapshot['outer']) != 5 or len(snapshot['diagnosed_intents']) != 2):
        raise RuntimeError('Original completed study or lost-call history differs')
    pins = [snapshot[k] for k in ('binding', 'journal', 'failure')]
    pins += snapshot['outer'] + snapshot['diagnosed_intents']
    pins += intent['sources'] + intent['diagnosis_pins'] + [intent['controls']]
    unique = {}
    for pin in pins:
        path = pin['path']
        if Path(path).is_absolute() or '..' in Path(path).parts:
            raise RuntimeError('Portable continuation evidence required')
        if path in unique and unique[path] != pin:
            raise RuntimeError('Conflicting continuation evidence')
        unique[path] = pin
    return [unique[path] for path in sorted(unique)]


def recovery_provenance(summary, selection_pin, importance_pin):
    from common import OUT, artifact, read
    from b1_official_plan import committed_json

    root = OUT / 'validation-final-availability-continuation'
    if not root.exists():
        # Do not let loss of the continuation directory erase its provenance.
        study = OUT / 'local-only/b1-official-validation/study'
        for candidate in study.glob('final-*.json'):
            if read(candidate).get('reason', '').startswith('KNOWN_AMBIGUOUS_METRIC_NOT_REPEATED;'):
                raise RuntimeError('Known lost-call selection requires committed continuation evidence')
        return None
    intent, intent_pin = committed_json(root / 'intent.json')
    result, result_pin = committed_json(root / 'result.json')
    pins = validate_recovery(summary, selection_pin, importance_pin, intent, result)
    if any(artifact(pin['path']) != pin for pin in pins):
        raise RuntimeError('Final-selection continuation evidence changed')
    for pin in intent['snapshot']['diagnosed_intents']:
        parent = Path(pin['path']).parent
        if (parent / 'result.json').exists() or (parent / 'complete.json').exists():
            raise RuntimeError('A preserved lost call changed after the diagnosed continuation')
    return dict(kind='known_lost_metric_availability', original_failed_slots=[0, 4],
        unavailable_configurations=summary['unavailable'],
        pins=[intent_pin, result_pin, *pins], new_trials=0, repeated_lost_calls=0)
