"""Check VRG guard arithmetic on existing official-val scores and synthetic cases."""
from common import *
from target_guard import target_guard
import copy
import numpy as np


def main():
    ctx = launch('target-guard-contract', __file__, parameters=dict(
        new_audio_scored=False, new_methods_selected=False, new_gpu_hours=0,
        reused_scores='teammate official-val VRG selection only', include_clip=False))
    dest = OUT / 'target-guard-contract'; dest.mkdir()
    root = OUT / 'local-only/run1400_handoff_light/compensation/posthoc_vrg_pilot/artifacts/10_vrg_pilot'
    source = root / 'selection_analysis/grid_scores.json'
    reference = root / 'selection_analysis/target_guards.json'
    put(dest / 'intent.json', dict(utc=now(), parameters=ctx['parameters'],
        inputs=[artifact(source), artifact(reference), artifact(root / 'SCORING_PROTOCOL_V1.md')],
        implementation=artifact('scripts/v16/target_guard.py')))
    scores, expected = read(source), read(reference)
    checks = []
    def check(name, value):
        checks.append(dict(name=name, passed=bool(value)))
    inputs = [r for r in scores if r['branch'] == 'input']
    samples = [dict(sample_id=r['sample_id'], source_id=r['source_id'],
                    attributes=list(r['target_errors'])) for r in inputs]
    check('selection_280_samples_40_sources', len(samples) == 280 and len({r['source_id'] for r in samples}) == 40)
    def errors(branch, coefficient):
        rows = [r for r in scores if r['branch'] == branch and r['coefficient'] == coefficient]
        assert len(rows) == len({r['sample_id'] for r in rows})
        return {r['sample_id']: r['target_errors'] for r in rows}
    x = errors('input', None); s = errors('sonicmaster', 0)
    reconstructed = []
    for expected_row in expected:
        branch, coefficient = expected_row['branch'], expected_row['coefficient']
        result = target_guard(samples, x, s, errors(branch, coefficient), include_clip=False)
        key = branch + '_' + str(coefficient)
        check(key + '_mean', np.isclose(result['average_normalized_deterioration'],
            expected_row['average_nonclip_deterioration'], rtol=1e-12, atol=1e-14))
        check(key + '_failed_attributes', set(result['failed_represented_attributes']) == set(expected_row['failed_represented_attributes']))
        check(key + '_underrepresented', set(result['underrepresented_attributes']) == set(expected_row['underrepresented_attributes']))
        for old in expected_row['attributes']:
            new = next(r for r in result['attributes'] if r['attribute'] == old['attribute'])
            if old['attribute'] == 'clip':
                continue
            for field in ['n', 'sources', 'eligible']:
                check(key + '_' + old['attribute'] + '_' + field, new[field] == old[field])
            for field in ['input_mean_error', 'baseline_mean_error', 'candidate_mean_error', 'normalized_deterioration']:
                check(key + '_' + old['attribute'] + '_' + field,
                      np.isclose(new[field], old[field], rtol=1e-12, atol=1e-14))
        reconstructed.append(dict(branch=branch, coefficient=coefficient, guard=result))

    fixture = [dict(sample_id=str(i), source_id=str(i//2), attributes=['bright', 'dark']) for i in range(10)]
    xx = {r['sample_id']: dict(bright=1., dark=1.) for r in fixture}
    ss = copy.deepcopy(xx)
    bb = {r['sample_id']: dict(bright=1.1, dark=0.) for r in fixture}
    g = target_guard(fixture, xx, ss, bb, include_clip=True)
    check('improvement_other_attribute_cannot_cancel_worsening', np.isclose(g['average_normalized_deterioration'], .05))
    check('represented_attribute_threshold_applies_at_10_samples_5_sources', g['failed_represented_attributes'] == ['bright'])
    small = copy.deepcopy(fixture)
    for r in small: r['source_id'] = 'one'
    g = target_guard(small, xx, ss, bb, include_clip=True)
    check('ten_variants_are_not_ten_sources', not g['failed_represented_attributes'] and 'bright' in g['underrepresented_attributes'])
    g = target_guard(fixture, xx, ss, ss, include_clip=True,
                     frozen_denominators={'bright': 1.}, denominator_scope='frozen_official_val')
    check('missing_val_normalizer_not_filled_from_test', g['status'] == 'UNRESOLVED' and 'dark' in g['unresolved_attributes'])
    zero = {r['sample_id']: dict(bright=0., dark=0.) for r in fixture}
    g = target_guard(fixture, zero, zero, zero, include_clip=True)
    check('zero_normalizer_not_automatic_pass', g['status'] == 'UNRESOLVED' and g['average_normalized_deterioration'] is None)
    xx2 = copy.deepcopy(xx); xx2['0'].pop('dark')
    try: target_guard(fixture, xx2, ss, bb, include_clip=True); ok=False
    except ValueError: ok=True
    check('missing_attribute_rejected', ok)
    bb2 = copy.deepcopy(bb); bb2['0']['dark'] = float('nan')
    try: target_guard(fixture, xx, ss, bb2, include_clip=True); ok=False
    except ValueError: ok=True
    check('nonfinite_score_rejected', ok)
    # Positive part follows the attribute mean, not each individual sample.
    bb3 = {r['sample_id']: dict(bright=2. if i%2 else 0., dark=1.) for i,r in enumerate(fixture)}
    g = target_guard(fixture, xx, ss, bb3, include_clip=True)
    check('positive_part_after_attribute_mean', g['average_normalized_deterioration'] == 0.)
    put(dest / 'reconstructed_guards.json', reconstructed)
    result = dict(utc=now(), status='PASS' if all(c['passed'] for c in checks) else 'FAIL',
        checks=checks, total=len(checks), passed=sum(c['passed'] for c in checks),
        source_scores_unchanged=True, new_audio_scored=False, new_methods_selected=False,
        original_gates_unchanged=True)
    put(dest / 'result.json', result)
    record(ctx, 'v16_target_guard_contract', [dest / 'intent.json', dest / 'result.json', dest / 'reconstructed_guards.json'],
           status=result['status'], split='official_val_cached_and_synthetic')
    print(json.dumps({k:v for k,v in result.items() if k!='checks'}))
    assert result['status'] == 'PASS'


if __name__ == '__main__': main()
