"""Complete-table and source-join controls on synthetic scores only."""
from common import *
from b1_analysis_contract import *
import copy


def main():
    ctx = launch('b1-analysis-contract-controls', __file__, parameters=dict(
        scope='synthetic', source_count=6, sample_count=12, real_audio_scored=False,
        realdata_gates_unchanged=True, seed=20261108, resamples=1000))
    dest = OUT / 'b1-analysis-contract-controls'; dest.mkdir()
    put(dest/'intent.json', dict(utc=now(), parameters=ctx['parameters'],
        implementation=artifact('scripts/v16/b1_analysis_contract.py'),
        statistics=artifact('scripts/v16/b1_statistics.py')))
    manifest = [dict(sample_id=f'{i}_{v}', source_id=str(i), scope='synthetic',
                    group='Single' if v==0 else 'Double',
                    attributes=['bright'] if v==0 else ['bright', 'comp']) for i in range(6) for v in range(2)]
    scores = []
    for sid, branch, metric in sorted(required_keys(manifest)):
        source = int(sid.split('_')[0])
        if metric=='ssim':
            value = .5 + (.02 + .001*source if branch=='B1-0' else 0)
        elif metric in ('mr_stft', 'lsd'):
            value = 1. - (.1 + .01*source if branch=='B1-0' else 0)
        else: value = 1.
        scores.append(dict(sample_id=sid, branch=branch, metric=metric, value=value))
    result = analyze(manifest, scores, scope='synthetic')
    checks=[]
    def check(name, value): checks.append(dict(name=name, passed=bool(value)))
    check('complete_family_4600', result['family_size']==4600)
    check('all_registered_groups_retained', {x['group'] for x in result['contrasts']}==set(GROUPS))
    target = next(x for x in result['contrasts'] if x['contrast_id']=='All|ssim|B1-0|sonicmaster')
    check('variants_do_not_inflate_sources', target['n_samples']==12 and target['n_sources']==6)
    check('paired_difference_correct', abs(target['delta_method_minus_comparator']-.0225)<1e-12)
    check('full_family_holm', all(x['holm']['family_size']==4600 for x in result['contrasts']))
    check('absent_group_reserved', all(x['status']=='NO_REGISTERED_SAMPLES' for x in result['contrasts'] if x['group']=='Triple' and x['metric']!='fad_clap'))
    check('aggregate_not_pseudo_per_file', all(x['status']=='AGGREGATE_ESTIMATOR_REQUIRED' and x['holm']['adjusted_p'] is None for x in result['contrasts'] if x['metric']=='fad_clap'))
    check('oracle_only_bound', all(x['branch']=='B1-0' and x['label']=='upper bound, not a method' for x in result['oracle']))
    check('no_complete_verdict_from_scalar_results', not result['success_criteria_evaluated'] and not result['aggregate_estimators_complete'])
    for name, modified in [('missing_comparator', scores[:-1]), ('duplicate_row', scores+[scores[0]]),
                           ('extra_attribute', scores+[dict(sample_id='0_0',branch='input',metric='clip',value=1.)])]:
        try: analyze(manifest, modified, scope='synthetic'); ok=False
        except ValueError: ok=True
        check(name+'_rejected',ok)
    invalid=copy.deepcopy(scores); invalid[0]['value']=float('nan')
    try: analyze(manifest, invalid, scope='synthetic'); ok=False
    except ValueError: ok=True
    check('nonfinite_rejected',ok)
    real=copy.deepcopy(manifest)
    for r in real:r['scope']='official_test'
    try: analyze(real, scores, scope='official_test'); ok=False
    except RuntimeError: ok=True
    check('realdata_gate_checked_before_analysis',ok)
    wrong=copy.deepcopy(manifest);wrong[0]['source_id']=None
    try: analyze(wrong,scores,scope='synthetic'); ok=False
    except ValueError: ok=True
    check('missing_source_rejected',ok)
    put(dest/'synthetic_analysis.json',result)
    receipt=dict(utc=now(),status='PASS' if all(x['passed'] for x in checks) else 'FAIL',
        checks=checks,total=len(checks),passed=sum(x['passed'] for x in checks),
        synthetic_family_size=4600,real_audio_scored=False,realdata_gate_changed=False)
    put(dest/'result.json',receipt)
    record(ctx,'v16_b1_analysis_contract_controls',[dest/'intent.json',dest/'result.json',dest/'synthetic_analysis.json'],
           status=receipt['status'],split='synthetic',seed=20261108)
    print(json.dumps({k:v for k,v in receipt.items() if k!='checks'}))
    assert receipt['status']=='PASS'


if __name__=='__main__':main()
