"""Generated-table controls for the disclosed lag strata; no official scoring."""
from common import *
import copy
import numpy as np
from threadpoolctl import threadpool_limits
from b1_analysis_contract import BRANCHES, GROUPS, required_keys, planned_family
from b1_lag_strata import original_flags, describe
from baseline_analysis import frechet


def main():
    ctx=launch('lag-strata-controls',__file__,parameters=dict(
        synthetic=True,new_metrics=0,new_trials=0,new_gpu_hours=0,seed=20261108))
    dest=OUT/'lag-strata-controls';dest.mkdir()
    put(dest/'intent.json',dict(utc=now(),sources=[artifact('scripts/v16/'+n+'.py')
        for n in ('b1_lag_strata','test_b1_lag_strata')]))
    rows=[dict(sample_id=f'synthetic-{s}-{v}',source_id=str(s),scope='synthetic',
        group='Single' if v==0 else 'Double',attributes=['bright'] if v==0 else ['bright','comp'])
        for s in range(6) for v in range(2)]
    diagnostics=[dict(sample_id=r['sample_id'],source_id=r['source_id'],pair=pair,
        mono_lag=2 if int(r['source_id'])<3 and pair=='input_vae' else 0,
        left_lag=0,right_lag=0,silent_or_edge=False)
        for r in rows for pair in ('input_vae','vae_sonicmaster')]
    flags=original_flags(rows,diagnostics)
    checks=[]
    def check(name,value):checks.append(dict(name=name,passed=bool(value)))
    def reject(name,fn):
        try:fn();passed=False
        except (ValueError,RuntimeError):passed=True
        check(name,passed)
    check('original_flags_keep_every_sample',len(flags)==12 and sum(flags.values())==6)
    shuffled=copy.deepcopy(diagnostics);np.random.default_rng(20261108).shuffle(shuffled)
    check('diagnostic_order_does_not_change_flags',original_flags(rows,shuffled)==flags)
    reject('missing_pair_refused',lambda:original_flags(rows,diagnostics[:-1]))
    reject('duplicate_pair_refused',lambda:original_flags(rows,diagnostics+[diagnostics[0]]))
    wrong=copy.deepcopy(diagnostics);wrong[0]['source_id']='other'
    reject('changed_source_refused',lambda:original_flags(rows,wrong))
    wrong=copy.deepcopy(diagnostics);wrong[0]['silent_or_edge']='unknown'
    reject('unknown_flag_refused',lambda:original_flags(rows,wrong))
    scores=[]
    for sid,branch,metric in sorted(required_keys(rows)):
        value=(.6 if branch=='B1-0' else .5) if metric=='ssim' else 7. if metric=='pq' else 1.
        scores.append(dict(sample_id=sid,branch=branch,metric=metric,value=value))
    rng=np.random.default_rng(20261108);clean=rng.normal(size=(12,4))
    embeddings=[dict(sample_id=r['sample_id'],source_id=r['source_id'],branch=b,
        embedding=(clean[i]+([.2,0,0,0] if b=='sonicmaster' else [0,0,0,0])).tolist())
        for i,r in enumerate(rows) for b in (*BRANCHES,'clean')]
    with threadpool_limits(limits=1):
        report=describe(rows,scores,embeddings,flags,frechet,scope='synthetic')
    check('all_46_stratum_groups_retained',len(report['groups'])==2*len(GROUPS)==46)
    for stratum in ('flagged','unflagged'):
        groups=[g for g in report['groups'] if g['stratum']==stratum]
        check(stratum+'_all_registered_groups',set(g['group'] for g in groups)==set(GROUPS))
        all_group=next(g for g in groups if g['group']=='All')
        check(stratum+'_whole_sources_counted',all_group['samples']==6 and all_group['sources']==3)
        c=next(c for c in all_group['contrasts'] if c['metric']=='ssim' and
            c['method']=='B1-0' and c['comparator']=='sonicmaster')
        check(stratum+'_known_paired_delta_and_ci',all(abs(c[k]-.1)<1e-12
            for k in ('delta_method_minus_comparator','ci_low','ci_high')))
        check(stratum+'_known_fad',abs(all_group['fad']['sonicmaster']['point']-.04)<1e-10)
        check(stratum+'_all_branches_reported',set(all_group['fad'])==set(BRANCHES))
        triple=next(g for g in groups if g['group']=='Triple')
        check(stratum+'_absent_group_explicit',triple['status']=='NO_REGISTERED_SAMPLES' and
            all(m['value'] is None for m in triple['means']))
        check(stratum+'_no_pvalues_or_win_claim',all('one_sided_p' not in c and 'holm' not in c
            for g in groups for c in g['contrasts']))
    check('original_fixed_family_unchanged',len(planned_family())==4600 and
        report['original_holm_family_modified'] is False and report['inferential_tests_added']==0)
    check('no_selection_or_method_verdict',report['selected_method'] is None and report['scientific_verdict'] is None)
    reject('partial_flag_roster_refused',lambda:describe(rows,scores,embeddings,{},frechet,scope='synthetic'))
    reject('partial_scores_refused',lambda:describe(rows,scores[:-1],embeddings,flags,frechet,scope='synthetic'))
    reject('partial_embeddings_refused',lambda:describe(rows,scores,embeddings[:-1],flags,frechet,scope='synthetic'))
    put(dest/'synthetic-report.json',report)
    result=dict(utc=now(),status='PASS' if all(c['passed'] for c in checks) else 'FAIL',
        checks=checks,passed=sum(c['passed'] for c in checks),total=len(checks),
        new_metrics=0,new_trials=0,new_gpu_hours=0,official_audio_read=False)
    put(dest/'result.json',result)
    record(ctx,'v16_lag_strata_controls',[dest/'intent.json',dest/'result.json',dest/'synthetic-report.json'],
        status=result['status'],split='synthetic',seed=20261108)
    print(json.dumps({k:v for k,v in result.items() if k!='checks'}))
    assert result['status']=='PASS'


if __name__=='__main__':main()
