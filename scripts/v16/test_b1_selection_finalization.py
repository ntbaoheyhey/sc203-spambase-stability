"""Fictional schema/route controls; no official rows, trials, audio or models."""
from common import *
import copy
from b1_selection_finalization import validate_final,selected_branch
from b1_selection_transform import SelectionConfig
from target_guard import ATTRIBUTES


def main():
    ctx=launch('selection-finalization-controls',__file__,parameters=dict(official_data=False,real_trials=0,metrics=0,new_gpu_hours=0))
    dest=OUT/'selection-finalization-controls';dest.mkdir()
    rows=[dict(sample_id=f'fictional-sample-{i}',source_id=f'fictional-source-{i%64}',
        official_split='val',attributes=['comp']) for i in range(72)]
    counts=dict(allocated=150,pending=0,per_fold=[30]*5,complete=149,failed=1)
    summary=dict(scope='official_val',status='VALIDATION_SELECTION_PENDING_FREEZE',counts=counts,
        new_optuna_suggestions=0,frozen_selection_created=False,
        chosen_config=dict(transfer='B1-0',alpha=.2,time_width=1,frequency_width=1,clamp_factor=30),
        validation_summary=dict(feasible=True,delta_ssim=.01),
        final_fitting=dict(routes={},denominators={'comp':1.},fitting_sources=sorted({r['source_id'] for r in rows})))
    checks=[]
    def check(name,value):
        checks.append(dict(name=name,passed=bool(value)))
        assert value,name
    chosen=validate_final(summary,counts,rows)
    check('resolved_failed_slot_is_preserved',chosen['config']==summary['chosen_config'] and counts['failed']==1)
    mutations=[('reject_incomplete_budget',lambda s,c,r:c.update(allocated=149)),
        ('reject_pending',lambda s,c,r:c.update(pending=1)),
        ('reject_unbalanced_folds',lambda s,c,r:c.update(per_fold=[29,31,30,30,30])),
        ('reject_test_row',lambda s,c,r:r[0].update(official_split='test')),
        ('reject_infeasible',lambda s,c,r:s['validation_summary'].update(feasible=False)),
        ('reject_no_gain',lambda s,c,r:s['validation_summary'].update(delta_ssim=0)),
        ('reject_identity',lambda s,c,r:s['chosen_config'].update(alpha=0)),
        ('reject_source_change',lambda s,c,r:s['final_fitting']['fitting_sources'].pop()),
        ('reject_missing_normalizer',lambda s,c,r:s['final_fitting'].update(denominators={})),
        ('reject_floor_normalizer',lambda s,c,r:s['final_fitting'].update(denominators={'comp':1e-6})),
        ('reject_new_suggestion',lambda s,c,r:s.update(new_optuna_suggestions=1))]
    for name,fn in mutations:
        s,c,r=copy.deepcopy((summary,counts,rows));fn(s,c,r)
        try:validate_final(s,c,r)
        except ValueError:check(name,True)
        else:check(name,False)
    negative=copy.deepcopy(summary);negative.update(status='NO_NONTRIVIAL_SELECTION',chosen_config=None,
        validation_summary=None,final_fitting=None)
    check('negative_result_has_no_freeze',validate_final(negative,counts,rows) is None)
    route=dict.fromkeys(ATTRIBUTES,'S');route['comp']='B1-0'
    cfg=SelectionConfig('route',.2,1,1,30)
    check('route_single_label',selected_branch(cfg,route,['comp'])=='B1-0')
    check('mixed_label_keeps_S',selected_branch(cfg,route,['comp','airy'])=='S')
    check('unsupported_keeps_S',selected_branch(cfg,route,['unseen'])=='S')
    result=dict(utc=now(),status='PASS',checks=checks,fictional_schema_rows=72,
        independent_samples=0,official_data_read=False,real_trials=0,metric_calls=0,model_calls=0,new_gpu_hours=0)
    put(dest/'result.json',result)
    record(ctx,'v16_selection_finalization_controls',[dest/'result.json'],status='PASS',split='synthetic_schema_controls')
    print(json.dumps(result))


if __name__=='__main__':main()
