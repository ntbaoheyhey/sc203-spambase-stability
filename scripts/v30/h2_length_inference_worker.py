"""Kaggle-only H2-Q prefixes, using the frozen K1+ engine without modification."""
import json
import multiprocessing as mp
import os
from pathlib import Path
import time
from k0_regeneration_worker import sha, save


def worker(rank, spec, stage_root, runtime, rows, old_rows):
    os.environ['CUDA_VISIBLE_DEVICES'] = str(rank)
    import numpy as np
    import soundfile as sf
    import torch
    from core import Engine, Config, chunk_starts
    torch.set_num_threads(2)
    out = Path('h2-length-inference')
    engine = Engine(Path(runtime) / 'runtime', 'configs/tangoflux_config.yaml',
                    str(out / 'RUN_REGISTRY.csv'), spec)
    engine.load(); records = []
    for item in rows[rank::2]:
        x, sr = sf.read(Path(stage_root) / item['X_file'], always_2d=True, dtype='float32')
        assert x.shape == (1323000, 2) and sr == 44100 and np.isfinite(x).all()
        lengths = {}
        for label, frames in spec['length_frames'].items():
            plans = {arm: chunk_starts(frames, arm == 'S_on') for arm in ['S_off', 'S_on']}
            arms = {}
            if label == '30':
                for arm in ['S_off', 'S_on']:
                    pin = old_rows[item['source_id']]['arms'][arm]
                    arms[arm] = dict(file='k1plus-inference/' + pin['file'], sha256=pin['sha256'],
                        record=pin['record'], source_ref=spec['reused_inference']['kernel_ref'],
                        frames=frames, reused=True)
            else:
                alias = label in ['10', '20']
                assert (plans['S_on'] == plans['S_off']) == alias
                folder = out / 'audio' / item['id'] / label; folder.mkdir(parents=True)
                for arm in (['S_on'] if alias else ['S_on', 'S_off']):
                    config = Config.preset('EXACT' if arm == 'S_on' else 'OFFICIAL', save_chunks=True)
                    wave, record = engine.infer(torch.from_numpy(x[:frames].T.copy()), item,
                                                config, folder / (arm + '-chunks'))
                    assert record['starts'] == plans[arm] and record['output_frames'] == frames
                    assert wave.shape == (1, 2, frames) and torch.isfinite(wave).all()
                    begin = time.perf_counter(); path = folder / (arm + '.wav')
                    sf.write(path, wave[0].T.numpy(), sr, subtype='FLOAT')
                    record['export_s'] = time.perf_counter() - begin
                    record['pipeline_s_including_export'] = record['wall_s'] + record['export_s']
                    save(out / 'records' / (item['id'] + '-' + label + '-' + arm + '.json'), record)
                    arms[arm] = dict(file=str(path), sha256=sha(path), frames=frames,
                        record=record, source_ref=spec['kernel_ref'], reused=False)
                if alias:
                    arms['S_off'] = dict(arms['S_on'], alias_of='S_on',
                        conceptual_config=__import__('dataclasses').asdict(Config.preset('OFFICIAL', save_chunks=True)))
            lengths[label] = dict(input_frames=frames, common_frames=min(frames, 1320960),
                plans=plans, arms=arms, reused_30s=(label == '30'), control_alias=label in ['10', '20'])
            print('H2_LENGTH_SOURCE', item['source_id'], label, flush=True)
        row = dict(source_id=item['source_id'], item_id=item['id'], group=item['group'],
                   vocal_class=item['vocal_class'], lengths=lengths)
        save(out / 'records' / (item['id'] + '-exports.json'), row); records.append(row)
    save(out / f'worker{rank}.json', dict(rows=records, model_load_s=engine.load_seconds,
        gpu_name=torch.cuda.get_device_name(0)))


def main(spec):
    assert Path('/kaggle/input').is_dir()
    started = time.perf_counter(); out = Path('h2-length-inference'); out.mkdir(exist_ok=False)
    for name, digest in spec['source_hashes'].items(): assert sha(name) == digest
    def find(pattern, digest):
        found = [p for p in Path('/kaggle/input').rglob(pattern) if sha(p) == digest]
        assert len(found) == 1, pattern
        return found[0]
    stage_path = find('fresh-stage/result.json', spec['stage_sha256'])
    runtime_path = find('k0-stage/result.json', spec['runtime_sha256'])
    old_path = find('k1plus-inference/result.json', spec['reused_inference']['result_sha256'])
    stage = json.loads(stage_path.read_text()); old = json.loads(old_path.read_text())
    assert stage['cohort_sha256'] == old['cohort_sha256'] == spec['cohort_sha256']
    assert stage['item'] == 'k1plus' and stage['phase'] == 'pilot'
    assert [r['source_id'] for r in stage['rows']] == old['source_ids'] == spec['full_train16_ids']
    rows = [r for r in stage['rows'] if r['source_id'] in spec['source_ids']]
    assert [r['source_id'] for r in rows] == spec['source_ids'] and len(rows) == 8
    old_rows = {r['source_id']: r for r in old['rows']}
    for row in rows:
        assert row['official_split'] == 'train'
        for version in ['C', 'X']:
            assert sha(stage_path.parent / row[version + '_file']) == row[version + '_sha256']
        for arm in ['S_off', 'S_on']:
            pin = old_rows[row['source_id']]['arms'][arm]
            assert sha(old_path.parent / pin['file']) == pin['sha256']
    for pin in json.loads(runtime_path.read_text())['assets']:
        assert sha(runtime_path.parent / pin['path']) == pin['sha256']
    ctx = mp.get_context('spawn')
    processes = [ctx.Process(target=worker, args=(rank, spec, str(stage_path.parent),
        str(runtime_path.parent), rows, old_rows)) for rank in range(2)]
    for process in processes: process.start()
    for process in processes: process.join()
    assert all(p.exitcode == 0 for p in processes), 'Preserve partial H2-Q evidence'
    workers = [json.loads((out / f'worker{i}.json').read_text()) for i in range(2)]
    by_id = {r['source_id']: r for w in workers for r in w['rows']}
    assert set(by_id) == set(spec['source_ids'])
    save(out / 'result.json', dict(status='COMPLETE_H2_LENGTH_INFERENCE', study='H2', phase='inference',
        source_ids=spec['source_ids'], n_sources=len(spec['source_ids']),
        rows=[by_id[sid] for sid in spec['source_ids']], length_frames=spec['length_frames'],
        source_hashes=spec['source_hashes'], cohort_sha256=spec['cohort_sha256'],
        prereg_sha256=spec['prereg_sha256'], stage_sha256=spec['stage_sha256'],
        runtime_sha256=spec['runtime_sha256'], reused_inference=spec['reused_inference'],
        official_split='train', test_accessed=False, training_steps=0, repeated_30s_calls=0,
        new_executions_per_source=8, alias_lengths=['10', '20'],
        gpu_names=[w['gpu_name'] for w in workers],
        model_load_s_by_worker=[w['model_load_s'] for w in workers],
        wall_s=time.perf_counter() - started, registry_sha256=sha(out / 'RUN_REGISTRY.csv')))


if __name__ == '__main__':
    raise RuntimeError('Use the committed Kaggle package')
