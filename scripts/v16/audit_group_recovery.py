"""Interrupted aggregate recovery on constructed scalar/embedding tables only."""
import copy
import importlib.util
import json
import subprocess
import traceback
from common import *


def main():
    ctx=launch('aggregate-group-recovery',__file__,parameters=dict(scope='synthetic',
        seed=20261108,embedding_dimensions=4,source_resamples=1000,
        model_calls=0,official_audio_reads=0))
    dest=OUT/'aggregate-group-recovery';dest.mkdir()
    pins=[artifact('scripts/v16/'+n+'.py') for n in ('b1_group_cache','b1_complete_analysis',
        'b1_analysis_contract','b1_aggregate_statistics','baseline_analysis','audit_group_recovery')]
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],sources=pins))
    checks=[];result={};cache=None
    def check(name,passed):
        checks.append(dict(name=name,passed=bool(passed)))
        if not passed:raise AssertionError(name)
    def reject(name,fn):
        try:fn()
        except (ValueError,RuntimeError,BlockingIOError):check(name,True)
        else:check(name,False)
    try:
        import numpy as np
        from threadpoolctl import threadpool_limits
        from b1_analysis_contract import BRANCHES,required_keys
        from b1_complete_analysis import complete_analysis
        from b1_group_cache import GroupCache
        from b1_collected_evidence import digest
        from baseline_analysis import frechet
        limits=threadpool_limits(limits=1)
        rows=[dict(sample_id=f'synthetic-{i}_{v}',source_id=f'synthetic-{i}',scope='synthetic',
            group='Single' if v==0 else 'Double',attributes=['bright'] if v==0 else ['bright','comp'])
            for i in range(6) for v in range(2)]
        rng=np.random.default_rng(20261108);clean=rng.normal(size=(12,4))
        emb=[dict(sample_id=r['sample_id'],source_id=r['source_id'],branch=b,
            embedding=(clean[i]+(.1 if b=='B1-0' else .2 if b!='clean' else 0)).tolist())
            for i,r in enumerate(rows) for b in (*BRANCHES,'clean')]
        scores=[dict(sample_id=sid,branch=b,metric=m,value=(.6 if b=='B1-0' else .5)
            if m=='ssim' else 7.5 if m=='pq' else 1.) for sid,b,m in sorted(required_keys(rows))]
        tables=dict(scope='synthetic',manifest=rows,scores=scores,embeddings=emb)
        put(dest/'tables.json',tables);put(dest/'runtime.json',dict(numpy=np.__version__,threads=1))
        binding=dict(scope='synthetic',tables=artifact(dest/'tables.json'),sources=pins,
            runtime=artifact(dest/'runtime.json'),parameters=dict(include_clip=False,seed=20261108,source_resamples=1000))
        old=dest/'original_complete_analysis.py'
        old.write_bytes(subprocess.check_output(['git','show','f5d79321:scripts/v16/b1_complete_analysis.py']))
        spec=importlib.util.spec_from_file_location('original_complete',old)
        mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
        expected=mod.complete_analysis(rows,scores,emb,frechet,scope='synthetic',include_clip=False)
        class InterruptedCache(GroupCache):
            def get_or_compute(self,ids,calculate):
                if self.computed==1:raise InterruptedError('Injected interruption after first durable group')
                return super().get_or_compute(ids,calculate)
        cache=InterruptedCache(dest/'groups',binding=binding)
        try:complete_analysis(rows,scores,emb,frechet,scope='synthetic',include_clip=False,aggregate_cache=cache)
        except InterruptedError:check('interrupted_after_one_durable_group',cache.computed==1)
        else:check('interruption_observed',False)
        cache.close();cache=GroupCache(dest/'groups',binding=binding)
        reject('competing_writer_refused',lambda:GroupCache(dest/'groups',binding=binding))
        resumed=complete_analysis(rows,scores,emb,frechet,scope='synthetic',include_clip=False,aggregate_cache=cache)
        check('resumed_report_matches_original_bit_for_bit',resumed==expected)
        check('durable_group_reused',cache.reused==1 and cache.computed>=1)
        cache.close();cache=GroupCache(dest/'groups',binding=binding)
        again=complete_analysis(rows,scores,emb,frechet,scope='synthetic',include_clip=False,aggregate_cache=cache)
        check('full_reopen_uses_only_cached_groups',again==expected and cache.computed==0 and cache.reused>=2)
        wrong=copy.deepcopy(scores);wrong[0]['value']+=1
        reject('changed_in_memory_scores_refused',lambda:complete_analysis(rows,wrong,emb,frechet,
            scope='synthetic',include_clip=False,aggregate_cache=cache))
        reject('changed_clip_policy_refused',lambda:complete_analysis(rows,scores,emb,frechet,
            scope='synthetic',include_clip=True,aggregate_cache=cache))
        table=dest/'tables.json';raw=table.read_bytes();table.write_text('{}')
        reject('changed_input_hash_refused',cache.verify_inputs);table.write_bytes(raw)
        one=next((dest/'groups').glob('*/result.json'));raw=one.read_bytes();saved=read(one)
        saved['value'][1]['sonicmaster']+=1;saved['value_sha256']=digest(saved['value'])
        one.write_text(json.dumps(saved));ids=saved['request']['sample_ids']
        reject('rehashed_corruption_refused_by_completion_seal',lambda:cache.get_or_compute(ids,lambda:None))
        one.write_bytes(raw)
        check('all_5750_means_and_4600_slots_preserved',len(resumed['means'])==5750 and len(resumed['contrasts'])==4600)
        check('sources_unchanged',all(artifact(p['path'])==p for p in pins))
        put(dest/'resumed_report.json',resumed)
        result=dict(status='PASS',new_official_scores=0,model_calls=0,new_gpu_hours=0,
            limitation='Constructed tables only; official successful analysis path remains untested')
    except BaseException as exc:
        result=dict(status='FAIL',error=redact(str(exc)),traceback=redact(traceback.format_exc()),new_gpu_hours=0)
    finally:
        if cache is not None:cache.close()
        result.update(utc=now(),checks=checks,passed=sum(c['passed'] for c in checks),total=len(checks))
        put(dest/'result.json',result)
        record(ctx,'v16_aggregate_group_recovery',[dest/'intent.json',dest/'result.json'],
            status=result['status'],split='synthetic',seed=20261108)
    print(json.dumps(result))
    if result['status']!='PASS':raise RuntimeError('Aggregate recovery audit failed')


if __name__=='__main__':main()
