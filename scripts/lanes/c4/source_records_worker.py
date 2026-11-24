"""Fixed saved TRAIN mixture/vocal source records, no method/dev/confirm work."""
import importlib.metadata
import json
from pathlib import Path
import sys
import time
import unittest


def main(spec):
    assert (Path('/')/'kaggle/input').is_dir()
    started = time.perf_counter()
    from src.lanes.c4.eval.extractors import sha, mounted
    for name, digest in spec['source_hashes'].items():
        assert sha(name) == digest
    from src.lanes.c4.eval.c1_runtime import materialize
    materialize(json.loads(Path('src/lanes/c4/eval/c1_sources.json').read_text()), Path.cwd())
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(spec['offline_bootstrap'])
    from stage_metric_cache import main as stage
    stage(spec)
    (Path('/')/'kaggle/temp').mkdir(parents=True, exist_ok=True)
    import numpy as np
    import soundfile as sf
    import torch
    torch.set_num_threads(2)
    from src.lanes.c4.eval.source_records import SourceScorer, coverage, source_endpoints, MODELS, FRAMES, SR
    from src.lanes.c4.eval.parity import compare_rows
    out = Path('c4-source-records'); out.mkdir(exist_ok=False)
    sys.path.insert(0, str(Path('tests/lanes/c4').resolve()))
    suite = unittest.defaultTestLoader.loadTestsFromName('test_source_records')
    with (out/'unit-tests.log').open('w') as log:
        tests = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
    assert tests.wasSuccessful(), 'Source record controls failed before metric execution'
    extractor_pin = spec['extractor_result']
    extract_path = mounted('c4-extractors-smoke/result.json', extractor_pin['sha256'])
    extraction = json.loads(extract_path.read_text())
    assert extraction['all_pass'] is True and extraction['official_split'] == 'train'
    assert extraction['source_hashes'] == extractor_pin['source_hashes']
    scorer = SourceScorer(spec)
    setup_s = time.perf_counter()-started
    entry = spec['entry']; sid = entry['source_id']; assert entry['official_split'] == 'train'
    rows = []
    for stream in ('mixture', *MODELS):
        waves = {}; input_pins = {}
        for arm in ('C', 'X'):
            if stream == 'mixture':
                pin = entry['arms'][arm]; path = mounted(pin['path'], pin['sha256'])
                input_pins[arm] = dict(pin, evaluated_frames=FRAMES, transport='existing mixture prefix')
            else:
                model = next(m for m in extraction['models'] if m['model'] == stream)
                row = next(r for r in model['rows'] if r['source_id'] == sid and r['arm'] == arm)
                assert row['source_sha256'] == entry['arms'][arm]['sha256']
                pin = row['outputs']['vocal']; path = extract_path.parent/pin['path']
                assert sha(path) == pin['sha256']
                input_pins[arm] = dict(pin, source_sha256=row['source_sha256'],
                    extractor_result_sha256=extractor_pin['sha256'], settings=model['settings'])
            wave, sr = sf.read(path, dtype='float64', always_2d=True)
            assert sr == SR and wave.shape == (pin['frames'], 2) and np.isfinite(wave).all()
            if stream == 'mixture':
                assert pin['frames'] == 1323000
                wave = wave[:FRAMES]
            else:
                assert pin['frames'] == FRAMES
            waves[arm] = wave
        new = scorer.stream(sid, stream, waves, input_pins)
        for row in new:
            row.update({k: entry[k] for k in ('item_id', 'domain', 'group', 'input_group')})
        with (out/'records.jsonl').open('a') as f:
            for row in new:
                f.write(json.dumps(row, allow_nan=False)+'\n')
        rows.extend(new)
        print('C4_SOURCE_STREAM', sid, stream, len(new), flush=True)
    reference = spec['parity_reference']
    reference_path = mounted(reference['result_path'], reference['result_sha256'])
    original = json.loads(reference_path.read_text())
    comparisons = {}
    for arm in ('C', 'X'):
        rel = 'rows/'+sid+'-'+arm+'.jsonl'
        pin = next(p for p in original['files'] if p['path'] == rel)
        old_path = reference_path.parent/rel; assert sha(old_path) == pin['sha256']
        old = [json.loads(line) for line in old_path.read_text().splitlines() if line]
        comparisons[arm] = compare_rows([r for r in old if not r['aligned']],
            [r for r in rows if r['arm'] == arm and r['stream'] == 'mixture' and not r['aligned']])
    complete = coverage(rows, [sid]); endpoints = source_endpoints(rows, [sid])
    (out/'endpoints.json').write_text(json.dumps(endpoints, indent=2, allow_nan=False)+'\n')
    passed = complete['status'] == 'COMPLETE' and all(r['status'] == 'VALID' for r in endpoints)
    passed = passed and all(c['all_pass'] for c in comparisons.values())
    passed = passed and scorer.engine.binding == original['evaluator_binding']
    result = dict(status='COMPLETE_C4_SOURCE_RECORDS' if passed else 'FAIL_C4_SOURCE_RECORDS', all_pass=passed,
        source_hashes=spec['source_hashes'], source_ids=[sid], source_tests_run=tests.testsRun,
        source_test_failures=len(tests.failures)+len(tests.errors), coverage=complete,
        raw_mixture_parity=comparisons, evaluator_binding=scorer.engine.binding,
        runtime_binding_matches=scorer.engine.binding == original['evaluator_binding'],
        extractor_kernel=extractor_pin['kernel_ref'], extractor_version=extractor_pin['version'],
        extractor_result_sha256=extractor_pin['sha256'], records_sha256=sha(out/'records.jsonl'),
        endpoints_sha256=sha(out/'endpoints.json'), setup_s=setup_s, wall_s=time.perf_counter()-started,
        gpu_h=0, official_split='train', new_restoration_calls=0, new_separation_calls=0,
        pq_version=importlib.metadata.version('audiobox-aesthetics'), scientific_gate=False,
        limitations=['Pseudo-vocals are separator-dependent, not true stems',
                    'Aligned support uses C/X intersection, not the original five-arm panel',
                    'No FAD, dev/confirm inference, published reproduction or full harness admission'])
    (out/'result.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
    assert passed, 'Source records/parity incomplete; inspect receipt'
