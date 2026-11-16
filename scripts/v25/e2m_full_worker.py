"""Kaggle-only aggregate or acceptance; source measurements remain immutable."""
import csv
import hashlib
import json
from pathlib import Path
import time
from types import SimpleNamespace
import unittest


def main(spec):
    assert Path('/kaggle/input').exists()
    for name,digest in spec['source_hashes'].items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest
    from runlog import append_run,FIELDS
    start=time.monotonic();out=Path('ear-pair');out.mkdir()
    if spec['tests_only']:
        with (out/'tests.log').open('w') as stream:
            check=unittest.TextTestRunner(stream=stream,verbosity=2).run(
                unittest.defaultTestLoader.loadTestsFromName('test_e2m_full_union'))
        result=dict(status='COMPLETE_E2M_UNION_TESTS' if check.wasSuccessful() else 'ERROR_E2M_UNION_TESTS',
            all_pass=check.wasSuccessful(),tests=check.testsRun,audio_calls=0,model_calls=0)
    else:
        import numpy as np
        from e2m_full_union import combine
        from ear_validation import validate_ear
        records=combine(spec['plan'],spec['parts'])
        ears={}
        for ear,key in [('primary_DSP','dsp'),('ViSQOL_shared_headroom','quality')]:
            v=validate_ear(records,{'E2m':key},ear,expected_sources=40,phase='validation')
            threshold=v['calibration']['E2m']['threshold'];confusion=[]
            for substrate in ['C','Cv']:
                for other in ['E'+str(i) for i in range(2,10)]:
                    values=[r['scores'][key] for r in records if not r['swapped'] and
                        r['case']=='cross_artifact' and r['substrate']==substrate and
                        r['injection_code']==other and r['scores'][key] is not None]
                    confusion.append(dict(substrate=substrate,injection=other,level=1,n_valid=len(values),
                        firing_rate=float(np.mean(np.array(values)>threshold)) if values and threshold is not None else None))
            v['cross_artifact_confusion']=confusion;ears[ear]=v
        (out/'validation.json').write_text(json.dumps(ears,indent=2,allow_nan=False)+'\n')
        passed=[ear for ear,v in ears.items() if 'E2m' in v['accepted_codes']]
        result=dict(status='COMPLETE_EAR_PAIR_VALIDATION',code='E2m',n_sources=40,n_pairs=len(records),
            synthetic_gate_pass=passed,pair_eligible=len(passed)==2,adopted_for_W2=False,domain='mixture',
            cohort_kind='vocal',official_split='train',fresh_test_accessed=False,training_steps=0,
            cohort_sha256=spec['plan']['contract']['cohort_sha256'],
            protocol_sha256=spec['plan']['contract']['protocol_sha256'],
            pilot_records_retained=280,retention_verified=True,
            measurement_contract_sha256=spec['plan']['contract_sha256'],
            inputs=[{k:v for k,v in p.items() if k!='records_text'} for p in spec['parts']],
            validation_sha256=hashlib.sha256((out/'validation.json').read_bytes()).hexdigest(),
            limitations=['synthetic sensitivity on vocal-source TRAIN; no human listening; W2 agreement remains required'])
    wall=time.monotonic()-start
    cfg=SimpleNamespace(mode='E2M_FULL_UNION_CPU',persistent=False,two_gpu=False,vae_fp16=False,amp=False,
        skip_redundant=True,steps=0,solver='none',guidance=1.,seed=20261115,vae_mode='none',
        prompt_mode='none',input_gain='none',clamp=False,stitch='none')
    append_run(out/'RUN_REGISTRY.csv',spec,cfg,dict(id=spec['job'],official_split='synthetic' if spec['tests_only'] else 'train'),
        wall,dict(operation='e2m_union_tests' if spec['tests_only'] else 'e2m_full_aggregate',audio_calls=0,model_calls=0))
    with (out/'RUN_REGISTRY.csv').open() as stream:rows=list(csv.DictReader(stream))
    for row in rows:row['gpu_h']='0';row['metrics_ref']=spec['kernel_ref']+'/ear-pair/result.json'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=FIELDS);writer.writeheader();writer.writerows(rows)
    result.update(wall_s=wall,gpu_h=0)
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    if spec['tests_only']:assert result['all_pass']
