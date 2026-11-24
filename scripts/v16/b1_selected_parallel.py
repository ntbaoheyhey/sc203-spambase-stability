"""Parallel independent groups using the unchanged registered bootstrap algebra.

Only the parent writes durable group receipts. This module never loads audio,
invokes a learned evaluator, changes draws or selects a configuration.
"""
from concurrent.futures import ProcessPoolExecutor, wait, FIRST_COMPLETED
import multiprocessing
from common import artifact, stop

WORKERS = 4
THREADS_PER_WORKER = 2
NUMERICAL_SOURCES = ('b1_selected_parallel', 'b1_selected_statistics',
    'b1_selected_aggregates', 'b1_selected_contract', 'target_guard',
    'baseline_analysis', 'common')


def calculate_group(payload):
    """Same order and operations as complete_analysis.calculate_group."""
    from threadpoolctl import threadpool_limits
    import numpy as np
    from b1_selected_aggregates import fad_contrasts, guard_contrasts
    from b1_selected_contract import BRANCHES, METHODS, COMPARATORS
    from target_guard import target_guard
    from baseline_analysis import frechet
    stop()
    pins = payload['sources']
    if any(artifact(p['path']) != p for p in pins):
        raise RuntimeError('Statistical worker implementation changed')
    rows, subset, errors = payload['rows'], payload['arrays'], payload['errors']
    include_clip = payload['include_clip']
    denominators = payload['frozen_denominators']
    def checked_fad(a, b):
        stop()
        return frechet(a, b)
    with threadpool_limits(limits=THREADS_PER_WORKER):
        selected = {b: subset[b] for b in set(METHODS + COMPARATORS)}
        fad = fad_contrasts(rows, selected, subset['clean'], checked_fad)
        values = {b: (float(checked_fad(subset[b], subset['clean']))
                      if len(rows) >= 2 else None)
                  for b in (*BRANCHES, 'oracle_upper_bound')}
        if any(v is not None and not np.isfinite(v) for v in values.values()):
            raise ValueError('Nonfinite group FAD')
        guards = {b: target_guard(rows, errors['input'], errors['sonicmaster'], errors[b],
                                 include_clip=include_clip, frozen_denominators=denominators,
                                 denominator_scope='frozen_official_val') for b in BRANCHES}
        contrasts = guard_contrasts(rows, {b: errors[b] for b in selected},
                                   include_clip=include_clip, frozen_denominators=denominators)
        result = ({k: fad[k] for k in ('contrasts', 'limitation')}, values, guards,
                  {k: contrasts[k] for k in ('contrasts', 'limitation',
                      'draws_missing_original_attribute_support')})
    stop()
    if any(artifact(p['path']) != p for p in pins):
        raise RuntimeError('Statistical worker source changed during computation')
    return result


def precompute(manifest, table, arrays, *, frechet, include_clip, frozen_denominators, checkpoint, cache, workers=WORKERS):
    from b1_selected_contract import GROUPS, BRANCHES, members
    from b1_collected_evidence import digest
    from baseline_analysis import frechet as canonical_frechet
    if frechet is not canonical_frechet:
        raise ValueError('Parallel groups require the pinned canonical FAD function')
    if type(workers) is not int or not 1 <= workers <= WORKERS:
        raise ValueError('One to four statistical workers required')
    if not isinstance(include_clip, bool):
        raise ValueError('Explicit clipping policy required')
    if not isinstance(frozen_denominators, dict):
        raise ValueError('Explicit frozen validation denominators required')
    stop()
    pins = [artifact('scripts/v16/' + n + '.py') for n in NUMERICAL_SOURCES]
    index = {str(r['sample_id']): i for i, r in enumerate(manifest)}
    result = {}; pending = []
    def unchanged():
        stop()
        if any(artifact(p['path']) != p for p in pins):
            raise RuntimeError('Parallel statistical implementation changed')
        if checkpoint is not None: checkpoint()
    def missing():
        raise RuntimeError('Completed aggregate disappeared before cache verification')
    for group in GROUPS:
        rows = members(manifest, group, 'fad_clap')
        key = tuple(str(r['sample_id']) for r in rows)
        if key in result or any(k == key for k, _ in pending): continue
        if not rows:
            result[key] = None
            continue
        if cache is not None:
            # The parent owns GroupCache's exclusive writer lock. The existing
            # API verifies result hashes, seals, request and all bound sources.
            request = dict(binding_sha256=digest(cache.binding), sample_ids=list(key))
            folder = cache.directory / digest(request)
            if (folder / 'result.json').exists() or (folder / 'complete.json').exists():
                result[key] = cache.get_or_compute(key, missing)
                continue
        ix = [index[sid] for sid in key]
        subset = {b: a[ix] for b, a in arrays.items()}
        errors = {b: {sid: {a: table[sid, b, a] for a in row['attributes']}
                      for sid, row in zip(key, rows)} for b in BRANCHES}
        pending.append((key, dict(rows=rows, arrays=subset, errors=errors,
            include_clip=include_clip, frozen_denominators=dict(frozen_denominators), sources=pins)))
    unchanged()
    if not pending: return result
    # Spawn avoids inheriting the parent's numeric-library thread pools and
    # GroupCache lock handles. Each child uses the same two-thread algebra.
    with ProcessPoolExecutor(max_workers=workers,
                             mp_context=multiprocessing.get_context('spawn')) as executor:
        iterator = iter(pending)
        futures = {}
        def submit_next():
            item = next(iterator, None)
            if item is None: return
            key, payload = item
            futures[executor.submit(calculate_group, payload)] = key
        for _ in range(min(workers, len(pending))): submit_next()
        try:
            while futures:
                stop()
                finished, _ = wait(futures, timeout=1, return_when=FIRST_COMPLETED)
                if not finished: continue
                unchanged()
                for future in finished:
                    key = futures.pop(future)
                    value = future.result()
                    result[key] = (value if cache is None else
                        cache.get_or_compute(key, lambda value=value: value))
                    submit_next()
        except BaseException:
            for future in futures: future.cancel()
            raise
    unchanged()
    return result
