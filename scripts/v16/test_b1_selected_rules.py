"""Boundary and coverage checks on fabricated analysis records, no audio."""
from common import *
import copy
import math
from b1_selected_rules import evaluate_rules


def main():
    ctx=launch('b1-selected-rule-controls',__file__,parameters=dict(
        scope='fabricated_decision_inputs_only',official_scoring=False,new_gpu_hours=0))
    dest=OUT/'b1-selected-rule-controls';dest.mkdir()
    source=OUT/'b1-selected-statistics-controls/synthetic_selected_analysis.json'
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],inputs=[artifact(source)],
        implementation=artifact('scripts/v16/b1_selected_rules.py')))
    original=read(source); checks=[]
    def con(r,m,comparator='sonicmaster'):
        return next(c for c in r['contrasts'] if c['contrast_id']=='All|'+m+'|B1-selected|'+comparator)
    def guard(r):return next(c for c in r['guard_groups'] if c['group']=='All')
    def result(r):return next(c for c in evaluate_rules(r,scope='synthetic')['groups'] if c['method']=='B1-selected' and c['group']=='All')
    def check(name,value):checks.append(dict(name=name,passed=bool(value)))
    def reject(name,fn):
        try:fn();ok=False
        except (ValueError,RuntimeError):ok=True
        check(name,ok)
    good=copy.deepcopy(original)
    for comparator in ('sonicmaster','input','blend_0p5','vrg_residual_1'):
        con(good,'ssim',comparator).update(delta_method_minus_comparator=.03,ci_low=.02,ci_high=.04)
    con(good,'pq').update(delta_method_minus_comparator=0,ci_low=-.01,ci_high=.01)
    g=guard(good)
    g['branches']['B1-selected']['average_normalized_deterioration']=.01
    next(c for c in g['contrasts'] if c['method']=='B1-selected' and c['comparator']=='vrg_residual_1')['point']=0.
    check('all_seven_point_and_CI_rules_can_pass',result(good)['status']=='PASS')
    check('synthetic_pass_has_no_scientific_verdict',evaluate_rules(good,scope='synthetic')['scientific_verdict'] is None)
    check('every_method_and_group_retained',len(evaluate_rules(good,scope='synthetic')['groups'])==23)
    bad=copy.deepcopy(good);con(bad,'ssim')['ci_low']=0
    check('ssim_CI_zero_is_not_positive',result(bad)['criteria']['1']['status']=='FAIL')
    bad=copy.deepcopy(good);con(bad,'ssim')['ci_low']=None
    check('unavailable_CI_not_evaluable',result(bad)['criteria']['1']['status']=='NOT_EVALUABLE')
    for value,expected in [(-.10,'PASS'),(math.nextafter(-.10,-math.inf),'FAIL')]:
        r=copy.deepcopy(good);con(r,'pq')['delta_method_minus_comparator']=value
        check('PQ_boundary_'+expected,result(r)['criteria']['2']['status']==expected)
    for value,expected in [(1.05,'PASS'),(math.nextafter(1.05,math.inf),'FAIL')]:
        r=copy.deepcopy(good)
        next(c for c in r['means'] if (c['group'],c['metric'],c['branch'])==('All','kl_x1000','B1-selected'))['mean']=value
        check('KL_boundary_'+expected,result(r)['criteria']['3']['status']==expected)
    r=copy.deepcopy(good);con(r,'ssim','blend_0p5')['ci_low']=0
    check('beating_only_copy_is_insufficient',result(r)['criteria']['4']['status']=='FAIL')
    con(r,'mr_stft','input')['ci_high']=-.02;con(r,'mr_stft','blend_0p5')['ci_high']=-.01
    check('lower_distance_can_support_both_controls',result(r)['criteria']['4']['status']=='PASS')
    r=copy.deepcopy(good);guard(r)['branches']['B1-selected']['average_normalized_deterioration']=.02
    check('mean_guard_boundary_inclusive',result(r)['criteria']['6']['status']=='PASS')
    guard(r)['branches']['B1-selected']['average_normalized_deterioration']=math.nextafter(.02,math.inf)
    check('mean_guard_over_limit_fails',result(r)['criteria']['6']['status']=='FAIL')
    r=copy.deepcopy(good);a=next(x for x in guard(r)['branches']['B1-selected']['attributes'] if x['attribute']=='bright')
    assert a['n']>=10 and a['sources']>=5
    a['normalized_deterioration']=.05
    check('eligible_attribute_boundary_inclusive',result(r)['criteria']['6']['status']=='PASS')
    a['normalized_deterioration']=math.nextafter(.05,math.inf)
    check('eligible_attribute_over_limit_fails',result(r)['criteria']['6']['status']=='FAIL')
    a['n']=9
    check('small_attribute_reported_without_eligible_veto',result(r)['criteria']['6']['status']=='PASS')
    r=copy.deepcopy(good)
    next(c for c in guard(r)['contrasts'] if c['method']=='B1-selected' and c['comparator']=='vrg_residual_1')['point']=.001
    check('SSIM_gain_with_guard_loss_fails_residual_comparison',result(r)['criteria']['7']['status']=='FAIL')
    con(r,'ssim','vrg_residual_1')['delta_method_minus_comparator']=0
    next(c for c in guard(r)['contrasts'] if c['method']=='B1-selected' and c['comparator']=='vrg_residual_1')['point']=0
    check('tie_on_both_is_not_a_win',result(r)['criteria']['7']['status']=='FAIL')
    next(c for c in guard(r)['contrasts'] if c['method']=='B1-selected' and c['comparator']=='vrg_residual_1')['point']=-.001
    check('guard_gain_with_SSIM_tie_passes',result(r)['criteria']['7']['status']=='PASS')
    r=copy.deepcopy(good);r['means'].pop()
    reject('missing_breakdown_rejected',lambda:evaluate_rules(r,scope='synthetic'))
    r=copy.deepcopy(good);r['contrasts'].append(r['contrasts'][0])
    reject('duplicate_hypothesis_rejected',lambda:evaluate_rules(r,scope='synthetic'))
    reject('official_verdict_rejected',lambda:evaluate_rules(good,scope='official_test'))
    decision=evaluate_rules(original,scope='synthetic')
    check('absent_groups_have_no_claim',all(r['status']=='NO_REGISTERED_SAMPLES' for r in decision['groups'] if r['group']=='Triple'))
    check('missing_types_cannot_trigger_every_type_stop',all(r['triggered'] is None for r in decision['stop_diagnostics']))
    check('no_branch_or_route_selected',decision['method_selected'] is False)
    put(dest/'synthetic-decisions.json',decision)
    result_record=dict(utc=now(),status='PASS' if all(c['passed'] for c in checks) else 'FAIL',
        checks=checks,total=len(checks),passed=sum(c['passed'] for c in checks),
        no_audio_read=True,no_real_method_verdict=True,new_gpu_hours=0)
    put(dest/'result.json',result_record)
    record(ctx,'v16_b1_selected_rule_controls',[dest/'intent.json',dest/'result.json',dest/'synthetic-decisions.json'],
        status=result_record['status'],split='synthetic_rule_fixtures')
    print(json.dumps({k:v for k,v in result_record.items() if k!='checks'}))
    assert result_record['status']=='PASS'


if __name__=='__main__':main()
