"""Exercise the unchanged S2 entry point on invented tables in an isolated directory.

Only fixture IO/gate/scope boundaries are adapted. Statistics, immutable writes,
group-cache logic, parallel workers, seven rules and exports are the real code.
The complete real collection verifier is exercised separately without statistics.
"""
from contextlib import ExitStack
import json
from pathlib import Path
import tempfile
import time
from unittest.mock import patch

from common import OUT, artifact, now, read, redact
from close_validation import fresh


def main():
    import numpy as np
    import b1_official_analysis as entry
    import b1_complete_analysis as stats
    import b1_decision_rules as rules
    import b1_group_cache as groups
    from b1_analysis_contract import BRANCHES, required_keys
    from b1_collected_evidence import EvidenceReader
    from b1_official_controller import atomic_document
    import traceback
    root=OUT/'v19/s2-fixtures';root.mkdir(exist_ok=True)
    dest=root/f'{len(list(root.iterdir())):04d}';dest.mkdir()
    started=time.monotonic();cpu=time.process_time()
    fresh(dest/'intent.json',dict(utc=now(),scope='synthetic',source=artifact(__file__),
        official_scores_read=False,numerical_formula_changes=False))
    temp=Path(tempfile.mkdtemp(prefix='s2-fixture-',dir='.qa')).relative_to(Path('.')) if False else Path(tempfile.mkdtemp(prefix='s2-fixture-',dir='.qa'))
    try:
        rows=[dict(sample_id=f'synthetic-{i}-{v}',source_id=f'synthetic-{i}',
            scope='synthetic',group='Single' if v==0 else 'Double',
            attributes=['bright'] if v==0 else ['bright','comp'])
            for i in range(6) for v in range(2)]
        rng=np.random.default_rng(20261108);clean=rng.normal(size=(12,4))
        embeddings=[dict(sample_id=r['sample_id'],source_id=r['source_id'],branch=b,
            embedding=(clean[i]+np.array([0.0 if b in ('clean','B1-0') else .1,0,0,0])).tolist())
            for i,r in enumerate(rows) for b in (*BRANCHES,'clean')]
        scores=[]
        for sid,b,m in sorted(required_keys(rows)):
            value=(.6 if b=='B1-0' else .5) if m=='ssim' else 7.5 if m=='pq' else 1.0
            scores.append(dict(sample_id=sid,branch=b,metric=m,value=value))
        tables=dict(scope='synthetic',manifest=rows,scores=scores,embeddings=embeddings,
                    samples=12,sources=6)
        fixed=temp/'fixed';local=temp/'local';target=temp/'analysis'
        fixed.mkdir();(local/'campaign').mkdir(parents=True);target.mkdir()
        atomic_document(fixed/'binding.json',dict(fixture=True))
        atomic_document(local/'campaign/tables.json',tables)
        sources=[artifact(p['path']) for p in read(OUT/'b1-official-analysis/binding.json')['sources']]
        binding=dict(plan=dict(rows=rows))
        parameters=dict(seed=20261108,source_resamples=1000,threads=2,
            group_workers=4,threads_per_worker=2,scope='official_test',
            selection=False,new_metric_calls=0,new_gpu_hours=0)
        proposed=dict(sources=sources,controller_binding=artifact(fixed/'binding.json'),parameters=parameters)
        stale=json.loads(json.dumps(proposed))
        stale['sources'][1]['sha256']='0'*64
        atomic_document(target/'binding.json',stale)
        actual_stats=stats.complete_analysis;actual_rules=rules.evaluate_rules
        actual_cache=groups.GroupCache;collection_visits=[]
        def collection(*args,**kwargs):
            assert all(Path(p).resolve().is_relative_to(temp.resolve()) for p in args)
            collection_visits.append(True)
            return tables,dict(scope='synthetic',samples=12,sources=6,fixture_only=True)
        def analyze(*args,**kwargs):
            kwargs['scope']='synthetic'
            return actual_stats(*args,**kwargs)
        def decisions(report,**kwargs):
            return actual_rules(report,scope='synthetic')
        def cache(directory,*,binding):
            binding=dict(binding,scope='synthetic')
            return actual_cache(directory,binding=binding)
        def read_fixture(path):
            if path==temp/'step0-summary/result.json':
                return dict(parity=dict(status='PASS',samples=12,failed_by_metric={}),
                    status='PASS',ready_for_B1=True,samples=12,lag_flags=0,
                    vae_stochasticity=dict(path=str(temp/'stochasticity.json')))
            if path==str(temp/'stochasticity.json'):return dict(status='PASS')
            return read(path)
        with ExitStack() as stack:
            for name,value in dict(OUT=temp,RUN_ROOT=fixed,LOCAL_ROOT=local,DEST=target,
                prepare_analysis=lambda:(binding,sources,EvidenceReader(),[]),
                verify_binding=lambda value:None,verify_collection=collection,
                launch=lambda *a,**kw:dict(parameters=kw['parameters'],start=time.monotonic()),
                record=lambda *a,**kw:None,read=read_fixture).items():
                stack.enter_context(patch.object(entry,name,value))
            stack.enter_context(patch.object(stats,'complete_analysis',analyze))
            stack.enter_context(patch.object(rules,'evaluate_rules',decisions))
            stack.enter_context(patch.object(groups,'GroupCache',cache))
            try:entry.run()
            except RuntimeError as exc:
                assert str(exc)=='Immutable controller document differs'
            else:raise AssertionError('Stale fixture binding was accepted')
            assert not collection_visits
            assert not (target/'groups').exists()
            raw=(target/'binding.json').read_bytes()
            (target/'binding.json').write_bytes(raw.replace(b'0'*64,sources[1]['sha256'].encode()))
            assert read(target/'binding.json')==proposed
            result=entry.run()
        assert result['status']=='COMPLETE_PENDING_VISUAL_QA'
        analysis=read(target/'attempts/0001/analysis.json')
        decision=read(target/'attempts/0001/decisions.json')
        assert analysis['scope']=='synthetic' and analysis['family_size']==4600
        assert len(decision['groups'])==46 and decision['scientific_verdict'] is None
        assert len(analysis['fad_groups'])==len(analysis['guard_groups'])==23
        assert len(analysis['contrasts'])==4600
        assert len(collection_visits)==1
        outcome=dict(status='PASS',synthetic_samples=12,synthetic_sources=6,
            same_official_entrypoint=artifact('scripts/v16/b1_official_analysis.py'),
            stale_binding_refused_before_collection=True,checker_only_amendment_accepted=True,
            groups=23,holm_slots=4600,criterion_cells=322,
            unchanged_actual_statistics_and_parallel_workers=True,
            fixture_adaptations=['invented collection boundary','fixture gates and paths',
                                 'synthetic scope wrappers','launch/registry logging in fixture'],
            official_collection_verifier_tested_separately=True,
            result=result,fixture_directory=str(temp),exports=result['exports'],
            official_scores_read=False,official_attempts_added=0,new_gpu_hours=0)
    except BaseException as exc:
        outcome=dict(status='FAIL',error=redact(str(exc)),traceback=redact(traceback.format_exc()),
            fixture_directory=str(temp),official_attempts_added=0,new_gpu_hours=0)
    outcome.update(utc=now(),wall_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu)
    fresh(dest/'result.json',outcome)
    print(json.dumps({k:v for k,v in outcome.items() if k not in ('result','exports','traceback')}))
    if outcome['status']!='PASS':raise SystemExit(1)


if __name__=='__main__':main()
