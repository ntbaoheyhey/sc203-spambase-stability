"""Pre-experiment baseline controls under the explicitly authorized amendment."""
import csv
import json
import os
import time
import traceback
from collections import Counter
from pathlib import Path
from common import OUT, artifact, launch, now, put, read, record, redact, stop
from b1_authorized_protocol import authorization


def main():
    approved = authorization()  # Before any model import or audio read.
    ctx = launch('canonical-runtime-audit-v2', __file__, parameters=dict(
        seed=20261108, threads=2, samples=50, branches=['input','vae','sonicmaster'],
        new_B1_scores=0, new_gpu_hours=0, causal_reason='User-approved canonical runtime activation'))
    dest = OUT / 'canonical-runtime-audit-v2'; dest.mkdir()
    paths = ['scripts/v16/' + n + '.py' for n in (
        'audit_canonical_runtime','b1_streaming_scores','upstream_runtime',
        'pq_baseline_audit','b1_clap_runtime','b1_transfer')]
    paths += ['vendor/sonicmaster/evaluation/' + n + '.py' for n in (
        'extract_kl_ssim_mass','evaluate_control_multiple_degs_mass')]
    pins = [artifact(p) for p in paths]
    selected = read(OUT / 'step0/intent.json')['parity_ids']
    assert len(selected) == len(set(selected)) == 50
    rows = {r['sample_id']:r for r in read(OUT/'official-execution-preflight-v2/test_manifest.json')['rows']}
    light = OUT/'local-only/run1400_handoff_light'
    expected = {(r['sample_id'],r['branch'],r['metric']):float(r['value']) for r in
        csv.DictReader((light/'raw_metrics/evaluation/per_sample.csv').open(encoding='utf-8-sig'))}
    for line in (light/'raw_metrics/fad_pq/pq_records.jsonl').read_text().splitlines():
        r=json.loads(line);expected[r['sample_id'],r['branch'],'pq']=float(r['scores']['PQ'])
    put(dest/'intent.json',dict(utc=now(),authorization=approved['authorization'],
        parameters=ctx['parameters'],sources=pins,sample_ids=selected,
        manifest=artifact(OUT/'official-execution-preflight-v2/test_manifest.json'),
        baseline_inputs=[artifact(light/'raw_metrics/evaluation/per_sample.csv'),
            artifact(light/'raw_metrics/fad_pq/pq_records.jsonl')],
        external_support='original branch lengths; common-prefix controls separate',
        original_failures=approved['original']))
    controls=[];records=[];result={}
    def check(name, passed, **detail):
        controls.append(dict(name=name,passed=bool(passed),**detail))
    try:
        import torch
        import numpy as np
        import soundfile as sf
        from threadpoolctl import threadpool_limits
        from b1_streaming_scores import numeric_runtime
        from b1_clap_runtime import load_clap_v2
        from pq_baseline_audit import prepare_model
        from upstream_runtime import scalar, logmel, MEL
        from sonic_panel.metrics import mono_48k
        limits=threadpool_limits(limits=2);torch.set_num_threads(2);torch.manual_seed(20261108)
        os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1')
        predictor,pq=prepare_model();clap,clap_pin=load_clap_v2()
        runtime=numeric_runtime()
        put(dest/'runtime.json',dict(numeric=runtime,pq=pq,clap=clap_pin))
        for i,sid in enumerate(selected):
            row=rows[sid];waves={}
            for branch,pin in row['audio'].items():
                stop()
                wanted=dict(path=pin['path'],sha256=pin['sha256'])
                if artifact(pin['path'])!=wanted:raise RuntimeError('H9 baseline hash mismatch')
                waves[branch],sr=sf.read(pin['path'],dtype='float64',always_2d=True)
                if sr!=44100 or waves[branch].shape!=(pin['original_frames'],2):
                    raise RuntimeError('Original format mismatch')
            for branch in ('input','vae','sonicmaster'):
                actual=scalar(waves[branch],waves['clean'],row['attributes'])
                actual['pq']=float(predictor.forward([dict(path=row['audio'][branch]['path'])])[0]['PQ'])
                checks=[]
                for metric,value in actual.items():
                    target=expected[sid,branch,metric];err=abs(value-target)
                    checks.append(dict(metric=metric,actual=value,expected=target,abs_error=err,
                        passed=err<=max(abs(target)*1e-6,1e-12)))
                records.append(dict(sample_id=sid,source_id=row['source_id'],branch=branch,checks=checks))
                if i==0 and branch in ('input','sonicmaster'):
                    prefix=waves[branch][:1320960];clean=waves['clean'][:1320960]
                    a=scalar(prefix,clean,row['attributes']);b=scalar(prefix,clean,row['attributes'])
                    check(branch+'_common_prefix_scalar_repeat',a==b)
                    identity=scalar(prefix,prefix,row['attributes'])
                    check(branch+'_identity',abs(identity['ssim']-1)<1e-12 and
                        abs(identity['kl_x1000'])<1e-8 and
                        all(abs(identity[k])<1e-12 for k in row['attributes']),values=identity)
                    check(branch+'_upstream_mel_file_adapter',np.array_equal(
                        logmel(waves[branch]),MEL['get_log_mel'](row['audio'][branch]['path'])))
                    path=dest/(branch+'-common-prefix-control.wav')
                    sf.write(path,prefix,44100,subtype='PCM_16')
                    aa=predictor.forward([dict(path=str(path))])[0]
                    bb=predictor.forward([dict(path=str(path))])[0]
                    check(branch+'_common_prefix_PQ_repeat',aa==bb)
                    signal=mono_48k(prefix.astype(np.float32).T)
                    ea=np.asarray(clap(signal));eb=np.asarray(clap(signal))
                    check(branch+'_common_prefix_CLAP_repeat',np.array_equal(ea,eb),
                        maximum_absolute_error=float(np.max(abs(ea-eb))))
                    check(branch+'_PCM_identity',np.array_equal(sf.read(path,dtype='float64')[0],prefix))
                    # Baseline control audio retained locally, never a B1 output.
            for pin in row['audio'].values():
                if artifact(pin['path'])!={'path':pin['path'],'sha256':pin['sha256']}:
                    raise RuntimeError('Baseline changed during audit')
            put(dest/(sid+'.json'),records[-3:])
            if (i+1)%5==0:print(json.dumps(dict(phase='canonical_baseline_audit',completed=i+1,total=50)),flush=True)
        check('numerical_runtime_unchanged',numeric_runtime()==runtime)
        check('sources_unchanged',all(artifact(p['path'])==p for p in pins))
        failures=Counter(c['metric'] for r in records for c in r['checks'] if not c['passed'])
        check('no_new_unapproved_metric_discrepancy',set(failures)<={'kl_x1000','pq'},failures=dict(failures))
        put(dest/'controls.json',controls)
        result=dict(status='PASS_CANONICAL_CONTROLS_EXTERNAL_DEVIATIONS_REPORTED' if
            all(c['passed'] for c in controls) else 'FAIL_CANONICAL_CONTROLS',
            authorization=approved['authorization'],external_samples=50,external_pairs=len(records),
            external_failures_by_metric=dict(failures),
            external_max_abs_error={m:max(c['abs_error'] for r in records for c in r['checks'] if c['metric']==m)
                for m in sorted({c['metric'] for r in records for c in r['checks']})},
            internal_checks=len(controls),internal_failures=sum(not c['passed'] for c in controls),
            sources=pins,evidence=[artifact(dest/'intent.json'),artifact(dest/'runtime.json'),
                artifact(dest/'controls.json'),*[artifact(dest/(sid+'.json')) for sid in selected]],
            original_gates=approved['original'],external_parity_exact=False)
    except BaseException as exc:
        result=dict(status='FAIL',error=redact(str(exc)),traceback=redact(traceback.format_exc()),
            completed_pairs=len(records),controls=controls,sources=pins)
    finally:
        result.update(utc=now(),wall_s=time.monotonic()-ctx['start'],new_B1_scores=0,new_gpu_hours=0)
        put(dest/'result.json',result)
        record(ctx,'v16_canonical_runtime_audit_v2',[dest/'intent.json',dest/'result.json'],
            status=result['status'],split='official_test_fixed_baseline_audit',seed=20261108)
    print(json.dumps({k:v for k,v in result.items() if k not in ('evidence','sources','controls','traceback')}),flush=True)
    if result['status']!='PASS_CANONICAL_CONTROLS_EXTERNAL_DEVIATIONS_REPORTED':
        raise RuntimeError('Canonical pre-experiment controls failed; retain evidence')


if __name__=='__main__':main()
