"""Continue authorized local stages once; never retry, submit remotely or finalize."""
from common import *
import sys
import traceback

PYTHON='.qa/v14-device/bin/python'
DEADLINE='2026-11-09T00:00:00'


def guard():
    stop()
    assert now()<DEADLINE,'Authorized session deadline reached'


def verified_status(path,status,expected=None):
    r=read(path)
    assert r['status']==status,(str(path),r['status'],r.get('reason'))
    if expected is not None:assert r['completed']==expected
    return artifact(path)


def start(name,script,args=()):
    guard()
    command=[PYTHON,'scripts/v15/run_logged.py',name,PYTHON,'-u','scripts/v15/'+script,*args]
    environment=dict(os.environ,PYTHONPATH='src',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',
                     MKL_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',PYTHONUNBUFFERED='1')
    receipt=OUT/(name+'-dispatch-intent.json')
    put(receipt,{'utc':now(),'command':command,'script':artifact('scripts/v15/'+script),
                 'network':False,'no_retry':True})
    log=OUT/(name+'-dispatch.log')
    stream=log.open('x')
    process=subprocess.Popen(['caffeinate','-i','-s',*command],env=environment,stdout=stream,stderr=subprocess.STDOUT)
    put(OUT/(name+'-dispatch.json'),{'utc':now(),'pid':process.pid,'command':command,
                                  'script':artifact('scripts/v15/'+script),'intent':artifact(receipt)})
    return process,stream


def finish(job,name):
    process,stream=job
    while process.poll() is None:
        # Child work units have their own STOP/deadline checks; do not send signals.
        time.sleep(10)
    stream.close()
    assert process.returncode==0,(name,process.returncode)
    r=read(OUT/(name+'-result.json'));assert r['returncode']==0


def main():
    ctx=launch('r2-continuation','scripts/v15/r2_continuation.py',device='local-controller')
    singleton=mutex('r2-continuation')
    result={'utc':now(),'status':'running','network':False,'auto_retry':False,'final_z':False,'stages':[]}
    try:
        # Join the existing s2 wrapper. It is never relaunched by this controller.
        pending=OUT/'mps-shard-s2-wrapper-result.json'
        while not pending.exists():
            guard()
            failed=list((OUT/'mps-shard-s2').glob('result-*.json'))
            if failed:assert all(read(p)['status']=='inference_complete_pending_metrics' for p in failed)
            time.sleep(10)
        assert read(pending)['returncode']==0
        result['stages'].append(verified_status(OUT/'mps-shard-s2/completion.json','inference_complete_pending_metrics',237))
        finish(start('mps-shard-s1-wrapper','mps_shard.py',['--shard','1']),'mps-shard-s1-wrapper')
        result['stages'].append(verified_status(OUT/'mps-shard-s1/completion.json','inference_complete_pending_metrics',237))
        finish(start('original-clap-preflight-wrapper','check_original_clap.py'),'original-clap-preflight-wrapper')
        result['stages'].append(verified_status(OUT/'original-clap-preflight/result.json','PASS'))
        finish(start('r2-alt-score-wrapper','score_r2_alt.py'),'r2-alt-score-wrapper')
        result['stages'].append(verified_status(OUT/'r2-alt-cpu-metrics/result.json','complete',474))
        # Distinct worker types, one CPU slot each, only after MPS releases both.
        analysis=start('r2-alt-analysis-wrapper','continue_analysis.py',['--slot','2'])
        p1=start('p1-full-score-wrapper','score_p1_full.py')
        finish(p1,'p1-full-score-wrapper')
        result['stages'].append(verified_status(OUT/'p1-full-cpu-metrics/result.json','complete',329))
        finish(analysis,'r2-alt-analysis-wrapper')
        r2_summary=OUT/'r2-alt-analysis-adapter/r2-analysis/summary.json'
        assert read(r2_summary)['n_sources']==474
        result['stages'].append(artifact(r2_summary))
        finish(start('p1-full-statistics-wrapper','analyze_p1_full.py',['--slot','1']),'p1-full-statistics-wrapper')
        result['stages'].append(verified_status(OUT/'p1-full-statistics/result.json','complete'))
        result.update(status='complete_pending_agent_review',next='Review table verdicts/P1 gate; update reports and handoff; no automatic test83 or Final Z')
    except BaseException as error:
        result.update(status='blocked',error_type=type(error).__name__,reason=redact(str(error)),traceback=redact(traceback.format_exc()),
                      next='Inspect preserved stage evidence; do not automatically retry')
    finally:
        result.update(utc_finished=now(),wall_s=time.monotonic()-ctx['start'])
        put(OUT/'r2-continuation-result.json',result)
        record(ctx,'v15_r2_continuation',[OUT/'r2-continuation-result.json'],status=result['status'])
    print(json.dumps({k:v for k,v in result.items() if k!='traceback'}),flush=True)


if __name__=='__main__':main()
