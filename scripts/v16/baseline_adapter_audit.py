"""Validate the in-memory scorer against the unchanged file scorer on baselines.

This checks a new possible source of drift, not a new method or relaxed gate.
Original external parity failures remain authoritative.
"""
from common import *
import csv
import importlib.metadata
import platform
import numpy as np
import soundfile as sf
from threadpoolctl import threadpool_limits, threadpool_info
from upstream_runtime import MEL, CONTROL, logmel, attributes


def main():
    ctx=launch('baseline-adapter-audit',__file__,parameters=dict(
        samples=50,selection='original v16-parity IDs',threads=1,
        direct_mel_repeatability='bitwise',adapter_mel_equality='bitwise',
        external_relative_tolerance=1e-6,absolute_floor=1e-12,
        new_methods_scored=False,gate_changed=False))
    guard=mutex('baseline-adapter-audit');limits=threadpool_limits(limits=1)
    dest=OUT/'baseline-adapter-audit';dest.mkdir()
    light=OUT/'local-only/run1400_handoff_light'
    rows={r['sample_id']:r for r in csv.DictReader((light/'manifest1400.csv').open())}
    selected=read(OUT/'step0/intent.json')['parity_ids'];assert len(selected)==50
    expected={(r['sample_id'],r['branch'],r['metric']):float(r['value']) for r in
        csv.DictReader((light/'raw_metrics/evaluation/per_sample.csv').open(encoding='utf-8-sig'))}
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],sample_ids=selected,
        manifest=artifact(light/'manifest1400.csv'),scorer=artifact('scripts/v16/upstream_runtime.py'),
        upstream=artifact('vendor/sonicmaster/evaluation/extract_kl_ssim_mass.py'),
        runtime=dict(python=platform.python_version(),machine=platform.machine(),
            packages={k:importlib.metadata.version(k) for k in ['numpy','scipy','librosa','soundfile','scikit-image']},
            threadpools=[{k:r.get(k) for k in ['user_api','internal_api','version','architecture','num_threads']} for r in threadpool_info()])))
    records=[]
    for sid in selected:
        stop();row=rows[sid];pins=read(OUT/'step0'/f'{sid}-result.json')['audio']
        waves={};direct={};checks=[]
        for b in ['input','vae','sonicmaster','clean']:
            p=Path(pins[b]['path']);assert sha(p)==pins[b]['sha256'],'H9 hash mismatch'
            waves[b],sr=sf.read(p,always_2d=True,dtype='float64');assert sr==44100
            direct[b]=MEL['get_log_mel'](str(p))
            repeat=MEL['get_log_mel'](str(p));adapted=logmel(waves[b])
            checks.append(dict(branch=b,check='repeatable_mel',passed=np.array_equal(direct[b],repeat),
                max_abs_error=float(np.max(abs(direct[b]-repeat)))))
            checks.append(dict(branch=b,check='adapter_mel',passed=np.array_equal(direct[b],adapted),
                max_abs_error=float(np.max(abs(direct[b]-adapted)))))
        ext=[]
        for b in ['input','vae','sonicmaster']:
            scores=dict(ssim=float(MEL['compute_ssim'](direct[b],direct['clean'])),
                kl_x1000=float(MEL['compute_kl'](direct[b],direct['clean'])*1000))
            via_adapter=attributes(waves[b],waves['clean'],row['degradations_specifics'].split(';'))
            full=CONTROL['evaluate_sample'](waves['clean'].mean(1),waves['input'].mean(1),
                waves[b].mean(1),row['degradations_specifics'].split(';'),waves['clean'],waves['input'],waves[b])
            for attr,rec in full.items():
                key=('cosine_abs_error_after' if attr in ['mic','xband'] else
                     'msd_abs_error_after' if attr in ['small','big','mix','real'] else 'abs_error_after')
                value=float(rec[key])*(1000 if attr=='clip' else 1)
                checks.append(dict(branch=b,check='adapter_attribute_'+attr,
                    passed=value==via_adapter[attr],max_abs_error=abs(value-via_adapter[attr])))
                scores[attr]=value
            for metric,actual in scores.items():
                target=expected[sid,b,metric];err=abs(actual-target);tol=max(abs(target)*1e-6,1e-12)
                ext.append(dict(branch=b,metric=metric,actual=actual,expected=target,
                    abs_error=err,tolerance=tol,passed=err<=tol))
        rec=dict(sample_id=sid,source_id=row['source_id'],checks=checks,external_checks=ext,
            inputs=[pins[b] for b in pins]);put(dest/(sid+'.json'),rec);records.append(rec)
        if len(records)%10==0:print(json.dumps(dict(completed=len(records),expected=50)),flush=True)
    allchecks=[c for r in records for c in r['checks']];external=[c for r in records for c in r['external_checks']]
    result=dict(utc=now(),status='DIAGNOSTIC_COMPLETE',samples=len(records),
        adapter_repeatability_status='PASS' if all(c['passed'] for c in allchecks) else 'FAIL',
        internal_checks=len(allchecks),internal_failures=sum(not c['passed'] for c in allchecks),
        external_status='PASS' if all(c['passed'] for c in external) else 'FAIL',
        external_checks=len(external),external_failures=sum(not c['passed'] for c in external),
        external_failures_by_metric={m:sum(not c['passed'] for c in external if c['metric']==m)
            for m in sorted({c['metric'] for c in external})},
        external_max_KLx1000_abs_error=max(c['abs_error'] for c in external if c['metric']=='kl_x1000'),
        new_methods_scored=False,gate_changed=False,
        limitation='Same-runtime adapter equivalence does not clear cross-runtime parity or prove the cause of original differences.')
    put(dest/'result.json',result)
    record(ctx,'v16_baseline_adapter_audit',[dest/'intent.json',dest/'result.json'],
        metrics=[dest/(sid+'.json') for sid in selected],status=result['status'],split='official_test')
    print(json.dumps(result),flush=True)


if __name__=='__main__':main()
