"""Synthetic integration audit: joins, whole-source resampling and coverage."""
from common import *
import copy
import numpy as np
from threadpoolctl import threadpool_limits
from b1_selected_contract import BRANCHES, GROUPS, required_keys, validate_manifest
from b1_selected_statistics import complete_analysis, join_embeddings
from b1_selected_aggregates import fad_contrasts, source_draws
from baseline_analysis import frechet


def main():
    ctx = launch('b1-selected-statistics-controls', __file__, parameters=dict(
        data='constructed metric and embedding tables only', sources=6, seed=20261108,
        bootstrap_resamples=1000, embedding_dimension=4, new_audio_scored=False))
    dest = OUT / 'b1-selected-statistics-controls'; dest.mkdir()
    inputs = ['b1_selected_statistics.py', 'b1_selected_contract.py', 'b1_selected_aggregates.py',
              'b1_statistics.py', 'target_guard.py', 'baseline_analysis.py']
    put(dest/'intent.json', dict(utc=now(), parameters=ctx['parameters'],
        implementations=[artifact('scripts/v16/'+p) for p in inputs]))
    limits = threadpool_limits(limits=1)
    manifest = [dict(sample_id=f'{i}_{v}', source_id=str(i), scope='synthetic',
        group='Single' if v == 0 else 'Double',
        attributes=['bright'] if v == 0 else ['bright', 'comp'])
        for i in range(6) for v in range(2)]
    rng = np.random.default_rng(20261108)
    clean = rng.normal(size=(len(manifest), 4))
    shift = {b: .2 for b in BRANCHES}; shift.update({'B1-selected': 0., 'B1-C': .1, 'clean': 0.})
    embeddings = [dict(sample_id=r['sample_id'], source_id=r['source_id'], branch=b,
        embedding=(clean[i] + np.array([shift[b], 0, 0, 0])).tolist())
        for i, r in enumerate(manifest) for b in (*BRANCHES, 'clean')]
    scores = []
    for sid, b, m in sorted(required_keys(manifest)):
        source = int(sid.split('_')[0])
        if m == 'ssim': value = .5 + (.02+.001*source if b == 'B1-selected' else 0)
        elif m == 'pq': value = 7.5
        elif m in ('kl_x1000', 'mr_stft', 'lsd'): value = 1.
        else: value = 1. if b == 'input' else .11 if b == 'B1-selected' else .1
        scores.append(dict(sample_id=sid, branch=b, metric=m, value=value))
    checks = []
    def check(name, value): checks.append(dict(name=name, passed=bool(value)))
    def reject(name, fn):
        try: fn(); passed = False
        except (ValueError, RuntimeError): passed = True
        check(name, passed)
    # Permuting record order cannot change association with a sample.
    ordered = join_embeddings(manifest, embeddings)
    shuffled = copy.deepcopy(embeddings); rng.shuffle(shuffled)
    joined = join_embeddings(manifest, shuffled)
    check('embedding_order_irrelevant', all(np.array_equal(ordered[b], joined[b]) for b in joined))
    report = complete_analysis(manifest, scores, shuffled, frechet, scope='synthetic',
                               include_clip=False, frozen_denominators={'bright':2.,'comp':.5}, checkpoint=stop)
    check('all_23_groups_present_twice', {r['group'] for r in report['fad_groups']} == set(GROUPS)
          and {r['group'] for r in report['guard_groups']} == set(GROUPS))
    check('all_2300_holm_slots_retained', report['family_size'] == 2300 and
          all(r['holm']['family_size'] == 2300 for r in report['contrasts']))
    all_fad = next(r for r in report['fad_groups'] if r['group'] == 'All')
    check('all_branches_and_oracle_fad_reported', set(all_fad['branches']) == set((*BRANCHES, 'oracle_upper_bound')))
    check('known_sonicmaster_fad', abs(all_fad['branches']['sonicmaster']-.04) < 1e-12)
    check('oracle_follows_ssim_chosen_audio', abs(all_fad['branches']['oracle_upper_bound']-.04) < 1e-12)
    target = next(r for r in report['contrasts'] if r['contrast_id'] == 'All|fad_clap|B1-selected|sonicmaster')
    check('fad_difference_and_ci_joined', abs(target['delta_method_minus_comparator']+.04) < 1e-12
          and abs(target['ci_high']+.04) < 1e-7 and target['aggregate']['n_sources'] == 6)
    check('no_fabricated_fad_significance', all(r['one_sided_p'] is None and
          r['holm']['nonestimable_slot_reserved'] for r in report['contrasts'] if r['metric'] == 'fad_clap'))
    g = next(r for r in report['guard_groups'] if r['group'] == 'All')
    check('known_guard_mean', abs(g['branches']['B1-selected']['average_normalized_deterioration']-.0125) < 1e-12)
    check('absent_groups_remain_visible', all(r['status'] == 'NO_REGISTERED_SAMPLES'
          for r in report['fad_groups'] + report['guard_groups'] if r['group'] == 'Triple'))
    check('no_method_win_announced', not report['success_criteria_evaluated'])
    check('overlapping_group_work_reused', report['unique_aggregate_cohorts'] < len(GROUPS))
    reject('missing_embedding_rejected', lambda: join_embeddings(manifest, embeddings[:-1]))
    reject('duplicate_embedding_rejected', lambda: join_embeddings(manifest, embeddings+[embeddings[0]]))
    for name, field, value in [('wrong_source', 'source_id', '999'),
                               ('missing_sample', 'sample_id', None),
                               ('wrong_width', 'embedding', [1., 2., 3.]),
                               ('nonfinite', 'embedding', [1., float('nan'), 3., 4.])]:
        wrong = copy.deepcopy(embeddings); wrong[0][field] = value
        reject(name+'_rejected', lambda: join_embeddings(manifest, wrong))
    wrong = copy.deepcopy(manifest); wrong[0]['sample_id'] = None
    reject('null_manifest_sample_rejected', lambda: validate_manifest(wrong, 'synthetic'))
    wrong[0]['sample_id'] = ''
    reject('empty_aggregate_sample_rejected', lambda: source_draws(wrong))
    fake_real = [dict(r, scope='official_test') for r in manifest]
    reject('original_realdata_gates_enforced', lambda: complete_analysis(fake_real, scores, embeddings,
        frechet, scope='official_test', include_clip=False, frozen_denominators={'bright':2.,'comp':.5}))
    from target_guard import target_guard
    errors={b:{r['sample_id']:{a:(100. if b=='input' else .1 if b=='sonicmaster' else .11) for a in r['attributes']} for r in manifest} for b in ('input','sonicmaster','B1-selected')}
    frozen=target_guard(manifest,errors['input'],errors['sonicmaster'],errors['B1-selected'],include_clip=False,frozen_denominators={'bright':2.,'comp':.5},denominator_scope='frozen_official_val')
    check('test_input_scale_cannot_change_frozen_guard',abs(frozen['average_normalized_deterioration']-.0125)<1e-12)
    missing=target_guard(manifest,errors['input'],errors['sonicmaster'],errors['B1-selected'],include_clip=False,frozen_denominators={'bright':2.},denominator_scope='frozen_official_val')
    check('missing_val_normalizer_never_falls_back_to_test',missing['average_normalized_deterioration'] is None and missing['unresolved_attributes']==['comp'])
    from b1_analysis_contract import planned_family as original_family
    check('original_fixed_family_remains_4600',len(original_family())==4600)
    check('frozen_normalizers_retained',report['frozen_denominators']=={'bright':2.,'comp':.5})
    put(dest/'synthetic_selected_analysis.json', report)
    result = dict(utc=now(), status='PASS' if all(r['passed'] for r in checks) else 'FAIL',
        total=len(checks), passed=sum(r['passed'] for r in checks), checks=checks,
        real_audio_scored=False, real_B1_scores=False, original_gates_unchanged=True)
    put(dest/'result.json', result)
    record(ctx, 'v16_b1_selected_statistics_controls', [dest/'intent.json', dest/'result.json',
        dest/'synthetic_selected_analysis.json'], status=result['status'], split='synthetic', seed=20261108)
    print(json.dumps({k:v for k,v in result.items() if k != 'checks'}), flush=True)
    assert result['status'] == 'PASS'


if __name__ == '__main__': main()
