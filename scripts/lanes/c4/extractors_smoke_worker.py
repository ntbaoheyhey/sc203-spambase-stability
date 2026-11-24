"""Fixed TRAIN execution of the three residual-mode C1 extractors."""
import gc
import importlib.metadata
import json
import os
from pathlib import Path
import time


def main(spec):
    assert (Path('/')/'kaggle/input').is_dir()
    started = time.perf_counter()
    from src.lanes.c4.eval.extractors import sha, mounted, prepare_runtime, ResidualExtractor
    for name, digest in spec['source_hashes'].items():
        assert sha(name) == digest
    os.environ['CUDA_VISIBLE_DEVICES'] = '0'
    pin = json.loads(Path('src/lanes/c4/eval/separator_pins.json').read_text())
    bundle = json.loads(Path('src/lanes/c4/eval/separator_sources.json').read_text())
    assets, runtime = prepare_runtime(pin, bundle)
    import numpy as np
    import soundfile as sf
    import torch
    assert torch.cuda.is_available() and torch.cuda.device_count() == 1
    assert 'T4' in torch.cuda.get_device_name(0)
    out = Path('c4-extractors-smoke'); out.mkdir(exist_ok=False)
    setup_s = time.perf_counter()-started
    models = []
    for model in pin['models']:
        tick = time.perf_counter()
        extractor = ResidualExtractor(model, assets, Path.cwd())
        torch.cuda.synchronize(); load_s = time.perf_counter()-tick
        torch.cuda.reset_peak_memory_stats()
        rows = []
        for entry in spec['entries']:
            assert entry['official_split'] == 'train'
            for arm in ['C', 'X']:
                original = entry['arms'][arm]
                path = mounted(original['path'], original['sha256'])
                audio, sr = sf.read(path, dtype='float32', always_2d=True)
                assert sr == pin['sample_rate'] and audio.shape == (original['frames'], 2)
                assert original['frames'] >= pin['support_frames'] and np.isfinite(audio).all()
                wave = np.ascontiguousarray(audio[:pin['support_frames']].T)
                torch.cuda.synchronize(); tick = time.perf_counter()
                stems, control = extractor(wave)
                torch.cuda.synchronize(); elapsed = time.perf_counter()-tick
                assert control['native_vocal_unchanged']
                assert control['reconstruction_max_absolute_error'] <= 1e-6
                folder = out/'stems'/model/entry['source_id']; folder.mkdir(parents=True, exist_ok=True)
                outputs = {}
                for index, stem in enumerate(['vocal', 'accompaniment']):
                    target = folder/(arm+'-'+stem+'.wav')
                    sf.write(target, stems[index].T, sr, subtype='FLOAT')
                    rendered, rendered_sr = sf.read(target, dtype='float32', always_2d=True)
                    assert rendered_sr == sr and np.array_equal(rendered, stems[index].T)
                    outputs[stem] = dict(path=str(target.relative_to(out)), sha256=sha(target),
                                         frames=pin['support_frames'], sample_rate=sr, channels=2)
                rows.append(dict(source_id=entry['source_id'], arm=arm, source_sha256=original['sha256'],
                    input_frames=original['frames'], evaluated_frames=pin['support_frames'],
                    wall_s=elapsed, control=control, outputs=outputs))
                print('C4_EXTRACTOR_SMOKE', model, entry['source_id'], arm, flush=True)
        models.append(dict(model=model, settings=extractor.settings, load_s=load_s, rows=rows,
            peak_allocated_bytes=torch.cuda.max_memory_allocated(),
            peak_reserved_bytes=torch.cuda.max_memory_reserved()))
        del extractor, stems, audio, wave, rendered
        gc.collect(); torch.cuda.empty_cache()
    receipt = dict(status='COMPLETE_C4_EXTRACTORS_SMOKE', all_pass=True, source_hashes=spec['source_hashes'],
        models=models, source_bundle_sha256=sha('src/lanes/c4/eval/separator_sources.json'),
        pin_sha256=sha('src/lanes/c4/eval/separator_pins.json'), runtime=runtime,
        packages={n: importlib.metadata.version(n) for n in ['demucs','einops','beartype','rotary-embedding-torch']},
        gpu=torch.cuda.get_device_name(0), used_gpus=1, gpu_h=None,
        gpu_hours_scope='One visible T4 used; full Kaggle reservation duration unavailable',
        setup_s=setup_s, wall_s=time.perf_counter()-started, metric_calls=0, training_steps=0,
        official_split='train', prior_saved_stem_parity='NOT_VALIDATED',
        scope='Execution and unchanged native vocal mapping; residual identity is not quality evidence')
    (out/'result.json').write_text(json.dumps(receipt, indent=2, allow_nan=False)+'\n')
