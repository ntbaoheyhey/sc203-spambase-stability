"""Kaggle TRAIN oracle pilot, gated by baseline identity on both GPU workers."""
import csv
import json
import multiprocessing as mp
import os
from pathlib import Path
import time
from k0_regeneration_worker import sha, save


def worker(rank, spec, stage_root, runtime, rows, barrier):
    os.environ['CUDA_VISIBLE_DEVICES'] = str(rank)
    import soundfile as sf
    import torch
    from core import Engine, Config
    from k6_reference import infer_reference
    torch.set_num_threads(2)
    out = Path('k6-oracle')
    engine = Engine(Path(runtime)/'runtime', 'configs/tangoflux_config.yaml',
                    str(out/'RUN_REGISTRY.csv'), spec)
    engine.load()
    mine = rows[rank::2]
    first = mine[0]
    x, rate = sf.read(Path(stage_root)/first['X_file'], dtype='float32', always_2d=True)
    assert x.shape == (1323000, 2) and rate == 44100
    audio = torch.from_numpy(x.T.copy())
    identity_begin = time.perf_counter()
    baseline, base_record = engine.infer(audio, first, Config.preset('EXACT'))
    neutral, neutral_record = infer_reference(engine, audio, first, Config.preset('EXACT'))
    identity = dict(source_id=first['source_id'], worker=rank, all_pass=bool(torch.equal(baseline, neutral)),
                    max_abs_difference=float((baseline-neutral).abs().max()),
                    baseline_run_id=base_record['run_id'], neutral_run_id=neutral_record['run_id'],
                    wall_s=time.perf_counter()-identity_begin,
                    scope='None reference hook vs unchanged EXACT FP32; no metric selection')
    save(out/f'identity-worker{rank}.json', identity)
    assert identity['all_pass'], 'Reference hook changed zero baseline'
    # Neither worker enters oracle inference before both identity checks pass.
    barrier.wait(timeout=600)
    results = []
    for index, item in enumerate(mine):
        folder = out/'audio'/item['id']
        folder.mkdir(parents=True)
        x, rate = sf.read(Path(stage_root)/item['X_file'], dtype='float32', always_2d=True)
        c, clean_rate = sf.read(Path(stage_root)/item['C_file'], dtype='float32', always_2d=True)
        assert x.shape == c.shape == (1323000, 2) and rate == clean_rate == 44100
        audio = torch.from_numpy(x.T.copy())
        reference = torch.from_numpy(c[:441000].T.copy())
        arms = {}
        for condition, guidance in [('zero', 1.), ('zero', 2.), ('oracle', 1.), ('oracle', 2.)]:
            arm = condition + '_g' + str(int(guidance))
            if index == 0 and arm == 'zero_g1':
                wave, record = neutral, neutral_record
            else:
                wave, record = infer_reference(engine, audio, item,
                    Config.preset('EXACT', guidance=guidance),
                    reference if condition == 'oracle' else None, condition)
            assert record['decoded_frames'] == [1320960]
            path = folder/(arm+'.wav')
            export_begin = time.perf_counter()
            sf.write(path, wave[0].T.numpy(), rate, subtype='FLOAT')
            record['export_s'] = time.perf_counter()-export_begin
            record['pipeline_s_including_export'] = record['pipeline_s_including_reference']+record['export_s']
            record['arm'] = arm
            record['source_id'] = item['source_id']
            record['clean_reference_access'] = condition == 'oracle'
            record['reference_waveform_sha256'] = item['C_sha256'] if condition == 'oracle' else None
            save(out/'records'/(item['id']+'-'+arm+'.json'), record)
            arms[arm] = dict(file=str(path.relative_to(out)), sha256=sha(path), record=record)
        result = dict(item_id=item['id'], source_id=item['source_id'],
                      vocal_class=item['vocal_class'], group=item['group'],
                      arms=arms, common_frames=1320960, trim_frames=2040)
        results.append(result)
        save(out/'records'/(item['id']+'-exports.json'), result)
        print('K6_ORACLE_INFERRED', item['id'], len(results), flush=True)
    save(out/f'worker{rank}.json', dict(rows=results, model_load_s=engine.load_seconds))


def main(spec):
    assert Path('/kaggle/input').exists()
    started = time.perf_counter()
    out = Path('k6-oracle')
    out.mkdir()
    stages = [p for p in Path('/kaggle/input').rglob('fresh-stage/result.json')
              if sha(p) == spec['stage_sha256']]
    runtime = [p.parent for p in Path('/kaggle/input').rglob('k0-stage/result.json')
               if sha(p) == spec['runtime_sha256']]
    assert len(stages) == len(runtime) == 1
    staged = json.loads(stages[0].read_text())
    assert staged['status'] == 'COMPLETE_FRESH_TRAIN_STAGING' and staged['item'] == 'k6'
    assert staged['cohort_sha256'] == spec['cohort_sha256']
    assert [r['source_id'] for r in staged['rows']] == spec['source_ids']
    for item in staged['rows']:
        assert item['official_split'] == 'train'
        for role in ['C', 'X']:
            assert sha(stages[0].parent/item[role+'_file']) == item[role+'_sha256']
    # Only runtime assets are read; old diagnostic audio on this mount is unused.
    for pin in json.loads((runtime[0]/'result.json').read_text())['assets']:
        assert sha(runtime[0]/pin['path']) == pin['sha256']
    ctx = mp.get_context('spawn')
    barrier = ctx.Barrier(2)
    processes = [ctx.Process(target=worker, args=(rank, spec, str(stages[0].parent),
                 str(runtime[0]), staged['rows'], barrier)) for rank in range(2)]
    for process in processes:
        process.start()
    for process in processes:
        process.join()
    assert all(p.exitcode == 0 for p in processes), 'K6 worker failed; preserve partial evidence'
    workers = [json.loads((out/f'worker{rank}.json').read_text()) for rank in range(2)]
    rows = [r for w in workers for r in w['rows']]
    assert len(rows) == 16 and {r['source_id'] for r in rows} == set(spec['source_ids'])
    identities = [json.loads((out/f'identity-worker{rank}.json').read_text()) for rank in range(2)]
    assert all(r['all_pass'] for r in identities)
    annotations = {pin['record']['run_id']: dict(operation='K6_pooled_reference',
                   source_id=r['source_id'], arm=arm, reference=pin['record']['reference'])
                   for r in rows for arm, pin in r['arms'].items()}
    for identity in identities:
        annotations[identity['baseline_run_id']] = dict(operation='K6_zero_identity_baseline',
                                                       source_id=identity['source_id'])
    with (out/'RUN_REGISTRY.csv').open() as stream:
        reader = csv.DictReader(stream)
        fields = reader.fieldnames
        registry = list(reader)
    for row in registry:
        assert row['run_id'] in annotations
        extra = json.loads(row['other_params_json'])
        extra.update(annotations[row['run_id']])
        row['other_params_json'] = json.dumps(extra, sort_keys=True)
    with (out/'RUN_REGISTRY.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(registry)
    elapsed = time.perf_counter()-started
    save(out/'result.json', dict(status='COMPLETE_K6_ORACLE_PILOT_INFERENCE', rows=rows,
        n_items=16, n_sources=16, source_ids=spec['source_ids'], arms_per_source=4,
        identity_checks=identities, model_load_s_by_worker=[w['model_load_s'] for w in workers],
        wall_s=elapsed, gpu_h=2*elapsed/3600, cohort_sha256=spec['cohort_sha256'],
        stage_sha256=spec['stage_sha256'], registry_sha256=sha(out/'RUN_REGISTRY.csv'),
        training_steps=0, official_split='train', headroom_verdict='NOT_SCORED',
        input_ref_run=False, self_ref_run=False))

