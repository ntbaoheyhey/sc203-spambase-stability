# Selected-analysis adapter; fixed campaign sources remain immutable.
"""Join scalar, distribution and guard analyses by explicit sample identity.

This module does not read audio, select a method, or declare a scientific win.
Real-data use still requires the original locked gates. Embeddings must come
from one verified encoder recipe; the caller owns that provenance audit.
"""
import numpy as np
from b1_selected_contract import (
    analyze, validate_manifest, index_scores, members, BRANCHES, GROUPS,
    METHODS, COMPARATORS,
)
from b1_transfer import ensure_realdata_gates
from b1_selected_aggregates import fad_contrasts, guard_contrasts
from target_guard import target_guard


def join_embeddings(manifest, records):
    """Never trust positional association of audio/CLAP vectors."""
    ids = [str(r['sample_id']) for r in manifest]
    sources = {str(r['sample_id']): str(r['source_id']) for r in manifest}
    table = {}
    width = None
    for row in records:
        if row.get('sample_id') is None or row.get('source_id') is None:
            raise ValueError('Embedding sample/source identity required')
        sid = str(row['sample_id'])
        if sid not in sources or str(row['source_id']) != sources[sid]:
            raise ValueError('Embedding sample/source identity mismatch')
        key = (sid, row['branch'])
        if key in table:
            raise ValueError('Duplicate embedding record')
        vector = np.asarray(row['embedding'], dtype=np.float64)
        if vector.ndim != 1 or len(vector) < 2 or not np.isfinite(vector).all():
            raise ValueError('Finite nontrivial embedding vector required')
        width = len(vector) if width is None else width
        if len(vector) != width:
            raise ValueError('Inconsistent embedding dimensions')
        table[key] = vector
    expected = {(sid, b) for sid in ids for b in (*BRANCHES, 'clean')}
    if set(table) != expected:
        raise ValueError('Every sample needs all registered branches and clean')
    return {b: np.stack([table[sid, b] for sid in ids]) for b in (*BRANCHES, 'clean')}


def complete_analysis(manifest, scores, embedding_records, frechet, *, scope,
                      include_clip, frozen_denominators, step0=None, parity=None, checkpoint=None,
                      aggregate_cache=None, aggregate_precompute=None):
    if not isinstance(frozen_denominators, dict):
        raise ValueError('Explicit frozen validation denominators required')
    validate_manifest(manifest, scope)
    if scope == 'official_test' and (len(manifest) != 1400 or len({r['source_id'] for r in manifest}) != 200):
        raise ValueError('Complete original 1400-sample/200-source test cohort required')
    if scope != 'synthetic':
        from b1_authorized_protocol import require_execution_gates
        require_execution_gates()
    if aggregate_cache is not None and aggregate_cache.scope != scope:
        raise ValueError('Aggregate cache scope differs from input scope')
    if aggregate_cache is not None:
        aggregate_cache.verify_analysis(manifest, scores, embedding_records,
                                        include_clip=include_clip, frozen_denominators=frozen_denominators)
    table = index_scores(manifest, scores)
    arrays = join_embeddings(manifest, embedding_records)
    report = analyze(manifest, scores, scope=scope, step0=step0, parity=parity)
    index = {str(row['sample_id']): i for i, row in enumerate(manifest)}
    oracle_choice = {row['sample_id']: row['branch'] for row in report['oracle']}
    arrays['oracle_upper_bound'] = np.stack([
        arrays[oracle_choice[str(row['sample_id'])]][i] for i, row in enumerate(manifest)])
    # Overlapping registered groups may have exactly the same membership.
    # Cache mathematical work only, while retaining every group in the report.
    cache = {}
    if aggregate_precompute is not None:
        cache = aggregate_precompute(manifest, table, arrays, frechet=frechet,
            include_clip=include_clip, frozen_denominators=frozen_denominators,
            checkpoint=checkpoint, cache=aggregate_cache)
    fad_groups, guard_groups = [], []
    for group in GROUPS:
        if checkpoint is not None:
            checkpoint()
        rows = members(manifest, group, 'fad_clap')
        key = tuple(str(row['sample_id']) for row in rows)
        if key not in cache:
            if not rows:
                cache[key] = None
            else:
                def calculate_group():
                    ix = [index[sid] for sid in key]
                    subset = {b: a[ix] for b, a in arrays.items()}
                    selected = {b: subset[b] for b in set(METHODS + COMPARATORS)}
                    fad = fad_contrasts(rows, selected, subset['clean'], frechet)
                    values = {b: (float(frechet(subset[b], subset['clean']))
                                  if len(rows) >= 2 else None)
                              for b in (*BRANCHES, 'oracle_upper_bound')}
                    if any(v is not None and not np.isfinite(v) for v in values.values()):
                        raise ValueError('Nonfinite group FAD')
                    errors = {b: {sid: {a: table[sid, b, a] for a in row['attributes']}
                                  for sid, row in zip(key, rows)} for b in BRANCHES}
                    guards = {b: target_guard(rows, errors['input'], errors['sonicmaster'], errors[b],
                                              include_clip=include_clip, frozen_denominators=frozen_denominators,
                                              denominator_scope='frozen_official_val') for b in BRANCHES}
                    contrasts = guard_contrasts(rows, {b: errors[b] for b in selected},
                                               include_clip=include_clip, frozen_denominators=frozen_denominators)
                    # Retain only fields consumed by the report: raw NumPy
                    # draw arrays/tuple-key maps need not enter a JSON cache.
                    return ({k:fad[k] for k in ('contrasts','limitation')}, values, guards,
                        {k:contrasts[k] for k in ('contrasts','limitation',
                            'draws_missing_original_attribute_support')})
                cache[key] = (calculate_group() if aggregate_cache is None else
                    aggregate_cache.get_or_compute(key,calculate_group))
        n_sources = len({str(r['source_id']) for r in rows})
        common = dict(group=group, n_samples=len(rows), n_sources=n_sources)
        if cache[key] is None:
            fad_groups.append(dict(**common, status='NO_REGISTERED_SAMPLES', branches={}, contrasts=[]))
            guard_groups.append(dict(**common, status='NO_REGISTERED_SAMPLES', branches={}, contrasts=[]))
            continue
        fad, values, guards, contrasts = cache[key]
        fad_groups.append(dict(**common, status='COMPUTED', branches=values,
            contrasts=fad['contrasts'], limitation=fad['limitation']))
        guard_groups.append(dict(**common, status='COMPUTED', branches=guards,
            contrasts=contrasts['contrasts'], limitation=contrasts['limitation'],
            draws_missing_attribute_support=contrasts['draws_missing_original_attribute_support']))
        for item in report['contrasts']:
            if item['group'] == group and item['metric'] == 'fad_clap':
                match = next(c for c in fad['contrasts'] if
                             c['method'] == item['method'] and c['comparator'] == item['comparator'])
                # Keep scalar schema stable, with explicit descriptive FAD fields.
                item.update(status=match['status'], aggregate=match,
                            delta_method_minus_comparator=match['point'],
                            ci_low=match['ci_low'], ci_high=match['ci_high'])
        for item in report['means']:
            if item['group'] == group and item['metric'] == 'fad_clap':
                item.update(mean=values[item['branch']],
                    status='COMPUTED' if len(rows) >= 2 else 'INSUFFICIENT_SAMPLES')
    for item in report['contrasts']:
        if item['metric'] == 'fad_clap' and not item['n_samples']:
            item['status'] = 'NO_REGISTERED_SAMPLES'
    for item in report['means']:
        if item['metric'] == 'fad_clap' and not item['n_samples']:
            item['status'] = 'NO_REGISTERED_SAMPLES'
    report.update(frozen_denominators=dict(frozen_denominators), fixed_holm_family_modified=False, fad_groups=fad_groups, guard_groups=guard_groups,
        aggregate_estimators_complete=True, success_criteria_evaluated=False,
        unique_aggregate_cohorts=len(cache),
        limitation='Complete descriptive tables, with unresolved or absent cells retained. '
        'FAD and guard bootstrap intervals are not simultaneous or bias-corrected. '
        'FAD has no inferential p-value; all 2300 selected Holm slots remain reserved. '
        'This report does not declare that any method meets the seven success criteria.')
    return report
