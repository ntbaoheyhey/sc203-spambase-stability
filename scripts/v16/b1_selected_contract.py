# Selected-analysis adapter; fixed campaign sources remain immutable.
"""Strict, complete scalar analysis contract; real data remains gate-protected."""
import math
from collections import Counter
from b1_statistics import paired_summary, holm_adjust
from b1_transfer import ensure_realdata_gates
from target_guard import ATTRIBUTES

METHODS = ('B1-selected',)
COMPARATORS = ('sonicmaster', 'input', 'blend_0p5', 'vrg_residual_1')
BRANCHES = ('input', 'vae', 'sonicmaster', 'blend_0p5', 'blend_alpha_0p1',
            'vrg_residual_0p25', 'vrg_residual_1', 'B1-0', 'B1-C', *METHODS)
SCALARS = ('ssim', 'pq', 'kl_x1000', 'mr_stft', 'lsd')
METRICS = (*SCALARS, *ATTRIBUTES, 'fad_clap')
GROUPS = ('All', 'Single', 'Double', 'Triple', *('attribute:' + a for a in ATTRIBUTES))
ORACLE_ORDER = ('input', 'sonicmaster', 'B1-0', 'B1-C')


def planned_family():
    return [(group, metric, method, comparator)
            for group in GROUPS for metric in METRICS
            for method in METHODS for comparator in COMPARATORS]


def key(contrast):
    return '|'.join(contrast)


def validate_manifest(manifest, scope):
    if scope not in ('synthetic', 'official_test'):
        raise ValueError('This fixed-test analysis is not a selection runner')
    if not manifest:
        raise ValueError('Empty manifest')
    if any(r.get('sample_id') is None for r in manifest):
        raise ValueError('Sample identity required')
    ids = [str(r['sample_id']) for r in manifest]
    if any(not sid for sid in ids) or len(set(ids)) != len(ids):
        raise ValueError('Unique nonempty sample IDs required')
    for row in manifest:
        if row.get('source_id') is None or not str(row['source_id']):
            raise ValueError('Source identity required')
        if row.get('scope') != scope:
            raise ValueError('Every row must declare the requested dataset scope')
        if row['group'] not in ('Single', 'Double', 'Triple'):
            raise ValueError('Unknown registered degradation group')
        attrs = row['attributes']
        if not attrs or len(set(attrs)) != len(attrs) or not set(attrs) <= set(ATTRIBUTES):
            raise ValueError('Invalid target attribute set')


def required_keys(manifest):
    return {(str(r['sample_id']), branch, metric) for r in manifest
            for branch in BRANCHES for metric in (*SCALARS, *r['attributes'])}


def index_scores(manifest, scores):
    table = {}
    for r in scores:
        k = (str(r['sample_id']), r['branch'], r['metric'])
        if k in table:
            raise ValueError('Duplicate metric row: ' + str(k))
        if isinstance(r['value'], bool) or not math.isfinite(float(r['value'])):
            raise ValueError('Every metric must be finite; do not silently drop a sample')
        table[k] = float(r['value'])
    required = required_keys(manifest)
    if set(table) != required:
        missing, extra = required-set(table), set(table)-required
        raise ValueError(f'Incomplete/extra metric table: {len(missing)} missing, {len(extra)} extra')
    return table


def members(manifest, group, metric):
    rows = manifest if group == 'All' else [r for r in manifest if
        (group.startswith('attribute:') and group.split(':', 1)[1] in r['attributes']) or r['group'] == group]
    return rows if metric in SCALARS or metric == 'fad_clap' else [r for r in rows if metric in r['attributes']]


def analyze(manifest, scores, *, scope, step0=None, parity=None):
    validate_manifest(manifest, scope)
    if scope != 'synthetic':
        from b1_authorized_protocol import require_execution_gates
        require_execution_gates()
    table = index_scores(manifest, scores)
    contrasts, pvalues = [], {}
    for contrast in planned_family():
        group, metric, method, comparator = contrast
        rows = members(manifest, group, metric)
        item = dict(contrast_id=key(contrast), group=group, metric=metric, method=method,
                    comparator=comparator, n_samples=len(rows),
                    n_sources=len({str(r['source_id']) for r in rows}))
        if metric == 'fad_clap':
            item.update(status='AGGREGATE_ESTIMATOR_REQUIRED', one_sided_p=None)
        elif not rows:
            item.update(status='NO_REGISTERED_SAMPLES', one_sided_p=None)
        else:
            ids = [str(r['sample_id']) for r in rows]
            item.update(paired_summary(ids, [str(r['source_id']) for r in rows],
                [table[sid, method, metric] for sid in ids],
                [table[sid, comparator, metric] for sid in ids], metric in ('ssim', 'pq')))
            item['status'] = 'COMPUTED'
        pvalues[item['contrast_id']] = item['one_sided_p']
        contrasts.append(item)
    adjustment = holm_adjust(pvalues)
    for item in contrasts:
        item['holm'] = adjustment[item['contrast_id']]
    oracle = []
    for row in manifest:
        sid = str(row['sample_id'])
        winner = max(ORACLE_ORDER, key=lambda branch: table[sid, branch, 'ssim'])
        oracle.append(dict(sample_id=sid, source_id=row['source_id'], branch=winner,
            ssim=table[sid, winner, 'ssim'], label='upper bound, not a method',
            metrics={m:table[sid, winner, m] for m in (*SCALARS, *row['attributes'])}))
    means = []
    for group in GROUPS:
        for metric in METRICS:
            rows = members(manifest, group, metric)
            for branch in (*BRANCHES, 'oracle_upper_bound'):
                values = [] if metric == 'fad_clap' else [
                    (next(x for x in oracle if x['sample_id']==str(r['sample_id']))['metrics'][metric]
                     if branch=='oracle_upper_bound' else table[str(r['sample_id']), branch, metric]) for r in rows]
                means.append(dict(group=group, metric=metric, branch=branch,
                    n_samples=len(rows), n_sources=len({str(r['source_id']) for r in rows}),
                    mean=math.fsum(values)/len(values) if values else None,
                    status='AGGREGATE_ESTIMATOR_REQUIRED' if metric=='fad_clap' else 'COMPUTED' if values else 'NO_REGISTERED_SAMPLES'))
    return dict(scope=scope, samples=len(manifest), sources=len({str(r['source_id']) for r in manifest}),
        family_size=len(contrasts), contrasts=contrasts, means=means, oracle=oracle,
        oracle_choice_counts=dict(Counter(r['branch'] for r in oracle)),
        missing_metric_rows=0, aggregate_estimators_complete=False,
        success_criteria_evaluated=False,
        limitation='Scalar analysis only. FAD source bootstrap, aggregate contrasts and target-guard reporting remain separate requirements; no full method verdict is emitted.')
