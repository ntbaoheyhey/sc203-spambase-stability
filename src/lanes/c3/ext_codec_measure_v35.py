"""Private GPU measurement of clean and codec vocal estimates for C1-161."""
from concurrent.futures import ThreadPoolExecutor
import gc
import json
from pathlib import Path
import shutil
import time

from ext_codec_effects_v35 import FRAMES, RATE, distance_rows, effect_rows, source_root, write_json, write_table


def full_mix(stage, row):
    import numpy as np
    import soundfile as sf
    from localisation_metric_helpers import sha
    source = stage / row['mixture_path']
    if sha(source) != row['mixture_sha256']:
        raise ValueError('Registered mixture checksum mismatch')
    audio, sr = sf.read(source, dtype='float32', always_2d=True)
    if sr != RATE or audio.shape != (int(row['frames']), 2) or not np.isfinite(audio).all():
        raise ValueError('Invalid full stereo mixture')
    return audio


def write_float(path, wave):
    import soundfile as sf
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix('.tmp.wav')
    sf.write(tmp, wave, RATE, subtype='FLOAT')
    tmp.replace(path)


def render_mixes(spec, stage, out, previous, deadline):
    import numpy as np
    import torch
    from ext_oracle.model import IADDecoder
    from ext_oracle.render import PR5_HELPER_SHA, make_vae_native_geometry, render_waveform
    from ext_oracle.train import load_vae
    from localisation_metric_helpers import sha
    from src.lanes.c3.eval.extractors import mounted
    if sha(Path('ext_oracle/vendor/fullsong_chunking.py')) != PR5_HELPER_SHA:
        raise ValueError('PR5 helper mismatch')
    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.allow_tf32 = True
    torch.backends.cudnn.benchmark = False
    torch.set_num_threads(2)
    runtime = mounted('k0-stage/result.json', spec['pin']['runtime_sha256']).parent
    # The original C2 renderer at w=0 calls only the frozen base decoder.
    model = IADDecoder(load_vae(runtime / 'runtime/vae/vae', 'cuda:0')).to('cuda:0').eval().requires_grad_(False)
    geometry = make_vae_native_geometry(model.hop, 645, RATE)
    if geometry.chunk_size != FRAMES or any(p.dtype != torch.float32 for p in model.parameters()):
        raise ValueError('Frozen model precision or geometry differs')
    rendered = {}
    for row in spec['rows']:
        if time.monotonic() >= deadline:
            break
        sid = row['source_id']
        rel = Path('codec') / (sid + '.wav')
        meta = rel.with_suffix('.json')
        if previous and (previous / meta).is_file():
            old = json.loads((previous / meta).read_text())
            if (old['recipe'] != spec['recipe'] or old['mixture_sha256'] != row['mixture_sha256']
                    or sha(previous / rel) != old['cv_sha256']):
                raise ValueError('Resume codec waveform differs from its registered input or recipe')
            (out / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(previous / rel, out / rel)
            write_json(out / meta, old)
            rendered[sid] = old
            continue
        audio = full_mix(stage, row)
        clean = torch.from_numpy(np.ascontiguousarray(audio.T)).to('cuda:0')
        with torch.inference_mode(), torch.autocast('cuda', enabled=False):
            wave, info = render_waveform(model, clean, None, geometry, [0.0])[0.0]
        expected_starts = list(range(0, len(audio), geometry.stride))
        if (info['starts'] != expected_starts or info['valid_samples'] !=
                [min(geometry.chunk_size, len(audio) - start) for start in expected_starts]
                or wave.shape != audio.shape or wave.dtype != np.float32 or info['fitted_gain'] or info['fitted_lag']):
            raise ValueError('Rendered clean oracle does not cover the registered waveform')
        write_float(out / rel, wave)
        entry = dict(info, recipe=spec['recipe'], mixture_sha256=row['mixture_sha256'], cv_sha256=sha(out / rel),
                     input_frames=len(audio), output_frames=len(wave), hop=geometry.hop_length, stride=geometry.stride)
        write_json(out / meta, entry)
        rendered[sid] = entry
    return rendered


def restore_pair(previous, out, folder, recipe, row, model, cv_sha):
    from localisation_metric_helpers import sha
    if not previous or not (previous / folder / 'pair.json').is_file():
        return None
    src = previous / folder
    record = json.loads((src / 'pair.json').read_text())
    if (record['recipe'], record['source_id'], record['model'], record['vocal_sha256'], record['cv_sha256']) != (
            recipe, row['source_id'], model, row['vocal_sha256'], cv_sha):
        raise ValueError('Resume pair does not match this measurement')
    for key in ('C', 'Cv'):
        if sha(src / (key + '.wav')) != record['stem_sha256'][key]:
            raise ValueError('Resume vocal estimate checksum differs')
    shutil.copytree(src, out / folder)
    return record


def measure(spec, root, stage, out):
    import numpy as np
    import soundfile as sf
    from localisation_metric_helpers import distance, read, sha
    from src.lanes.c3.eval.extractors import prepare_runtime, ResidualExtractor
    started = time.monotonic()
    deadline = started + spec['worker_seconds']
    models = spec['pin']['models']
    measured, failures = {}, {}
    runtime = {}
    previous = source_root(root, spec['resume']) if spec.get('resume') else None
    if previous and json.loads((previous / 'result.json').read_text())['recipe'] != spec['recipe']:
        raise ValueError('Resume run used a different design or frozen recipe')

    def checkpoint(stage_name):
        rows = distance_rows(spec, measured, failures)
        if stage_name in ('FINISHED', 'ERROR'):
            write_table(out / 'distances.csv', rows)
            write_table(out / 'effects.csv', effect_rows(rows, models))
        wall = time.monotonic() - started
        status = 'COMPLETE' if len(measured) == len(rows) else 'PARTIAL'
        write_json(out / 'result.json', dict(status=status, stage=stage_name, split='EXT', design=spec['design'],
                   recipe=spec['recipe'], n_requested=len(spec['rows']), n_measured_pairs=len(measured),
                   n_eligible=sum(r['eligible'] for r in rows), models=models, frames=FRAMES, sample_rate=RATE,
                   native_frames=1323000, runtime=runtime, worker_wall_seconds=wall,
                   gpu_hours=wall * runtime.get('n_gpu', 0) / 3600, resumed_from=spec.get('resume')))

    checkpoint('SETUP')
    try:
        assets, _ = prepare_runtime(spec['pin'], spec['bundle'])
        import torch
        ngpu = torch.cuda.device_count()
        if ngpu < 1:
            raise RuntimeError('Kaggle GPU is required')
        runtime.update(n_gpu=ngpu, devices=[torch.cuda.get_device_name(i) for i in range(ngpu)],
                       torch=str(torch.__version__), cuda=torch.version.cuda, cudnn=torch.backends.cudnn.version(),
                       codec_precision='FP32', codec_tf32=True, separator_tf32=False, autocast=False,
                       renderer='C_ORACLE_ROUNDTRIP', posterior='mode')
        rendered = render_mixes(spec, stage, out, previous, deadline)
        gc.collect()
        torch.cuda.empty_cache()
        device = {m: i % ngpu for i, m in enumerate(models)}
        nets = {m: ResidualExtractor(m, assets, Path.cwd(), device=f'cuda:{device[m]}') for m in models}
        if torch.backends.cuda.matmul.allow_tf32 or torch.backends.cudnn.allow_tf32:
            raise ValueError('Separator TF32 setting differs from v29')
        checkpoint('SEPARATION')

        def on_device(names, clean, codec, original, row, cv_sha):
            results = {}
            for model in names:
                with torch.cuda.device(device[model]):
                    stems = {k: np.ascontiguousarray(nets[model](x)[0][0].T) for k, x in [('C', clean), ('Cv', codec)]}
                folder = out / 'stems' / row['source_id'] / model
                for key, wave in stems.items():
                    if wave.shape != (FRAMES, 2) or wave.dtype != np.float32 or not np.isfinite(wave).all():
                        raise ValueError('Separator changed time support or produced invalid samples')
                    write_float(folder / (key + '.wav'), wave)
                record = dict(source_id=row['source_id'], model=model, recipe=spec['recipe'],
                              vocal_sha256=row['vocal_sha256'], cv_sha256=cv_sha,
                              stem_sha256={k: sha(folder / (k + '.wav')) for k in stems},
                              d_clean_original=distance(stems['C'], original),
                              d_codec_original=distance(stems['Cv'], original), d_codec_clean=distance(stems['Cv'], stems['C']))
                write_json(folder / 'pair.json', record)
                results[model] = record
            return results

        with ThreadPoolExecutor(max_workers=ngpu) as pool:
            for row in spec['rows']:
                if time.monotonic() >= deadline:
                    break
                sid = row['source_id']
                if sid not in rendered:
                    break
                cv_sha = rendered[sid]['cv_sha256']
                need = []
                for model in models:
                    record = restore_pair(previous, out, Path('stems') / sid / model,
                                          spec['recipe'], row, model, cv_sha)
                    if record is None:
                        need.append(model)
                    else:
                        measured[sid, model] = record
                if not need:
                    continue
                clean = np.ascontiguousarray(full_mix(stage, row)[:FRAMES].T)
                cv_full, sr = sf.read(out / 'codec' / (sid + '.wav'), dtype='float32', always_2d=True)
                if sr != RATE or cv_full.shape != (int(row['frames']), 2):
                    raise ValueError('Exported codec support differs')
                codec = np.ascontiguousarray(cv_full[:FRAMES].T)
                original = read(stage, dict(path=row['vocal_path'], sha256=row['vocal_sha256']))
                if not np.isclose(float(np.mean(original * original)), spec['energies'][sid], rtol=1e-13, atol=0):
                    raise ValueError('Original stem energy differs from its published coverage row')
                groups = [[m for m in need if device[m] == i] for i in range(ngpu)]
                pending = [(group, pool.submit(on_device, group, clean, codec, original, row, cv_sha))
                           for group in groups if group]
                for group, future in pending:
                    try:
                        for model, record in future.result().items():
                            measured[sid, model] = record
                    except (RuntimeError, ValueError, OSError) as err:
                        for model in group:
                            path = out / 'stems' / sid / model / 'pair.json'
                            if path.is_file():
                                measured[sid, model] = json.loads(path.read_text())
                            else:
                                failures[sid, model] = type(err).__name__ + ' ' + str(err)[:240]
                checkpoint('SEPARATION')
                print(sid, len(measured), 'of', len(spec['rows']) * len(models), flush=True)
        checkpoint('FINISHED')
    except Exception:
        checkpoint('ERROR')
        raise
