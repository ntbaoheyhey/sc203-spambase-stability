"""Test BLAS thread-count sensitivity on eight locked baseline audit samples."""
from common import *
import csv
import numpy as np
from threadpoolctl import threadpool_limits, threadpool_info
from upstream_runtime import MEL


def main():
    ctx=launch('parity-thread-probe',__file__,parameters=dict(
        sample_count=8,threads=[1,2,4],new_methods_scored=False,
        relative_tolerance=1e-6,absolute_floor=1e-12,
        purpose='Unmodified upstream arithmetic with controlled BLAS worker counts'))
    guard=mutex('parity-thread-probe');dest=OUT/'parity-thread-probe';dest.mkdir()
    light=OUT/'local-only/run1400_handoff_light'
    manifest=light/'manifest1400.csv';score=light/'raw_metrics/evaluation/per_sample.csv'
    selected=sorted(list(csv.DictReader(manifest.open(encoding='utf-8-sig'))),
        key=lambda r:hashlib.sha256((r['sample_id']+'v16-parity').encode()).hexdigest())[:8]
    expected={(r['sample_id'],r['branch']):float(r['value']) for r in
        csv.DictReader(score.open(encoding='utf-8-sig')) if r['metric']=='kl_x1000'}
    put(dest/'intent.json',dict(parameters=ctx['parameters'],manifest=artifact(manifest),scores=artifact(score),
        sample_ids=[r['sample_id'] for r in selected],
        runtime=[{k:r.get(k) for k in ['user_api','internal_api','version','architecture','num_threads']} for r in threadpool_info()]))
    checks=[]
    for row in selected:
        sid=row['sample_id'];original=read(OUT/'step0'/f'{sid}-result.json')
        root=OUT/f"local-only/run1400-wavs-sdkfix/k{int(row['execution_shard'])+1}/audio"
        paths={b:root/f'{sid}_{b}.wav' for b in ['input','vae','sonicmaster','clean']}
        assert all(sha(p)==original['audio'][b]['sha256'] for b,p in paths.items())
        for threads in [1,2,4]:
            stop()
            with threadpool_limits(limits=threads):
                m={b:MEL['get_log_mel'](str(p)) for b,p in paths.items()}
                for b in ['input','vae','sonicmaster']:
                    value=float(MEL['compute_kl'](m[b],m['clean'])*1000)
                    target=expected[sid,b];tol=max(abs(target)*1e-6,1e-12)
                    checks.append(dict(sample_id=sid,branch=b,threads=threads,actual=value,
                        expected=target,error=abs(value-target),tolerance=tol,passed=abs(value-target)<=tol))
        print(json.dumps(dict(completed=len(checks)//9,expected=8)),flush=True)
    put(dest/'checks.json',checks)
    results=[dict(threads=n,checks=sum(c['threads']==n for c in checks),
        failures=sum(c['threads']==n and not c['passed'] for c in checks),
        max_abs_error=max(c['error'] for c in checks if c['threads']==n)) for n in [1,2,4]]
    result=dict(utc=now(),status='DIAGNOSTIC_COMPLETE',results=results,samples=8,
        new_methods_scored=False,gate_changed=False,
        limitation='Eight-sample diagnostic cannot replace the required50-sample parity audit.')
    put(dest/'result.json',result)
    record(ctx,'v16_parity_thread_probe',[dest/'intent.json',dest/'checks.json',dest/'result.json'],status=result['status'],split='official_test')
    print(json.dumps(result),flush=True)


if __name__=='__main__':main()
