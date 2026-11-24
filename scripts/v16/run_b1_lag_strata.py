"""Describe original lag flags only after all 1400 fixed samples complete."""
from common import *
import csv
import traceback
from b1_official_analysis import prepare_analysis
from b1_official_controller import RUN_ROOT,LOCAL_ROOT,verify_binding,committed_source,atomic_document
from b1_collected_evidence import verify_collection
from b1_lag_strata import original_flags,describe


def main():
    binding,pins,reader,completed=prepare_analysis()
    lock=(RUN_ROOT/'.controller.lock').open('a')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    dest=OUT/'b1-lag-strata';dest.mkdir(exist_ok=True)
    attempts=dest/'attempts';attempts.mkdir(exist_ok=True)
    number=len(list(attempts.iterdir()));attempt=attempts/f'{number:04d}';attempt.mkdir()
    sources=[committed_source('scripts/v16/'+n+'.py') for n in ('b1_lag_strata','run_b1_lag_strata')]
    ctx=launch('b1-lag-strata-'+str(number),__file__,parameters=dict(descriptive=True,model_calls=0,new_gpu_hours=0))
    result=None
    try:
        tables,evidence=verify_collection(LOCAL_ROOT/'campaign',LOCAL_ROOT/'scores',LOCAL_ROOT/'renders',
            scope='official_test',reader=reader)
        lagpath=OUT/'step0-summary/lag_diagnostics.csv'
        lagpin=artifact(lagpath)
        flags=original_flags(tables['manifest'],list(csv.DictReader(lagpath.open())))
        if len(flags)!=1400 or sum(flags.values())!=387:
            raise RuntimeError('Original cohort or lag flag count differs')
        put(attempt/'intent.json',dict(utc=now(),sources=sources,lag=lagpin,
            tables=artifact(LOCAL_ROOT/'campaign/tables.json'),completed=completed))
        def check():
            verify_binding(binding)
            if artifact(lagpath)!=lagpin or any(artifact(p['path'])!=p for p in sources):
                raise RuntimeError('Lag report evidence changed')
        from threadpoolctl import threadpool_limits
        from baseline_analysis import frechet
        with threadpool_limits(limits=2):
            report=describe(tables['manifest'],tables['scores'],tables['embeddings'],flags,frechet,
                scope='official_test',checkpoint=check)
        put(attempt/'report.json',report)
        text=['# B1 original lag-stratum diagnostics','',
            'All 1,400 samples retained: 387 flagged and 1,013 unflagged. These are descriptive comparisons, not a causal lag effect or a method-selection result.',
            '', 'All registered groups and branches, including absent cells, are retained in report.json. The original 4,600-slot Holm family is unchanged.',
            '', '| Stratum | Group | Samples | Sources |','|---|---|---:|---:|']
        text += [f"| {r['stratum']} | {r['group']} | {r['samples']} | {r['sources']} |" for r in report['groups']]
        text += ['',*['- '+s for s in report['limitations']]]
        (attempt/'report.md').write_text('\n'.join(text)+'\n')
        result=dict(utc=now(),status='COMPLETE',report=artifact(attempt/'report.json'),
            markdown=artifact(attempt/'report.md'),scientific_verdict=None,new_metrics=0,new_gpu_hours=0)
    except BaseException as exc:
        result=dict(utc=now(),status='FAIL',error=redact(str(exc)),traceback=redact(traceback.format_exc()),new_gpu_hours=0)
        raise
    finally:
        put(attempt/'result.json',result)
        record(ctx,'v16_b1_lag_strata_'+str(number),[attempt/'result.json'],status=result['status'],split='official_test',seed=20261108)
        fcntl.flock(lock,fcntl.LOCK_UN);lock.close()
    print(json.dumps(result))


if __name__=='__main__':main()
