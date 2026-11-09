"""Validate completed selection and resolve its frozen route, without scoring."""
import copy
import math
from b1_selection_transform import SelectionConfig
from target_guard import ATTRIBUTES


def validate_final(summary, counts, rows):
    if summary.get('scope') != 'official_val' or summary.get('counts') != counts:
        raise ValueError('Final result must match the official validation journal')
    if (counts['allocated'] != 150 or counts['pending'] != 0 or
            counts['per_fold'] != [30]*5 or counts['complete']+counts['failed'] != 150):
        raise ValueError('All 150 original slots must be resolved before freezing')
    if (len(rows) != 72 or len({r['sample_id'] for r in rows}) != 72 or
            len({r['source_id'] for r in rows}) != 64 or
            any(r['official_split'] != 'val' for r in rows)):
        raise ValueError('Exact validation72 source manifest required')
    if summary.get('new_optuna_suggestions') != 0 or summary.get('frozen_selection_created') is not False:
        raise ValueError('Final comparison may not introduce suggestions or a prior freeze')
    if summary.get('status') == 'NO_NONTRIVIAL_SELECTION':
        if any(summary.get(k) is not None for k in ('chosen_config','validation_summary','final_fitting')):
            raise ValueError('No-selection result cannot contain a chosen method')
        return None
    if summary.get('status') != 'VALIDATION_SELECTION_PENDING_FREEZE':
        raise ValueError('Completed final comparison required')
    config = SelectionConfig(**summary['chosen_config'])
    config.validate()
    evaluated = summary['validation_summary']
    if (not evaluated['feasible'] or not math.isfinite(evaluated['delta_ssim']) or
            evaluated['delta_ssim'] <= 0 or config.alpha <= 0):
        raise ValueError('A feasible nontrivial validation improvement is required')
    fitting = summary['final_fitting']
    if fitting['fitting_sources'] != sorted({r['source_id'] for r in rows}):
        raise ValueError('Final fitting sources differ from official validation')
    labels = {a for r in rows for a in r['attributes']}
    denominators = fitting['denominators']
    if set(denominators) != labels or any(type(v) not in (int,float) or
            not math.isfinite(v) or v <= 1e-6 for v in denominators.values()):
        raise ValueError('Every observed validation attribute needs a valid fitting normalizer')
    routes = fitting['routes']
    if config.transfer == 'route':
        if set(routes) != set(ATTRIBUTES) or any(v not in ('S','B1-0','B1-C') for v in routes.values()):
            raise ValueError('Full known-label route table required')
        if all(v == 'S' for v in routes.values()):
            raise ValueError('All-S route is not a nontrivial selection')
    elif routes:
        raise ValueError('A non-route configuration cannot contain fitted routes')
    return dict(config=copy.deepcopy(summary['chosen_config']),routes=copy.deepcopy(routes),
        denominators=copy.deepcopy(denominators),selection_sources=list(fitting['fitting_sources']))


def selected_branch(config, routes, attributes):
    """Only labels affect routing; no clean features, scores or source identity."""
    config.validate()
    if config.alpha == 0:
        return 'S'
    if config.transfer != 'route':
        if routes:
            raise ValueError('Unexpected routing table')
        return config.transfer
    return routes.get(attributes[0], 'S') if len(attributes) == 1 else 'S'
