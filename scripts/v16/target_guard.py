"""Target-edit preservation guard, independent of rendering and selection.

Mean errors use the same target-labelled samples for X, S and the candidate.
Positive-part is applied AFTER the per-attribute mean, as in the VRG protocol.
"""
import math
import numpy as np

ATTRIBUTES = ('clarity', 'boom', 'airy', 'bright', 'dark', 'mud', 'warm',
              'vocal', 'mic', 'xband', 'comp', 'punch', 'small', 'big',
              'mix', 'real', 'volume', 'stereo', 'clip')
DENOMINATOR_FLOOR = 1e-6


def target_guard(samples, input_errors, baseline_errors, candidate_errors,
                 *, include_clip, frozen_denominators=None,
                 denominator_scope='same_cohort_descriptive'):
    if not isinstance(include_clip, bool):
        raise TypeError('Explicit clipping inclusion decision required')
    if not samples:
        raise ValueError('A nonempty manifest is required')
    ids = [str(r['sample_id']) for r in samples]
    if len(ids) != len(set(ids)) or any(not s for s in ids):
        raise ValueError('Unique sample identities are required')
    for table in [input_errors, baseline_errors, candidate_errors]:
        if set(table) != set(ids):
            raise ValueError('All three branches must match the full manifest')
    for sample in samples:
        sid = str(sample['sample_id'])
        if sample.get('source_id') is None or str(sample['source_id']) == '':
            raise ValueError('Source identity required')
        attrs = sample['attributes']
        if not attrs or len(attrs) != len(set(attrs)) or not set(attrs) <= set(ATTRIBUTES):
            raise ValueError('Invalid or duplicated target attributes')
        for table in [input_errors, baseline_errors, candidate_errors]:
            if set(table[sid]) != set(attrs):
                raise ValueError('Missing or additional per-sample target attribute')
            if any(isinstance(v, bool) or not math.isfinite(float(v)) or float(v) < 0
                   for v in table[sid].values()):
                raise ValueError('Finite nonnegative attribute errors required')
    if frozen_denominators is not None:
        if denominator_scope != 'frozen_official_val':
            raise ValueError('Frozen denominators must be labelled official-val')
        if not set(frozen_denominators) <= set(ATTRIBUTES):
            raise ValueError('Unknown denominator attribute')
        if any(not math.isfinite(float(v)) or float(v) < 0 for v in frozen_denominators.values()):
            raise ValueError('Invalid frozen normalization denominator')
    elif denominator_scope != 'same_cohort_descriptive':
        raise ValueError('Missing frozen validation denominators')

    records = []
    for attr in ATTRIBUTES:
        selected = [r for r in samples if attr in r['attributes']]
        row = dict(attribute=attr, n=len(selected), sources=len({str(r['source_id']) for r in selected}),
                   eligible=False, included=attr != 'clip' or include_clip,
                   normalized_deterioration=None, normalization_status='ABSENT',
                   input_mean_error=None, baseline_mean_error=None, candidate_mean_error=None,
                   delta_candidate_minus_baseline=None, denominator=None)
        if selected:
            keys = [str(r['sample_id']) for r in selected]
            x, s, b = [float(np.mean([float(table[k][attr]) for k in keys]))
                       for table in [input_errors, baseline_errors, candidate_errors]]
            denom = x if frozen_denominators is None else frozen_denominators.get(attr)
            resolved = denom is not None and denom > DENOMINATOR_FLOOR
            row.update(input_mean_error=x, baseline_mean_error=s, candidate_mean_error=b,
                       delta_candidate_minus_baseline=b-s, denominator=denom,
                       eligible=len(selected) >= 10 and row['sources'] >= 5,
                       normalized_deterioration=max(0., (b-s)/denom) if resolved else None,
                       normalization_status='RESOLVED' if resolved else 'UNRESOLVED')
        records.append(row)
    present = [r for r in records if r['n'] and r['included']]
    unresolved = [r['attribute'] for r in present if r['normalization_status'] != 'RESOLVED']
    average = float(np.mean([r['normalized_deterioration'] for r in present])) if present and not unresolved else None
    failed = [r['attribute'] for r in present if r['eligible'] and
              r['normalized_deterioration'] is not None and r['normalized_deterioration'] > .05]
    status = ('UNRESOLVED' if average is None else
              'PASS_ON_OBSERVED_ATTRIBUTES' if average <= .02 and not failed else 'FAIL')
    return dict(status=status, average_normalized_deterioration=average,
        mean_limit=.02, per_attribute_limit=.05, denominator_floor=DENOMINATOR_FLOOR,
        denominator_scope=denominator_scope, include_clip=include_clip,
        unresolved_attributes=unresolved, failed_represented_attributes=failed,
        absent_attributes=[r['attribute'] for r in records if r['included'] and not r['n']],
        underrepresented_attributes=[r['attribute'] for r in present if not r['eligible']],
        attributes=records,
        scope='Observed target attributes only; absence or small groups is not all-task evidence')
