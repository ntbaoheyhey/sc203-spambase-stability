"""Diagnose baseline KL rounding; never relax the gate or score a new method."""
from common import *
import csv
import math
import numpy as np
from threadpoolctl import threadpool_limits
from upstream_runtime import MEL


def kl_from_means(a, b, kind):
    if kind == 'float64_diagnostic':
        a, b = a.astype(np.float64), b.astype(np.float64)
    p = a / (np.sum(a) + 1e-10)
    q = b / (np.sum(b) + 1e-10)
    ratio = (p + 1e-10) / (q + 1e-10)
    if kind == 'scalar_log_diagnostic':
        logs = np.array([math.log(float(v)) for v in ratio], dtype=ratio.dtype)
    else:
        logs = np.log(ratio)
    return float(np.sum(p * logs) * 1000)


def main():
    ctx = launch('parity-numerical-probe', 'scripts/v16/parity_numerical_probe.py',
                 parameters={'purpose':'isolate arithmetic sensitivity on existing baselines',
                             'gate_relative':1e-6,'gate_absolute_floor':1e-12,
                             'new_methods_scored':False,'replacement_metric_authorized':False})
    guard = mutex('parity-numerical-probe')
    limits = threadpool_limits(limits=1)
    dest = OUT/'parity-numerical-probe';dest.mkdir()
    cpu = OUT/'local-only/kaggle-cpu-parity-collected-v2/parity50'
    vec = np.load(cpu/'mean_mel_vectors.npz',allow_pickle=False)
    light = OUT/'local-only/run1400_handoff_light'
    manifest = {r['sample_id']:r for r in csv.DictReader((light/'manifest1400.csv').open())}
    ids = sorted({k.rsplit('_',1)[0] for k in vec.files})
    put(dest/'intent.json',{'utc':now(),'cached_cpu_vectors':artifact(cpu/'mean_mel_vectors.npz'),
        'original_metric_source':artifact('vendor/sonicmaster/evaluation/extract_kl_ssim_mass.py'),
        'selected_ids':ids,'no_parameter_selection':True,'no_gate_change':True})
    out=[]
    for sid in ids:
        stop();row=manifest[sid]
        root=OUT/f"local-only/run1400-wavs-sdkfix/k{int(row['execution_shard'])+1}/audio"
        paths={b:root/f'{sid}_{b}.wav' for b in ['input','vae','sonicmaster','clean']}
        m={b:MEL['get_log_mel'](str(p)) for b,p in paths.items()}
        original=read(cpu/(sid+'.json'))
        expected={c['branch']:c['expected'] for c in original['checks'] if c['metric']=='kl_x1000'}
        cpu_actual={c['branch']:c['actual'] for c in original['checks'] if c['metric']=='kl_x1000'}
        for b in ['input','vae','sonicmaster']:
            a,clean=m[b],m['clean'];tol=max(abs(expected[b])*1e-6,1e-12)
            values={'local_upstream':float(MEL['compute_kl'](a,clean)*1000),
                    'kaggle_cpu_upstream':cpu_actual[b]}
            for kind in ['float32','float64_diagnostic','scalar_log_diagnostic']:
                values['cached_cpu_vectors_'+kind]=kl_from_means(vec[sid+'_'+b],vec[sid+'_clean'],kind)
            values['fortran_layout_diagnostic']=float(MEL['compute_kl'](np.asfortranarray(a),np.asfortranarray(clean))*1000)
            rec={'sample_id':sid,'branch':b,'expected':expected[b],'tolerance':tol,'values':values,
                'pass_by_path':{k:abs(v-expected[b])<=tol for k,v in values.items()},
                'mean_vector_max_difference':float(abs(a.mean(1)-vec[sid+'_'+b]).max()),
                'input_hashes':{role:sha(path) for role,path in paths.items()}}
            out.append(rec)
        print(json.dumps({'done':len(out)//3,'expected':50}),flush=True)
    put(dest/'records.json',out)
    result={'utc':now(),'status':'DIAGNOSTIC_ONLY','pairs':len(out),'new_methods_scored':False,
        'original_negative_kl':sum(r['expected']<0 for r in out),
        'pass_counts':{k:sum(r['pass_by_path'][k] for r in out) for k in out[0]['values']},
        'max_cpu_expected_absolute_error':max(abs(r['values']['kaggle_cpu_upstream']-r['expected']) for r in out),
        'max_mean_vector_difference':max(r['mean_vector_max_difference'] for r in out),
        'original_parity_gate':'FAIL; this diagnostic cannot authorize a replacement metric'}
    put(dest/'result.json',result);record(ctx,'v16_parity_numerical_probe',[dest/'result.json',dest/'records.json'],status='diagnostic_complete',split='official_test')
    print(json.dumps(result),flush=True)


if __name__=='__main__':main()
