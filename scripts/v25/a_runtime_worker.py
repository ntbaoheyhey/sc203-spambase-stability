"""Kaggle-only runtime acceptance and descriptive aggregation."""
import csv
import hashlib
import json
from pathlib import Path
import time
from types import SimpleNamespace
import unittest


def main(spec):
    assert Path('/kaggle/input').exists(), 'Kaggle-only timing statistics'
    from a_runtime_stats import bind_rows, summarize
    from runlog import append_run, FIELDS
    from threadpoolctl import threadpool_limits
    for name, digest in spec['source_hashes'].items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == digest
    start = time.monotonic()
    out = Path('a-runtime'); out.mkdir()
    cfg = SimpleNamespace(mode='A_RUNTIME_METADATA', persistent=False, two_gpu=False,
        vae_fp16=False, amp=False, skip_redundant=True, steps=0, solver='none', guidance=1.,
        seed=20261118, vae_mode='none', prompt_mode='none', input_gain='none', clamp=False, stitch='none')
    if spec['tests_only']:
        with threadpool_limits(limits=2), (out/'tests.log').open('w') as log:
            tested = unittest.TextTestRunner(stream=log, verbosity=2).run(
                unittest.defaultTestLoader.loadTestsFromName('test_a_runtime'))
        result = dict(status='COMPLETE_A_RUNTIME_TESTS' if tested.wasSuccessful() else 'ERROR_A_RUNTIME_TESTS',
            all_pass=tested.wasSuccessful(), tests=tested.testsRun, failures=len(tested.failures), errors=len(tested.errors))
        append_run(out/'RUN_REGISTRY.csv', spec, cfg, dict(id='runtime-acceptance', official_split='synthetic'),
            time.monotonic()-start, dict(operation='runtime_acceptance', audio_calls=0, model_calls=0))
    else:
        assert len(spec['source_ids']) == len(set(spec['source_ids'])) == 64
        assert len(spec['configs']) == 62
        rows = bind_rows(spec['rows'], spec['configs'], spec['cohort_rows'], spec['projection'])
        with threadpool_limits(limits=2):
            result = summarize(rows, spec['configs'], spec['source_ids'])
        result.update(status='COMPLETE_A_RUNTIME_SNAPSHOT', n_rows=len(rows), official_split='train',
            cohort_sha256=spec['cohort_sha256'], matrix_sha256=spec['matrix_sha256'],
            projection_sha256=spec['projection_sha256'], n_expected_configs=62, sessions=spec['sessions'],
            unmeasured_session_overhead_s=None, primary_timing_changed=False)
        with (out/'bound_rows.jsonl').open('w') as stream:
            for row in rows: stream.write(json.dumps(row, sort_keys=True, allow_nan=False)+'\n')
        columns=['config_id','n_sources','status','mean_s','median_s','ci95_low','ci95_high','mean_load_s','mean_export_s']
        with (out/'runtime.csv').open('w',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=columns);writer.writeheader()
            for definition in spec['configs']:
                cid=definition['id'];summary=result['configs'][cid]
                row=dict(config_id=cid,n_sources=summary['n_sources'],status=summary['status'])
                if summary['status']=='COMPLETE':
                    raw=summary['engine_wall_s']
                    row.update(mean_s=raw['mean'],median_s=raw['median'],ci95_low=raw['ci95'][0],ci95_high=raw['ci95'][1],
                        mean_load_s=summary['load_s']['mean'],mean_export_s=summary['export_s']['mean'])
                writer.writerow(row)
        append_run(out/'RUN_REGISTRY.csv', spec, cfg, dict(id='runtime-snapshot', official_split='train'),
            time.monotonic()-start, dict(operation='runtime_metadata_source_bootstrap', n_rows=len(rows),
                n_complete_configs=len(result['complete_configs']), n_expected_configs=62, n_sources=64,
                cohort_sha256=spec['cohort_sha256'], matrix_sha256=spec['matrix_sha256'],
                projection_sha256=spec['projection_sha256'], audio_calls=0, model_calls=0, selection=False))
    with (out/'RUN_REGISTRY.csv').open() as stream: ledger=list(csv.DictReader(stream))
    for row in ledger:
        row['gpu_h']='0';row['metrics_ref']=spec['kernel_ref']+'/a-runtime/result.json'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=FIELDS);writer.writeheader();writer.writerows(ledger)
    result.update(wall_s=time.monotonic()-start,gpu_h=0,audio_calls=0,model_calls=0,
        source_hashes=spec['source_hashes'], evidence={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
        for p in out.iterdir() if p.is_file()})
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print('A_RUNTIME',result['status'],result.get('tests',len(result.get('complete_configs',[]))),flush=True)
    assert result.get('all_pass',True)
