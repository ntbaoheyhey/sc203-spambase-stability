"""Analyze a complete frozen selected pass; never evaluate new audio."""
import fcntl
import json
import traceback
from common import OUT, artifact, launch, now, read, record, redact, stop
from b1_official_controller import atomic_document, committed_source, digest
from b1_official_freeze import OfficialFreeze
from b1_official_analysis import prepare_analysis
from b1_collected_evidence import EvidenceReader, verify_collection

ROOT=OUT/'b1-selected-test'
LOCAL=OUT/'local-only/b1-selected-test'
DEST=OUT/'b1-selected-analysis'
MODULES=('b1_selected_analysis','b1_selected_contract','b1_selected_aggregates',
    'b1_selected_statistics','b1_selected_rules','b1_selected_report','b1_selected_group_cache',
    'b1_selected_parallel')


def collect(frozen, reader):
    fixed=OUT/'local-only/b1-official-fixed'
    tables,evidence=verify_collection(fixed/'campaign',fixed/'scores',fixed/'renders',
        scope='official_test',reader=reader)
    if tables['manifest']!=frozen.rows:raise RuntimeError('Selected and fixed manifests differ')
    collection_pin=artifact(ROOT/'collection.json');collection=reader.document(collection_pin)
    if (collection['scope']!='official_test' or collection['freeze']!=frozen.pin or
            collection['samples']!=1400 or collection['sources']!=200 or
            collection['manifest_sha256']!=digest(frozen.rows) or len(collection['results'])!=1400):
        raise RuntimeError('Complete selected collection tied to frozen selection required')
    expected_paths=[str(LOCAL/'samples'/(r['sample_id']+'.json')) for r in frozen.rows]
    if [p['path'] for p in collection['results']]!=expected_paths:
        raise RuntimeError('Selected sample roster/order differs from frozen manifest')
    completed=[]
    for p in sorted((ROOT/'attempts').glob('*/result.json')):
        saved=reader.document(artifact(p))
        if saved['status']=='SELECTED_SCORES_COMPLETE_ANALYSIS_PENDING':
            if (saved['collection']!=collection_pin or saved['samples']!=1400 or
                    saved['sources']!=200 or saved['selected_test_passes']!=1):
                raise RuntimeError('Completed selected receipt differs')
            completed.append(artifact(p))
    if not completed:raise RuntimeError('No completed selected scoring attempt')
    runtime=reader.document(artifact(ROOT/'runtime.json'))
    scorer=read(OUT/'b1-official-fixed/runtime.json')['scorer']
    if runtime!={'scorer':scorer,'freeze':frozen.pin}:
        raise RuntimeError('Selected runtime is not canonical or freeze differs')
    from b1_selected_evidence import verify_sample
    exporter=read(fixed/'renders/binding.json')['sources']['scripts/v16/b1_execution.py']
    for row,pin in zip(frozen.rows,collection['results']):
        stop();saved=reader.document(pin)
        if reader.document(artifact(LOCAL/'samples'/(row['sample_id']+'-complete.json')))!={'result':pin}:
            raise RuntimeError('Selected sample completion seal differs')
        desc=row['audio']['clean']
        spec=dict(source_sha256=desc['sha256'],support_frames=1320960,sample_rate=44100,
            channels=2,subtype='PCM_16',exporter=exporter)
        clean=reader.document(artifact(fixed/'renders/references'/digest(spec)/'result.json'))['audio']
        verify_sample(saved,row,frozen.pin,scorer,LOCAL/'renders/selected'/row['sample_id']/'result.json',
            [LOCAL/'scores',fixed/'scores'],clean,reader=reader)
        tables['scores'].extend(dict(sample_id=row['sample_id'],branch='B1-selected',metric=k,value=v)
            for k,v in saved['scores'].items())
        tables['embeddings'].append(dict(sample_id=row['sample_id'],source_id=row['source_id'],
            branch='B1-selected',embedding=saved['embedding']))
    tables['selected_collection']=collection_pin;tables['freeze']=frozen.pin
    return tables,dict(fixed=evidence,selected=collection_pin,completed_attempts=completed,
        selected_runtime=artifact(ROOT/'runtime.json'),freeze=frozen.pin)


def run():
    stop();frozen=OfficialFreeze()
    binding,_,reader,_=prepare_analysis()
    sources=[committed_source('scripts/v16/'+n+'.py') for n in MODULES]
    # Analysis implementations must already be part of the pre-test freeze.
    if any(p not in frozen.value['implementations'] for p in sources):
        raise RuntimeError('Selected analysis recipe must be frozen before test scoring')
    locks=[]
    try:
        for p in (OUT/'b1-official-fixed/.controller.lock',ROOT/'.lock'):
            lock=p.open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(lock)
        tables,evidence=collect(frozen,reader)
        DEST.mkdir(exist_ok=True);attempts=DEST/'attempts';attempts.mkdir(exist_ok=True)
        number=len(list(attempts.iterdir()));attempt=attempts/f'{number:04d}';attempt.mkdir()
        ctx=launch('selected-analysis-'+str(number),__file__,parameters=dict(
            scope='official_test',new_metrics=0,new_gpu_hours=0,source_resamples=1000,
            seed=20261108,selected_holm_slots=2300,fixed_holm_slots_unchanged=4600,
            group_workers=4,threads_per_worker=2))
        atomic_document(attempt/'intent.json',dict(utc=now(),sources=sources,
            collection=evidence,parameters=ctx['parameters']))
        result=None;cache=None
        try:
            import platform
            import importlib.metadata
            from threadpoolctl import threadpool_limits
            from b1_selected_statistics import complete_analysis
            from b1_selected_rules import evaluate_rules
            from b1_selected_report import export_report
            from b1_selected_group_cache import GroupCache
            from b1_selected_parallel import precompute
            from baseline_analysis import frechet
            atomic_document(DEST/'tables.json',tables)
            atomic_document(DEST/'statistical-runtime.json',dict(python=platform.python_version(),
                machine=platform.machine(),threads=2,group_workers=4,threads_per_worker=2,
                packages={n:importlib.metadata.version(n)
                    for n in ('numpy','scipy','matplotlib')}))
            denominators=frozen.value['denominators']
            cache=GroupCache(DEST/'groups',binding=dict(scope='official_test',
                tables=artifact(DEST/'tables.json'),sources=[*sources,frozen.pin],
                runtime=artifact(DEST/'statistical-runtime.json'),parameters=dict(
                    include_clip=True,frozen_denominators=denominators,seed=20261108,source_resamples=1000)))
            def checkpoint():
                frozen.verify()
                if any(artifact(p['path'])!=p for p in sources):raise RuntimeError('Analysis source changed')
            with threadpool_limits(limits=2):
                report=complete_analysis(tables['manifest'],tables['scores'],tables['embeddings'],
                    frechet,scope='official_test',include_clip=True,frozen_denominators=denominators,
                    checkpoint=checkpoint,aggregate_cache=cache,aggregate_precompute=precompute)
            atomic_document(attempt/'collection-evidence.json',evidence)
            report.update(verified_collection=artifact(attempt/'collection-evidence.json'),
                verified_selected_freeze=frozen.pin)
            decisions=evaluate_rules(report,scope='official_test')
            atomic_document(attempt/'analysis.json',report);atomic_document(attempt/'decisions.json',decisions)
            exports=export_report(attempt/'report',report,decisions,tables);checkpoint()
            result=dict(status='COMPLETE_PENDING_VISUAL_QA',analysis=artifact(attempt/'analysis.json'),
                decisions=artifact(attempt/'decisions.json'),exports=exports,
                scientific_verdict=decisions['scientific_verdict'],new_metrics=0,new_gpu_hours=0)
        except BaseException as exc:
            result=dict(status='FAIL',error=redact(str(exc)),traceback=redact(traceback.format_exc()),
                scientific_verdict=None,new_metrics=0,new_gpu_hours=0)
            raise
        finally:
            if cache is not None:
                result.update(groups_computed=cache.computed,groups_reused=cache.reused);cache.close()
            result['utc']=now();atomic_document(attempt/'result.json',result)
            record(ctx,'v16_selected_analysis_'+str(number),[attempt/'intent.json',attempt/'result.json'],
                status=result['status'],split='official_test',seed=20261108)
        return result
    finally:
        for lock in reversed(locks):fcntl.flock(lock,fcntl.LOCK_UN);lock.close()


if __name__=='__main__':print(json.dumps(run()))
