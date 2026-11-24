"""Preregistered 90 s proxy: official, same-chunk restitch, corrected loop."""
import json
import multiprocessing as mp
import os
from pathlib import Path
import time
from k0_regeneration_worker import sha, save


def worker(rank, spec, stage_root, runtime, rows):
    os.environ['CUDA_VISIBLE_DEVICES'] = str(rank)
    import numpy as np
    import soundfile as sf
    import torch
    from core import Engine, Config, stitch_chunks
    from runlog import append_run
    torch.set_num_threads(2)
    out = Path('k1plus-long')
    indexed = {r['id']: r for r in rows}
    engine = Engine(Path(runtime)/'runtime', 'configs/tangoflux_config.yaml',
                    str(out/'RUN_REGISTRY.csv'), spec)
    engine.load()
    results = []
    for sid in spec['source_ids'][rank::2]:
        selected = [r for r in spec['cohort']['long_proxy_rows'] if r['source_id'] == sid]
        assert len(selected) == 3 and len({r['id'] for r in selected}) == 3
        folder = out/'audio'/sid
        folder.mkdir(parents=True)
        seq = {}
        for role in ['C', 'X']:
            pieces = []
            for pin in selected:
                item = indexed[pin['id']]
                path = Path(stage_root)/item[role+'_file']
                assert sha(path) == item[role+'_sha256']
                wave, sr = sf.read(path, dtype='float32', always_2d=True)
                assert wave.shape == (1323000, 2) and sr == 44100
                pieces.append(wave)
            seq[role] = np.concatenate(pieces)
            sf.write(folder/(role+'.wav'), seq[role], sr, subtype='FLOAT')
        item = dict(indexed[selected[0]['id']], id=sid+'-long-proxy')
        audio = torch.from_numpy(seq['X'].T.copy())
        arms = {}
        for name, mode, stitch, starts in [
            ('S_off', 'OFFICIAL', 'official', [0, 882000, 1764000, 2646000, 3528000]),
            ('S_corrected', 'EXACT', 'fix', [0, 882000, 1764000, 2646000]),
        ]:
            config = Config.preset(mode, stitch=stitch, save_chunks=True, vae_batch_size=1)
            wave, record = engine.infer(audio, item, config, folder/(name+'-chunks'))
            assert record['starts'] == starts and record['decoded_frames'] == [1320960]*len(starts)
            path = folder/(name+'.wav')
            sf.write(path, wave[0].T.numpy(), sr, subtype='FLOAT')
            record['arm'] = name
            arms[name] = dict(path=str(path.relative_to(out)), sha256=sha(path), record=record)
        began = time.perf_counter()
        chunks = []
        for i in range(5):
            wave, sr = sf.read(folder/'S_off-chunks'/f'chunk_{i}.wav', dtype='float32', always_2d=True)
            assert wave.shape == (1320960, 2) and sr == 44100
            chunks.append(torch.from_numpy(wave.T.copy())[None])
        fixed = stitch_chunks(chunks, arms['S_off']['record']['starts'], 3969000, 'fix')
        path = folder/'S_fix.wav'
        sf.write(path, fixed[0].T.numpy(), sr, subtype='FLOAT')
        elapsed = time.perf_counter()-began
        rid = append_run(out/'RUN_REGISTRY.csv', spec, Config.preset('OFFICIAL', stitch='fix'), item,
                         elapsed, dict(operation='same_chunk_long_restitch', source_id=sid,
                         extra_inference_calls=0, natural_contiguous_90s=False))
        arms['S_fix'] = dict(path=str(path.relative_to(out)), sha256=sha(path),
                             record=dict(run_id=rid, restitch_io_s=elapsed,
                             pipeline_s=arms['S_off']['record']['wall_s']+elapsed,
                             runtime_scope='official inference plus conservative saved-chunk read/restitch/export'))
        result = dict(source_id=sid, vocal_class=item['vocal_class'],
                      item_ids=[r['id'] for r in selected], prompt=item['prompt'], arms=arms,
                      common_frames=3966960, original_frames=3969000, natural_contiguous_90s=False,
                      artificial_splices_s=[30, 60], excluded_splice_intervals_s=[[29,31],[59,61]],
                      files=[dict(path=str(p.relative_to(out)),sha256=sha(p),bytes=p.stat().st_size)
                             for p in sorted(folder.rglob('*.wav'))])
        results.append(result)
        save(out/'records'/(sid+'.json'), result)
        print('K1PLUS_LONG_PROXY', sid, flush=True)
    save(out/f'worker{rank}.json', dict(rows=results, model_load_s=engine.load_seconds))


def main(spec):
    assert Path('/kaggle/input').exists()
    began = time.perf_counter()
    out = Path('k1plus-long')
    out.mkdir()
    stages = [p for p in Path('/kaggle/input').rglob('fresh-stage/result.json') if sha(p)==spec['stage_sha256']]
    runtime = [p.parent for p in Path('/kaggle/input').rglob('k0-stage/result.json') if sha(p)==spec['runtime_sha256']]
    assert len(stages)==len(runtime)==1
    stage = json.loads(stages[0].read_text())
    assert stage['cohort_sha256']==spec['cohort_sha256'] and stage['phase']=='long_proxy'
    assert stage['n_sources']==16 and stage['n_items']==48 and stage['item']=='k1plus'
    assert stage['status']=='COMPLETE_FRESH_TRAIN_STAGING'
    for row in stage['rows']:assert row['official_split']=='train'
    for pin in json.loads((runtime[0]/'result.json').read_text())['assets']:
        assert sha(runtime[0]/pin['path'])==pin['sha256']
    ctx = mp.get_context('spawn')
    ps = [ctx.Process(target=worker,args=(i,spec,str(stages[0].parent),str(runtime[0]),stage['rows'])) for i in range(2)]
    for p in ps:p.start()
    for p in ps:p.join()
    assert all(p.exitcode==0 for p in ps)
    workers=[json.loads((out/f'worker{i}.json').read_text()) for i in range(2)]
    rows=[r for w in workers for r in w['rows']]
    assert len(rows)==16 and {r['source_id'] for r in rows}==set(spec['source_ids'])
    elapsed=time.perf_counter()-began
    save(out/'result.json',dict(status='COMPLETE_K1PLUS_LONG_PROXY',rows=rows,n_sources=16,
        source_ids=spec['source_ids'],cohort_sha256=spec['cohort_sha256'],stage_sha256=spec['stage_sha256'],
        wall_s=elapsed,gpu_h=2*elapsed/3600,model_load_s_by_worker=[w['model_load_s'] for w in workers],
        registry_sha256=sha(out/'RUN_REGISTRY.csv'),training_steps=0,natural_contiguous_90s=False,
        limitation='Three degraded variants of the same 30 s interval; not 90 s of natural music.'))
