"""Constructed score-table controls for prospective source CV, never real trials."""
from common import *
import copy
import numpy as np
from b1_selection_cv import (BRANCHES, evaluate_inner_cv, predict_partition,
    fit_routes, crossfit_guard, summarize_predictions, validate_manifest)
from b1_selection_transform import SelectionConfig
from target_guard import target_guard


def fixture():
    rows = [dict(sample_id=f's{i}-v{v}', source_id=f's{i}', official_split='synthetic',
                 attributes=['dark' if i % 2 else 'comp']) for i in range(40) for v in range(2)]
    table = {}
    for branch, ssim, error in [('X', .75, 10.), ('S', .6, 1.), ('B1-0', .7, .9), ('B1-C', .8, 2.)]:
        table[branch] = {r['sample_id']:dict(ssim=ssim, pq=7., kl=1.,
            errors={r['attributes'][0]:error}) for r in rows}
    # Each fold has both labels; variants always stay with their source.
    partitions = [dict(fitting_sources=[f's{i}' for i in range(40) if (i//2)%4 != f],
                       held_out_sources=[f's{i}' for i in range(40) if (i//2)%4 == f]) for f in range(4)]
    return rows, table, partitions


def main():
    ctx = launch('b1-selection-cv-controls', __file__, parameters=dict(
        scope='synthetic_only', real_audio_read=False, real_trials_started=0, seed=20261108))
    dest = OUT/'b1-selection-cv-controls'; dest.mkdir()
    put(dest/'intent.json', dict(utc=now(), parameters=ctx['parameters'],
        implementation=artifact('scripts/v16/b1_selection_cv.py'),
        specification=artifact(DOCS/'WS5_PROSPECTIVE_SELECTION.md')))
    checks = []
    def check(name, value): checks.append(dict(name=name, passed=bool(value)))
    def reject(name, fn):
        try: fn(); ok=False
        except (ValueError, RuntimeError, TypeError): ok=True
        check(name, ok)
    rows, table, partitions = fixture()
    config = SelectionConfig('route', 1., 1, 1, 30)
    before = copy.deepcopy((rows, table, partitions))
    result = evaluate_inner_cv(rows, table, config, partitions, scope='synthetic', include_clip=True)
    preds = [p for fold in result['folds'] for p in fold['predictions']]
    check('all_source_variants_held_out_once', len(preds)==80 and len({p['sample_id'] for p in preds})==80)
    check('source_folds_disjoint', all(set(f['fit']['fitting_sources']).isdisjoint(f['held_out_sources']) for f in result['folds']))
    check('routes_choose_feasible_gain', all(p['branch']=='B1-0' for p in preds))
    check('guard_rejects_higher_ssim_that_undoes_edit', all(f['fit']['routes']['dark']=='B1-0' for f in result['folds']))
    check('mean_held_out_gain', abs(result['summary']['delta_ssim']-.1)<1e-12)
    check('feasible_result', result['summary']['feasible'])
    check('no_argument_mutation', (rows, table, partitions)==before)
    fitting = [r for r in rows if r['source_id'] in partitions[0]['fitting_sources']]
    held = [r for r in rows if r['source_id'] in partitions[0]['held_out_sources']]
    changed = copy.deepcopy(table)
    for row in held:
        sid, attr = row['sample_id'], row['attributes'][0]
        changed['X'][sid]['errors'][attr] = 1e8
        changed['B1-C'][sid]['ssim'] = 100.
        changed['B1-0'][sid]['pq'] = 0.
    original = predict_partition(fitting, held, table, config, include_clip=True, fold=0)
    altered = predict_partition(fitting, held, changed, config, include_clip=True, fold=0)
    check('held_out_scores_cannot_change_route_fit', original['fit']==altered['fit'])
    check('held_out_input_error_cannot_change_normalizers', altered['fit']['denominators']=={'dark':10.,'comp':10.})
    check('held_out_pq_failure_reported_without_refitting', not altered['summary']['feasible'])
    check('held_out_predictions_use_locked_training_route', all(p['branch']=='B1-0' for p in altered['predictions']))
    tied = copy.deepcopy(table)
    for branch in ('B1-0', 'B1-C'):
        tied[branch] = copy.deepcopy(table['S'])
    check('exact_route_ties_prefer_S', fit_routes(fitting, tied, include_clip=True)['routes']['dark']=='S')
    scarce = [r for r in fitting if r['source_id'] in {f's{i}' for i in range(5)}]
    check('small_labels_default_to_S', all(v=='S' for v in fit_routes(scarce, table, include_clip=True)['routes'].values()))
    one_source = [dict(r, source_id='one') for r in fitting]
    check('many_variants_do_not_replace_five_sources', all(v=='S' for v in fit_routes(one_source, table, include_clip=True)['routes'].values()))
    mixed = [dict(held[0], attributes=['dark','comp'])]
    mixed_table = copy.deepcopy(table)
    for branch in BRANCHES:
        mixed_table[branch][mixed[0]['sample_id']]['errors']={'dark':1., 'comp':1.}
    mix = predict_partition(fitting, mixed, mixed_table, config, include_clip=True, fold=0)
    check('multi_label_route_defaults_to_S', mix['predictions'][0]['branch']=='S')
    identity = evaluate_inner_cv(rows, table, SelectionConfig('B1-C',0.,9,9,5), partitions,
                                 scope='synthetic',include_clip=True)
    check('alpha_zero_uses_S_scores_exactly', identity['summary']['delta_ssim']==0 and identity['summary']['delta_pq']==0)
    # Keep signed fold changes until AFTER pooling by target attribute.
    pooled = copy.deepcopy([p for p in preds if p['attributes']==['dark']][:2])
    pooled[0]['candidate']['errors']['dark']=1.4
    pooled[1]['candidate']['errors']['dark']=.7
    g = crossfit_guard(pooled, include_clip=True)
    check('positive_part_after_pooled_attribute_mean', abs(g['average_normalized_deterioration']-.005)<1e-12)
    variable = copy.deepcopy(pooled)
    variable[0]['fitting_denominators']['dark']=20.
    g2 = crossfit_guard(variable, include_clip=True)
    check('each_sample_uses_own_fitting_denominator', g2['average_normalized_deterioration']==0)
    held_samples = [dict(sample_id=p['sample_id'],source_id=p['source_id'],attributes=p['attributes']) for p in preds]
    tg = target_guard(held_samples,
        {p['sample_id']:p['input_errors'] for p in preds},
        {p['sample_id']:p['baseline']['errors'] for p in preds},
        {p['sample_id']:p['candidate']['errors'] for p in preds}, include_clip=True,
        frozen_denominators={'dark':10.,'comp':10.},denominator_scope='frozen_official_val')
    check('constant_normalizer_matches_verified_guard', tg['average_normalized_deterioration']==result['summary']['guard']['average_normalized_deterioration'])
    broken = copy.deepcopy(preds); broken[0]['fitting_denominators']={}
    check('missing_fit_normalizer_is_unresolved', crossfit_guard(broken,include_clip=True)['status']=='UNRESOLVED')
    broken[0]['fitting_denominators']={a:1e-6 for a in broken[0]['attributes']}
    check('floor_normalizer_is_unresolved', not summarize_predictions(broken,include_clip=True)['feasible'])
    reject('duplicate_predictions_rejected', lambda: summarize_predictions(preds+[preds[0]],include_clip=True))
    reject('test_scope_rejected', lambda: evaluate_inner_cv(rows,table,config,partitions,scope='official_test',include_clip=True))
    val_rows=[dict(r,official_split='val') for r in rows]
    reject('real_validation_gates_still_closed',lambda: evaluate_inner_cv(val_rows,table,config,partitions,scope='official_val',include_clip=True))
    reject('synthetic_flag_cannot_admit_val_manifest',lambda: evaluate_inner_cv(val_rows,table,config,partitions,scope='synthetic',include_clip=True))
    leak=copy.deepcopy(partitions);leak[0]['held_out_sources'].append(leak[0]['fitting_sources'][0])
    reject('source_leakage_rejected',lambda: evaluate_inner_cv(rows,table,config,leak,scope='synthetic',include_clip=True))
    repeated=copy.deepcopy(partitions);repeated[-1]=copy.deepcopy(repeated[0])
    reject('repeated_held_out_source_rejected',lambda: evaluate_inner_cv(rows,table,config,repeated,scope='synthetic',include_clip=True))
    reject('incomplete_cv_rejected',lambda: evaluate_inner_cv(rows,table,config,partitions[:3],scope='synthetic',include_clip=True))
    bad=copy.deepcopy(table);bad['B1-0'].pop(rows[0]['sample_id'])
    reject('missing_score_rejected',lambda: evaluate_inner_cv(rows,bad,config,partitions,scope='synthetic',include_clip=True))
    bad=copy.deepcopy(table);bad['S'][rows[0]['sample_id']]['pq']=float('nan')
    reject('nonfinite_score_rejected',lambda: evaluate_inner_cv(rows,bad,config,partitions,scope='synthetic',include_clip=True))
    badrows=copy.deepcopy(rows);badrows[0]['official_split']='test'
    reject('mixed_split_rejected',lambda: evaluate_inner_cv(badrows,table,config,partitions,scope='synthetic',include_clip=True))
    final=dict(utc=now(),status='PASS' if all(c['passed'] for c in checks) else 'FAIL',
        total=len(checks),passed=sum(c['passed'] for c in checks),checks=checks,
        real_audio_read=False,real_trials_started=0,selected_configuration=None,
        original_gates_unchanged=True)
    put(dest/'result.json',final)
    record(ctx,'v16_b1_selection_cv_controls',[dest/'intent.json',dest/'result.json'],
        status=final['status'],split='synthetic',seed=20261108)
    print(json.dumps({k:v for k,v in final.items() if k!='checks'}))
    assert final['status']=='PASS'


if __name__=='__main__': main()
