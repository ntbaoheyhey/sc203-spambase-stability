"""Kaggle-only acceptance and timing before the final Phase A route repair."""
import csv
import hashlib
import json
from pathlib import Path
import time
from types import SimpleNamespace
import unittest


def main(spec):
    assert Path('/kaggle/input').exists(), 'Kaggle-only tests and numerical probe'
    import numpy as np
    from threadpoolctl import threadpool_limits
    from a_chunk_analysis_worker import load_complete
    from a_chunk_stats import SEED
    from method_v25i_stats import fad, reference_fad
    from runlog import append_run, FIELDS
    start=time.monotonic();out=Path('a-stats-tests');out.mkdir()
    for name,digest in spec['source_hashes'].items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest
    with threadpool_limits(limits=2), (out/'tests.log').open('w') as log:
        tested=unittest.TextTestRunner(stream=log,verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromName('test_a_chunk_stats'))
    assert tested.wasSuccessful() and tested.testsRun==9
    complete,_=load_complete(spec)
    rows=complete['J15'];reference=complete['O00']
    assert len(rows)==len(reference)==64
    clean=np.asarray([r['clean']['clap'] for r in rows],dtype=np.float64)
    arrays={'output':np.asarray([r['scores']['clap'] for r in rows],dtype=np.float64),
            'input':np.asarray([r['input']['clap'] for r in rows],dtype=np.float64),
            'S_O00':np.asarray([r['scores']['clap'] for r in reference],dtype=np.float64)}
    indices=np.random.default_rng(SEED+1).integers(64,size=(2000,64))[:8]
    records=[]
    with threadpool_limits(limits=2):
        assert reference_fad(np.zeros((3,5)),np.ones((3,5)))==5.
        for arm,values in arrays.items():
            tick=time.monotonic();pinned=reference_fad(values,clean);point_s=time.monotonic()-tick
            accelerated=fad(values,clean)
            tick=time.monotonic();draws=[reference_fad(values[ix],clean[ix]) for ix in indices]
            eight_draws_s=time.monotonic()-tick
            assert np.isfinite([pinned,accelerated,*draws]).all() and min([pinned,*draws])>=0
            records.append(dict(arm=arm,pinned_fad=pinned,thin_svd_fad=accelerated,
                difference=abs(pinned-accelerated),thin_svd_parity_pass=abs(pinned-accelerated)<1e-6,
                point_s=point_s,eight_draws_s=eight_draws_s,
                forecast_2000_draws_s=point_s+eight_draws_s/8*2000))
    projection=sum(row['forecast_2000_draws_s'] for row in records)*16*1.5
    probe=dict(passed=True,config='J15',n_sources=64,records=records,
        reference_only=True,threshold_changed=False,parity_tolerance=1e-6,
        forecast_16_configs_with_50pct_reserve_s=projection,
        fits_platform_12h=projection<43200,
        pinned_fad_sha256=spec['source_hashes']['pinned_fad.py'])
    wall=time.monotonic()-start
    cfg=SimpleNamespace(mode='A_REFERENCE_ACCEPTANCE',persistent=False,two_gpu=False,
        vae_fp16=False,amp=False,skip_redundant=True,steps=0,solver='none',guidance=1.,
        seed=SEED,vae_mode='none',prompt_mode='none',input_gain='none',clamp=False,stitch='none')
    append_run(out/'RUN_REGISTRY.csv',spec,cfg,dict(id='A-reference-tests-and-J15',official_split='train'),
        wall,dict(operation='A_reference_acceptance',tests=9,probe_sources=64,audio_calls=0,model_calls=0,
                  inference_calls=0,selection=False,parity_tolerance=1e-6))
    with (out/'RUN_REGISTRY.csv').open() as stream:registry=list(csv.DictReader(stream))
    for row in registry:row['gpu_h']='0';row['metrics_ref']=spec['kernel_ref']+'/a-stats-tests/result.json'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=FIELDS);writer.writeheader();writer.writerows(registry)
    result=dict(status='COMPLETE_A_STATS_TESTS',tests=tested.testsRun,failures=0,errors=0,
        all_pass=True,wall_s=wall,gpu_h=0,audio_calls=0,model_calls=0,official_split='train',
        fresh_test_accessed=False,selection=False,actual_train_reference_probe=probe)
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print('A_REFERENCE_ACCEPTANCE',tested.testsRun,projection,flush=True)
