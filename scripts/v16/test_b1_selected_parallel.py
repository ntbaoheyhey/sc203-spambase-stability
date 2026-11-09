"""Compare parallel and sequential full reports on generated tables only."""
from common import *
import copy
import shutil
import traceback


def clone_fixture_cache(source, target, folders):
    """Copy generated cache fixtures and bind their seals to the new paths."""
    target.mkdir()
    shutil.copy2(source/'binding.json', target/'binding.json')
    for folder in folders:
        copied=target/folder.name
        shutil.copytree(folder, copied)
        # A seal includes the result's path, so copying its old bytes is not
        # a valid recovery fixture. No real research receipt is changed here.
        (copied/'complete.json').write_text(json.dumps(
            dict(result=artifact(copied/'result.json')), sort_keys=True,
            separators=(',', ':'))+'\n')


def fixture(width=5, one_source=False):
    import numpy as np
    from b1_selected_contract import BRANCHES, required_keys
    rng = np.random.default_rng(20261109)
    rows = [dict(sample_id=f'synthetic-{i}-{v}', source_id=f'synthetic-{0 if one_source else i}',
        scope='synthetic', group=('Single','Double','Triple')[v],
        attributes=(['bright'],['bright','comp'],['bright','comp','clip'])[v])
        for i in range(2 if one_source else 6) for v in range(3)]
    clean = rng.normal(size=(len(rows),width))
    scores = []
    for sid,b,m in sorted(required_keys(rows)):
        i = int(sid.split('-')[1]); offset = BRANCHES.index(b)
        value = (0.55 + 0.01*offset + i*0.001 if m=='ssim' else
                 7.5+0.001*offset if m=='pq' else
                 1.+0.001*offset if m in ('kl_x1000','mr_stft','lsd') else
                 1. if b=='input' else 0.1+offset*0.002)
        scores.append(dict(sample_id=sid,branch=b,metric=m,value=value))
    vectors = []
    for i,row in enumerate(rows):
        for b in (*BRANCHES,'clean'):
            value = clean[i] if b=='clean' else clean[i]+rng.normal(size=width)*0.02
            vectors.append(dict(sample_id=row['sample_id'],source_id=row['source_id'],
                                branch=b,embedding=value.tolist()))
    return dict(scope='synthetic',manifest=rows,scores=scores,embeddings=vectors)


def main(label="selected-parallel-controls"):
    if not label.startswith("selected-parallel-controls"):
        raise ValueError("Synthetic runtime-check label required")
    ctx=launch(label,__file__,parameters=dict(
        data='generated scalar and embedding tables only',new_audio_reads=0,
        new_model_calls=0,new_gpu_hours=0,threads_per_worker=2))
    dest=OUT/label;dest.mkdir()
    before=Path('scripts/v16/b1_selected_statistics.py').read_bytes()
    old=subprocess.check_output(['git','show','HEAD:scripts/v16/b1_selected_statistics.py'])
    (dest/'sequential-before.py').write_bytes(old)
    sources=[artifact('scripts/v16/'+n+'.py') for n in
        ('b1_selected_parallel','b1_selected_statistics','b1_selected_group_cache',
         'b1_selected_aggregates','baseline_analysis','test_b1_selected_parallel')]
    put(dest/'intent.json',dict(utc=now(),sources=sources,parameters=ctx['parameters']))
    checks=[];result=None
    def check(name,condition):
        checks.append(dict(name=name,passed=bool(condition)))
        if not condition:raise AssertionError(name)
    def reject(name,callback):
        try:callback()
        except (ValueError,RuntimeError):check(name,True)
        else:check(name,False)
    try:
        import numpy as np
        from threadpoolctl import threadpool_limits
        import b1_selected_parallel as parallel
        from b1_selected_statistics import complete_analysis
        from b1_selected_group_cache import GroupCache
        from baseline_analysis import frechet
        from b1_collected_evidence import digest
        from b1_selected_contract import GROUPS
        limits=threadpool_limits(limits=2)
        table=fixture();put(dest/'tables.json',table)
        put(dest/'runtime.json',dict(scope='synthetic',threads=2,numpy=np.__version__))
        args=(table['manifest'],table['scores'],table['embeddings'],frechet)
        denominators={'bright':2.,'comp':0.5,'clip':0.25}
        opts=dict(scope='synthetic',include_clip=True,frozen_denominators=denominators,checkpoint=stop)
        original={};exec(compile(old,str(dest/'sequential-before.py'),'exec'),original)
        reference=original['complete_analysis'](*args,**opts)
        sequential=complete_analysis(*args,**opts)
        check('unchanged_sequential_full_report',digest(reference)==digest(sequential))
        computed=complete_analysis(*args,**opts,aggregate_precompute=parallel.precompute)
        check('parallel_bit_identical_to_original',digest(reference)==digest(computed))
        from b1_analysis_contract import planned_family
        check('fixed_4600_family_unchanged',len(planned_family())==4600)
        check('frozen_denominators_retained',computed['frozen_denominators']==denominators)
        check('complete_23_groups',len(computed['fad_groups'])==len(GROUPS)==23)
        check('complete_2300_selected_holm_slots',computed['family_size']==2300 and len(computed['contrasts'])==2300)
        check('all_no_data_groups_preserved',any(x['status']=='NO_REGISTERED_SAMPLES' for x in computed['fad_groups']))
        binding=dict(scope='synthetic',tables=artifact(dest/'tables.json'),sources=sources,
            runtime=artifact(dest/'runtime.json'),parameters=dict(include_clip=True,frozen_denominators=denominators,seed=20261108,source_resamples=1000))
        cache=GroupCache(dest/'cache',binding=binding)
        try:
            stored=complete_analysis(*args,**opts,aggregate_cache=cache,aggregate_precompute=parallel.precompute)
            check('durable_parallel_report_identical',digest(reference)==digest(stored))
            unique=stored['unique_aggregate_cohorts']-1
            check('overlapping_memberships_once',cache.computed==unique)
        finally:cache.close()
        class NoPool:
            def __init__(self,*a,**k):raise AssertionError('Completed groups must not start a worker')
        actual_pool=parallel.ProcessPoolExecutor
        parallel.ProcessPoolExecutor=NoPool
        cache=GroupCache(dest/'cache',binding=binding)
        try:
            resumed=complete_analysis(*args,**opts,aggregate_cache=cache,aggregate_precompute=parallel.precompute)
            check('all_completed_reused_without_workers',cache.computed==0 and cache.reused==unique)
            check('resumed_full_report_identical',digest(reference)==digest(resumed))
        finally:cache.close();parallel.ProcessPoolExecutor=actual_pool
        # Construct a new partial fixture cache; original successful evidence stays intact.
        folders=sorted(p for p in (dest/'cache').iterdir() if p.is_dir())
        partial_root=dest/'partial-cache'
        clone_fixture_cache(dest/'cache',partial_root,folders[1:])
        cache=GroupCache(partial_root,binding=binding)
        try:
            resumed=complete_analysis(*args,**opts,aggregate_cache=cache,aggregate_precompute=parallel.precompute)
            check('only_missing_group_computed',cache.computed==1 and cache.reused==unique-1)
            check('partial_recovery_full_report_identical',digest(reference)==digest(resumed))
        finally:cache.close()
        corrupt=dest/'corrupt-cache'
        clone_fixture_cache(dest/'cache',corrupt,folders)
        damaged=next(corrupt.glob('*/result.json'))
        damaged.write_text(damaged.read_text()+' ')
        cache=GroupCache(corrupt,binding=binding);parallel.ProcessPoolExecutor=NoPool
        try:
            reject('corrupt_seal_refused_before_workers',lambda: complete_analysis(*args,**opts,
                aggregate_cache=cache,aggregate_precompute=parallel.precompute))
        finally:cache.close();parallel.ProcessPoolExecutor=actual_pool
        for workers in (0,5,True):
            reject('invalid_worker_bound_'+str(workers),lambda workers=workers:parallel.precompute(
                [],{}, {},frechet=frechet,include_clip=True,frozen_denominators=denominators,checkpoint=stop,cache=None,workers=workers))
        reject('noncanonical_fad_refused',lambda:parallel.precompute([],{}, {},frechet=lambda a,b:0.,
            include_clip=True,frozen_denominators=denominators,checkpoint=stop,cache=None))
        high=fixture(width=512,one_source=True)
        hargs=(high['manifest'],high['scores'],high['embeddings'],frechet)
        hreference=original['complete_analysis'](*hargs,**opts)
        hparallel=complete_analysis(*hargs,**opts,aggregate_precompute=parallel.precompute)
        check('rank_deficient_512d_report_bit_identical',digest(hreference)==digest(hparallel))
        check('implementation_unchanged_during_test',Path('scripts/v16/b1_selected_statistics.py').read_bytes()==before
              and all(artifact(p['path'])==p for p in sources))
        put(dest/'reference-report.json',reference);put(dest/'parallel-report.json',computed)
        result=dict(status='PASS',total=len(checks),passed=len(checks),checks=checks,
            report_sha256=digest(reference),new_model_calls=0,new_gpu_hours=0)
    except BaseException as exc:
        result=dict(status='FAIL',total=len(checks),passed=sum(r['passed'] for r in checks),checks=checks,
            error=redact(str(exc)),traceback=redact(traceback.format_exc()),new_gpu_hours=0)
        raise
    finally:
        put(dest/'result.json',dict(utc=now(),**result))
        record(ctx,"v16_"+label.replace("-","_"),[dest/'intent.json',dest/'result.json'],
               status=result['status'],split='synthetic',seed=20261109)
    print(json.dumps({k:v for k,v in result.items() if k!='checks'}))


if __name__=='__main__':main()
