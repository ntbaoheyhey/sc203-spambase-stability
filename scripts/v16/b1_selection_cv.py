"""Prospective source-CV arithmetic over cached scores, without audio or Optuna.

Synthetic fixtures are the only permitted execution until the real-data gates pass.
All route fits and normalization denominators use the fitting sources exclusively.
"""
import copy
import math
import numpy as np
from b1_transfer import ensure_realdata_gates
from target_guard import ATTRIBUTES, DENOMINATOR_FLOOR

BRANCHES = ('X', 'S', 'B1-0', 'B1-C')


def validate_manifest(rows, scope, step0=None, parity=None):
    if scope not in ('synthetic', 'official_val'):
        raise ValueError('Selection requires official validation or synthetic fixtures')
    if scope == 'official_val':
        from b1_authorized_protocol import require_execution_gates
        require_execution_gates()
    expected_split = 'val' if scope == 'official_val' else 'synthetic'
    if not rows or any(r.get('official_split') != expected_split for r in rows):
        raise ValueError('Every row must explicitly match its declared split')
    ids = [r.get('sample_id') for r in rows]
    if any(not isinstance(s, str) or not s for s in ids) or len(ids) != len(set(ids)):
        raise ValueError('Unique nonempty string sample IDs required')
    for row in rows:
        if not isinstance(row.get('source_id'), str) or not row['source_id']:
            raise ValueError('Nonempty string source ID required')
        attrs = row.get('attributes')
        if not isinstance(attrs, list) or not attrs or len(attrs) != len(set(attrs)) or not set(attrs) <= set(ATTRIBUTES):
            raise ValueError('Unique known target labels required')


def validate_scores(rows, table):
    if set(table) != set(BRANCHES):
        raise ValueError('X, S and both prospective transfers required')
    ids = {r['sample_id'] for r in rows}
    for values in table.values():
        if set(values) != ids:
            raise ValueError('Score table must exactly cover the scoped manifest')
        for row in rows:
            value = values[row['sample_id']]
            if set(value) != {'ssim', 'pq', 'kl', 'errors'}:
                raise ValueError('Expected three scalar metrics and target attribute errors')
            if any(isinstance(value[k], bool) or not isinstance(value[k], (int, float)) or not math.isfinite(value[k])
                   for k in ('ssim', 'pq', 'kl')):
                raise ValueError('Finite scalar scores required')
            if set(value['errors']) != set(row['attributes']):
                raise ValueError('Attribute errors must match target labels exactly')
            if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v < 0
                   for v in value['errors'].values()):
                raise ValueError('Finite nonnegative attribute errors required')


def normalizers(rows, table):
    """Fitting rows only. An absent or zero input error stays unresolved."""
    return {a: float(np.mean([table['X'][r['sample_id']]['errors'][a]
                             for r in rows if a in r['attributes']]))
            for a in ATTRIBUTES if any(a in r['attributes'] for r in rows)}


def fit_routes(rows, table, *, include_clip):
    routes, details = {}, {}
    denominators = normalizers(rows, table)
    for attr in ATTRIBUTES:
        selected = [r for r in rows if r['attributes'] == [attr]]
        if len(selected) < 10 or len({r['source_id'] for r in selected}) < 5:
            routes[attr] = 'S'
            details[attr] = dict(status='INSUFFICIENT_FITTING_SUPPORT', n=len(selected),
                                sources=len({r['source_id'] for r in selected}))
            continue
        candidates = []
        for branch in ('S', 'B1-0', 'B1-C'):
            predictions = [prediction(r, table, branch, denominators, fold=None) for r in selected]
            summary = summarize_predictions(predictions, include_clip=include_clip)
            candidates.append(dict(branch=branch, **summary))
        feasible = [c for c in candidates if c['feasible']]
        # max is stable: exact ties retain S, then B1-0, then B1-C.
        winner = max(feasible, key=lambda c: c['ssim'])['branch'] if feasible else 'S'
        routes[attr] = winner
        details[attr] = dict(status='FIT' if feasible else 'NO_FEASIBLE_ROUTE',
                             candidates=candidates, chosen=winner)
    return dict(routes=routes, denominators=denominators,
                fitting_sources=sorted({r['source_id'] for r in rows}), details=details)


def prediction(row, table, branch, denominators, fold):
    sid = row['sample_id']
    return dict(sample_id=sid, source_id=row['source_id'], attributes=list(row['attributes']),
        branch=branch, fold=fold, candidate=copy.deepcopy(table[branch][sid]),
        baseline=copy.deepcopy(table['S'][sid]), input_errors=dict(table['X'][sid]['errors']),
        fitting_denominators=dict(denominators))


def predict_partition(fitting, held_out, table, config, *, include_clip, fold):
    config.validate()
    fit_ids, held_ids = ({r['source_id'] for r in group} for group in (fitting, held_out))
    if not fitting or not held_out or fit_ids & held_ids:
        raise ValueError('Nonempty source-disjoint fitting and held-out partitions required')
    fit = (fit_routes(fitting, table, include_clip=include_clip) if config.transfer == 'route'
           else dict(routes={}, denominators=normalizers(fitting, table),
                     fitting_sources=sorted(fit_ids)))
    predictions = []
    for row in held_out:
        if config.alpha == 0:
            branch = 'S'
        elif config.transfer != 'route':
            branch = config.transfer
        else:
            attrs = row['attributes']
            branch = fit['routes'].get(attrs[0], 'S') if len(attrs) == 1 else 'S'
        predictions.append(prediction(row, table, branch, fit['denominators'], fold))
    return dict(fit=fit, predictions=predictions,
                held_out_sources=sorted(held_ids), summary=summarize_predictions(predictions, include_clip=include_clip))


def crossfit_guard(predictions, *, include_clip):
    """Average normalized signed deltas, THEN take the positive part per attribute.

    Each held-out sample uses its own fold's training-only normalizer. No fold
    that lacks support is silently dropped. Sample counts weight pooled folds.
    """
    if not isinstance(include_clip, bool):
        raise TypeError('Explicit canonical clipping decision required')
    records = []
    for attr in ATTRIBUTES:
        selected = [r for r in predictions if attr in r['attributes']]
        unresolved = [r['sample_id'] for r in selected if
            r['fitting_denominators'].get(attr) is None or
            not math.isfinite(r['fitting_denominators'][attr]) or
            r['fitting_denominators'][attr] <= DENOMINATOR_FLOOR]
        score = (max(0., float(np.mean([(r['candidate']['errors'][attr]-r['baseline']['errors'][attr])/
                                       r['fitting_denominators'][attr] for r in selected])))
                 if selected and not unresolved else None)
        records.append(dict(attribute=attr, n=len(selected),
            sources=len({r['source_id'] for r in selected}), included=attr != 'clip' or include_clip,
            eligible=len(selected) >= 10 and len({r['source_id'] for r in selected}) >= 5,
            normalized_deterioration=score, unresolved_samples=unresolved))
    present = [r for r in records if r['n'] and r['included']]
    unresolved = [r['attribute'] for r in present if r['normalized_deterioration'] is None]
    mean = float(np.mean([r['normalized_deterioration'] for r in present])) if present and not unresolved else None
    failed = [r['attribute'] for r in present if r['eligible'] and r['normalized_deterioration'] is not None
              and r['normalized_deterioration'] > .05]
    return dict(status='UNRESOLVED' if mean is None else 'PASS_ON_OBSERVED_ATTRIBUTES'
                if mean <= .02 and not failed else 'FAIL',
        average_normalized_deterioration=mean, unresolved_attributes=unresolved,
        failed_represented_attributes=failed, attributes=records,
        absent_attributes=[r['attribute'] for r in records if r['included'] and not r['n']],
        denominator_scope='per_held_out_sample_fitting_partition_only',
        aggregation='sample-weighted signed normalized delta; positive part after attribute mean')


def summarize_predictions(predictions, *, include_clip):
    if not predictions or len({r['sample_id'] for r in predictions}) != len(predictions):
        raise ValueError('Nonempty unique held-out predictions required')
    ssim, pq, kl = [float(np.mean([p['candidate'][k] for p in predictions])) for k in ('ssim', 'pq', 'kl')]
    s_ssim, s_pq, s_kl = [float(np.mean([p['baseline'][k] for p in predictions])) for k in ('ssim', 'pq', 'kl')]
    guard = crossfit_guard(predictions, include_clip=include_clip)
    values = [ssim, pq, kl, s_ssim, s_pq, s_kl]
    if not all(math.isfinite(v) for v in values):
        raise ValueError('Nonfinite aggregate score')
    return dict(samples=len(predictions), sources=len({r['source_id'] for r in predictions}),
        ssim=ssim, delta_ssim=ssim-s_ssim, pq=pq, delta_pq=pq-s_pq, kl=kl, baseline_kl=s_kl,
        constraints=dict(pq=-.10-(pq-s_pq), kl=kl-1.05*s_kl), guard=guard,
        feasible=bool(pq-s_pq >= -.10 and kl <= 1.05*s_kl and guard['status'] == 'PASS_ON_OBSERVED_ATTRIBUTES'))


def evaluate_inner_cv(rows, table, config, partitions, *, scope, include_clip, step0=None, parity=None):
    validate_manifest(rows, scope, step0, parity)
    validate_scores(rows, table)
    all_sources = {r['source_id'] for r in rows}
    seen = set(); results = []
    for number, partition in enumerate(partitions):
        fitting, held = map(set, (partition['fitting_sources'], partition['held_out_sources']))
        if fitting & held or fitting | held != all_sources or seen & held:
            raise ValueError('Inner folds must be a disjoint complete source partition')
        seen |= held
        results.append(predict_partition([r for r in rows if r['source_id'] in fitting],
            [r for r in rows if r['source_id'] in held], table, config,
            include_clip=include_clip, fold=number))
    if seen != all_sources or len(partitions) not in (4, 5):
        raise ValueError('Exactly four inner folds or five final-fit folds required')
    predictions = [p for result in results for p in result['predictions']]
    return dict(folds=results, summary=summarize_predictions(predictions, include_clip=include_clip),
                fitting_only=True, selected_configuration=None)
