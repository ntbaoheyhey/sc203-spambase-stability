"""Kaggle-only frozen full40 validation after a verified checkpoint union."""
import csv
import hashlib
import json
import time
import unittest
from pathlib import Path
from types import SimpleNamespace


def main(spec):
    assert Path('/kaggle/input').exists(), 'Kaggle-only execution'
    for name, value in spec['source_hashes'].items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == value
    from runlog import append_run, FIELDS
    from full40_union import union_full40, frozen_validation_block
    start = time.monotonic(); out = Path('ear-pair'); out.mkdir()
    if spec.get('tests_only'):
        with (out/'tests.log').open('w') as stream:
            tests = unittest.TextTestRunner(stream=stream, verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('test_full40_union'))
        result = dict(status='COMPLETE_FULL40_UNION_TESTS' if tests.wasSuccessful() else 'ERROR_FULL40_UNION_TESTS',
                      all_pass=tests.wasSuccessful(), tests=tests.testsRun)
    else:
        import numpy as np
        from ear_validation import validate_ear
        rows, proof = union_full40(spec['resume'], spec['parts'], spec['assignments'])
        scope = dict(np=np, records=rows, code=spec['code'], validate_ear=validate_ear)
        exec(compile(frozen_validation_block(Path('frozen-ear-worker.txt').read_text()), '<frozen-validation>', 'exec'), scope)
        ears = scope['ears']
        (out/'validation.json').write_text(json.dumps(ears, indent=2, allow_nan=False)+'\n')
        (out/'coverage.json').write_text(json.dumps(proof, indent=2)+'\n')
        passed = [name for name, value in ears.items() if spec['code'] in value['accepted_codes']]
        result = dict(proof, status='COMPLETE_EAR_PAIR_FULL40_AGGREGATE', code=spec['code'],
            cohort_sha256=spec['cohort_sha256'], protocol_sha256=spec['protocol_sha256'], cohort_kind=spec.get('cohort_kind','vocal'),
            synthetic_gate_pass=passed, pair_eligible=len(passed)==2 and spec['code']!='E7', adopted_for_W2=False,
            validation_sha256=hashlib.sha256((out/'validation.json').read_bytes()).hexdigest(),
            official_split='train', fresh_test_accessed=False, training_steps=0,
            numerical_validation='Original frozen validation block on full union; no shard AUC averaging',
            limitations=['no human listening', 'vocal cohort does not validate no-vocal', 'adoption requires separate locked-gate review'])
    result.update(wall_s=time.monotonic()-start, gpu_h=0, audio_calls=0, model_calls=0)
    (out/'result.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
    cfg=SimpleNamespace(mode='FULL40_UNION_CPU',persistent=False,two_gpu=False,vae_fp16=False,amp=False,
        skip_redundant=True,steps=0,solver='none',guidance=1.,seed=20261115,vae_mode='none',prompt_mode='none',input_gain='none',clamp=False,stitch='none')
    append_run(out/'RUN_REGISTRY.csv',spec,cfg,dict(id='full40-union',official_split='synthetic' if spec.get('tests_only') else 'train'),
        result['wall_s'],dict(operation='full40_union_tests' if spec.get('tests_only') else 'full40_frozen_validation',
        code=spec['code'],contract_sha256=spec['resume']['contract_sha256'],audio_calls=0,model_calls=0))
    with (out/'RUN_REGISTRY.csv').open() as f: rows=list(csv.DictReader(f))
    for row in rows: row['gpu_h']='0'; row['metrics_ref']=spec['kernel_ref']+'/ear-pair/result.json'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=FIELDS);writer.writeheader();writer.writerows(rows)
    if spec.get('tests_only'): assert result['all_pass']
