"""Generate one shared copy of each C1-163 X, predicted PR5 latent and PCM16 S on private Kaggle."""
import hashlib
import json
import os
from pathlib import Path
import time

RATE = 44100
FRAMES = 1323000
SUPPORT = 1320960
GROUP = {'dark': 'EQ', 'xband': 'EQ', 'comp': 'Dynamics', 'volume': 'Amplitude'}


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def json_file(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2) + '\n')
    temp.replace(path)


def degrade(wave, item):
    import numpy as np
    from ext_author_effects import apply_peak_eq, compress_audio_file, lower_volume, normalize, reduce_darkness
    effect = item['effect']
    tracking = json.loads(item['degradation_tracking'])
    if [g for g, params in tracking.items() if params] != [GROUP[effect]] or tracking[GROUP[effect]][0] != effect:
        raise ValueError('C1-163 requires the exact registered single effect')
    params = tracking[GROUP[effect]][1]
    audio = wave.T
    audio = audio - np.mean(audio, axis=1, keepdims=True)
    if effect == 'dark':
        audio = reduce_darkness(audio, RATE, gain_db=params[0])
    elif effect == 'xband':
        n_bands, gains = params
        if n_bands != len(gains):
            raise ValueError('Wrong number of band gains')
        bands = np.geomspace(40, 16000, n_bands)
        q = bands[-1] / (bands[-1] - bands[-2]) / 2
        audio = apply_peak_eq(audio, bands, q, np.asarray(gains), RATE)
    elif effect == 'comp':
        threshold, ratio, attack, release, gain = params
        audio = compress_audio_file(audio.T, threshold_db=threshold, ratio=ratio, attack_ms=attack,
                                    release_ms=release, manual_gain_db=gain, fs=RATE).T
    else:
        audio = lower_volume(audio, params[0])
    audio = audio - np.mean(audio, axis=1, keepdims=True)
    peak = float(np.max(np.abs(audio)))
    renormalized = effect != 'volume' and peak > 1
    if renormalized:
        audio = normalize(audio) * (int(item['peak_percent_if_over_one']) / 100)
    if audio.T.shape != wave.shape or not np.isfinite(audio).all():
        raise ValueError('Degradation changed the registered support or generated nonfinite samples')
    return audio.T, dict(peak_before_conditional_normalization=peak, normalized=renormalized,
                         peak_before_export=float(np.max(np.abs(audio))))


def load_pr5(checkpoint):
    import sys
    import torch
    import yaml
    from diffusers import AutoencoderOobleck
    from safetensors.torch import load_file
    from src.lanes.c3.latent.worker import BASE
    vendor = BASE / 'vendor/SM5'
    sys.path.insert(0, str(vendor.resolve()))
    from model import TangoFlux
    from fullsong_chunking import make_vae_native_geometry
    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.allow_tf32 = True
    torch.backends.cudnn.benchmark = False
    model = TangoFlux(config=yaml.safe_load((vendor / 'configs/tangoflux_config.yaml').read_text())['model'])
    weights = load_file(str(checkpoint))
    missing, extra = model.load_state_dict(weights, strict=False)
    if extra or set(missing) - {'text_encoder.encoder.embed_tokens.weight'}:
        raise ValueError('Wrong PR5 checkpoint structure')
    del weights
    model.to('cuda').eval().requires_grad_(False)
    assets = json.loads((BASE / 'sonicmaster_pins.json').read_text())['assets']
    vae = AutoencoderOobleck.from_pretrained('stabilityai/stable-audio-open-1.0', subfolder='vae',
            revision=assets['models']['vae']['revision'], cache_dir=str(Path('c3-v33-hub-cache').resolve()),
            local_files_only=True).to('cuda').eval().requires_grad_(False)
    geometry = make_vae_native_geometry(vae.hop_length, model.audio_seq_len, vae.sampling_rate)
    if (geometry.hop_length, geometry.chunk_size, geometry.stride, geometry.overlap) != (2048, SUPPORT, 880640, 440320):
        raise ValueError('PR5 geometry differs from C1-163')
    if any(p.dtype != torch.float32 for net in (model, vae) for p in net.parameters() if p.is_floating_point()):
        raise ValueError('PR5 requires FP32')
    return model, vae, geometry


def render_x(wave, prompt, model, vae, geometry):
    import numpy as np
    import torch
    from fullsong_chunking import make_overlapping_chunks, crossfade_and_trim
    if wave.shape != (FRAMES, 2) or wave.dtype != np.float32:
        raise ValueError('PR5 requires reloaded, full-length stereo X')
    with torch.inference_mode(), torch.autocast('cuda', enabled=False):
        x = torch.from_numpy(np.ascontiguousarray(wave.T)).to('cuda')
        chunks = make_overlapping_chunks(x, geometry)
        z_x = vae.encode(torch.stack(chunks)).latent_dist.mode()
        predicted, decoded = [], []
        carry = None
        for z in z_x:
            pred = model.inference_flow(z[None].transpose(1, 2), prompt, audiocond_latents=carry,
                    num_inference_steps=10, timesteps=None, guidance_scale=1.0, duration=30, seed=0,
                    disable_progress=True, num_samples_per_prompt=1, callback_on_step_end=None, solver='Euler')
            nct = pred.transpose(2, 1)
            predicted.append(nct.cpu())
            raw = vae.decode(nct).sample.cpu()
            if raw.shape != (1, 2, geometry.chunk_size) or not torch.isfinite(raw).all():
                raise ValueError('Invalid decoded chunk')
            bounded = raw.clamp(-1, 1)
            decoded.append(bounded)
            carry = vae.encode(bounded[:, :, -geometry.overlap:].to('cuda')).latent_dist.mode().transpose(1, 2)
            if carry.shape[1] != 215:
                raise ValueError('Wrong PR5 carry')
        restored = crossfade_and_trim(decoded, geometry, FRAMES).squeeze(0).T.contiguous().numpy()
        predicted = torch.cat(predicted).numpy()
        encoded = z_x.cpu().numpy()
    if (restored.shape != wave.shape or restored.dtype != np.float32 or not np.isfinite(restored).all()
            or any(z.shape != (2,64,645) or z.dtype != np.float32 or not np.isfinite(z).all() for z in (predicted, encoded))):
        raise ValueError('Native support or latent geometry changed')
    return restored, predicted, encoded


def reload_export(path, expected, subtype, format_name):
    import numpy as np
    import soundfile as sf
    sf.write(path, expected, RATE, format=format_name, subtype=subtype)
    decoded, sr = sf.read(path, dtype='float32', always_2d=True)
    if sr != RATE or sf.info(path).subtype != subtype or decoded.shape != expected.shape or not np.isfinite(decoded).all():
        raise ValueError('Export does not round trip on the native support')
    error = float(np.max(np.abs(decoded - expected)))
    if error > (1.0001 / 32768 if subtype == 'PCM_16' else 0):
        raise ValueError('Export changed gain or timing')
    return decoded, error


def row_files(out, item, spec, stage, networks):
    import numpy as np
    import soundfile as sf
    sid = item['source_id']
    source = spec['catalog'][sid]
    folder = out / 'items' / item['row_id']
    folder.mkdir(exist_ok=True, parents=True)
    source_path = stage / source['mixture_path']
    if digest(source_path) != source['mixture_sha256']:
        raise ValueError('Registered clean mixture hash differs')
    clean, sr = sf.read(source_path, dtype='float32', always_2d=True)
    if sr != RATE or clean.shape != (FRAMES, 2) or not np.isfinite(clean).all():
        raise ValueError('Registered clean crop differs')
    clean_pcm = hashlib.sha256(clean.astype('<f4',copy=False).tobytes()).hexdigest()
    if clean_pcm != source['mixture_pcm_sha256']:
        raise ValueError('Registered clean PCM differs')
    corrupted, level = degrade(clean, item)
    x, x_error = reload_export(folder/'X.flac', corrupted, 'PCM_16', 'FLAC')
    s_float, predicted, encoded = render_x(x, item['prompt'], *networks)
    s, s_error = reload_export(folder/'S.wav', s_float, 'PCM_16', 'WAV')
    reload_export(folder/'S_FLOAT.wav', s_float, 'FLOAT', 'WAV')
    np.savez(folder/'latents.npz', z_hat=predicted, z_x=encoded)

    def locator(name):
        f = folder/name
        return dict(ref=spec['ref'], version=1, path=f.as_posix(), sha256=digest(f))

    identity = {k:item[k] for k in ('row_id','source_id','effect','prompt')}
    row = dict(identity,status='READY',x=locator('X.flac'),s=locator('S.wav'),
               latent=locator('latents.npz'),s_float=locator('S_FLOAT.wav'),reason='')
    level.update(row_id=item['row_id'],source_id=sid,effect=item['effect'],train_recipe_row_id=item['train_recipe_row_id'],
                 crop_start_frame=source['crop_start_frame'],crop_stop_frame_exclusive=source['crop_stop_frame_exclusive'],
                 frames=FRAMES,score_frames=SUPPORT,sample_rate=RATE,channels=2,latent_shape=list(predicted.shape),
                 starts=[0,880640],valid_samples=[1320960,442360],peak_c=float(np.max(np.abs(clean))),
                 peak_x=float(np.max(np.abs(x))),peak_s=float(np.max(np.abs(s))),
                 rms_c=float(np.sqrt(np.mean(clean.astype(np.float64)**2))),
                 rms_x=float(np.sqrt(np.mean(x.astype(np.float64)**2))),rms_s=float(np.sqrt(np.mean(s.astype(np.float64)**2))),
                 x_export_max_error=x_error,s_export_max_error=s_error,clean_sha256=source['mixture_sha256'])
    record = dict(design_commit=spec['design'],row=row,levels=level)
    json_file(folder/'record.json',record)
    return record


def run_partition(spec, out, stage, items, checkpoint, deadline, device):
    os.environ['CUDA_VISIBLE_DEVICES'] = device
    networks = load_pr5(checkpoint)
    for item in items:
        if time.monotonic() >= deadline:
            break
        try:
            row_files(out, item, spec, stage, networks)
            print('EXT_SHARED_READY', item['row_id'], flush=True)
        except Exception as error:
            json_file(out/'items'/item['row_id']/'error.json',
                      {'reason': type(error).__name__ + ' ' + str(error)[:350]})
            print('EXT_SHARED_ERROR', item['row_id'], type(error).__name__, str(error)[:180], flush=True)
            break


def restore(spec, out, root):
    import shutil
    restored = {}
    for ref in spec.get('previous', []):
        slug = ref.split('/')[1]
        base, = [p.parent for p in root.rglob('ext_shared/result.json') if slug in p.parts]
        summary = json.loads((base/'result.json').read_text())
        if summary['design_commit'] != spec['design'] or summary['generator'] != spec['generator']:
            raise ValueError('Previous shard belongs to a different frozen recipe')
        for item in spec['items']:
            key = item['row_id']
            folder = base/'items'/key
            record = folder/'record.json'
            if not record.is_file():
                continue
            value = json.loads(record.read_text())
            row = value['row']
            if value['design_commit'] != spec['design'] or any(row[k] != item[k] for k in ('row_id','source_id','effect','prompt')):
                raise ValueError('Previous row differs from the registered slot')
            checks = {}
            for k in ('x','s','s_float','latent'):
                loc = row[k]
                filename = Path(loc['path']).name
                if loc['path'] != f'ext_shared/items/{key}/{filename}' or digest(folder/filename) != loc['sha256']:
                    raise ValueError('Invalid resume audio or latent')
                checks[k] = loc['sha256']
            if key in restored:
                if restored[key] != checks:
                    raise ValueError('Conflicting private checkpoints for ' + key)
                continue
            target = out/'items'/key
            target.mkdir(parents=True,exist_ok=True)
            for k in checks:
                filename = Path(row[k]['path']).name
                shutil.copyfile(folder/filename,target/filename)
                row[k]['ref'] = spec['ref']
            json_file(target/'record.json',value)
            restored[key] = checks
    return restored


def publish(spec, out, started, ngpu, final=False, failure=''):
    import csv
    levels = []
    n_ready = 0
    for shard_id in spec['shards']:
        rows = []
        for item in (r for r in spec['items'] if r['shard_id'] == shard_id):
            folder = out/'items'/item['row_id']
            if (folder/'record.json').is_file():
                record = json.loads((folder/'record.json').read_text())
                row = record['row']
                levels.append(record['levels'])
                n_ready += 1
            else:
                reason = failure or 'WORKER_DEADLINE_OR_PENDING'
                if (folder/'error.json').is_file():
                    reason = json.loads((folder/'error.json').read_text())['reason']
                identity = {k:item[k] for k in ('row_id','source_id','effect','prompt')}
                row = dict(identity,status='ERROR' if final else 'PENDING',x=None,s=None,latent=None,s_float=None,reason=reason)
            rows.append(row)
        manifest = dict(design_commit=spec['design'], shard_id=shard_id, status='FINAL' if final else 'PARTIAL', rows=rows)
        if len(rows) != 20 or len({r['row_id'] for r in rows}) != 20:
            raise ValueError('Expected 20 unique rows per shard')
        json_file(out/(shard_id+'.json'),manifest)
    if levels:
        temp = out/'levels.tmp'
        with temp.open('w',newline='') as f:
            writer = csv.DictWriter(f, fieldnames=list(levels[0]))
            writer.writeheader()
            writer.writerows(levels)
        temp.replace(out/'levels.csv')
    wall = time.monotonic() - started
    json_file(out/'result.json',dict(design_commit=spec['design'], generator=spec['generator'], ref=spec['ref'],
              shards=spec['shards'], n_sources=len({r['source_id'] for r in spec['items']}), n_requested=len(spec['items']),
              n_ready=n_ready, status='COMPLETE' if n_ready==len(spec['items']) else 'PARTIAL',
              wall_s=wall, n_gpu=ngpu, gpu_hours=ngpu*wall/3600, failure=failure))


def main(spec, out):
    import multiprocessing as mp
    import subprocess
    import sys
    started = time.monotonic()
    deadline = started + spec['worker_seconds']
    root = Path.cwd().parent / 'input'
    if root.parent.name != 'kaggle' or not root.is_dir():
        raise RuntimeError('EXT audio and inference run on Kaggle')
    for name, body in spec.pop('files').items():
        path = Path(name)
        if path.is_absolute() or '..' in path.parts:
            raise ValueError('Unexpected packaged code path')
        path.parent.mkdir(exist_ok=True,parents=True)
        path.write_text(body)
    sys.path.insert(0,str(Path.cwd()))
    out.mkdir(exist_ok=True)
    ngpu = 0
    publish(spec,out,started,ngpu)
    try:
        slug = spec['stage'].split('/')[1]
        origin, = [p for p in root.rglob('c3-v33-ext-clean/result.json') if slug in p.parts]
        retained = restore(spec,out,root)
        items = [r for r in spec['items'] if r['row_id'] not in retained]
        if items:
            ngpu = int(subprocess.check_output([sys.executable,'-c','import torch; print(torch.cuda.device_count())'],text=True))
            if ngpu < 1:
                raise RuntimeError('GPU missing')
            visible = os.environ.get('CUDA_VISIBLE_DEVICES')
            devices = visible.split(',') if visible and visible != 'all' else list(map(str,range(ngpu)))
            devices = devices[:min(ngpu,2)]
            from src.lanes.c3.latent.worker import prepare_assets
            checkpoint = prepare_assets(spec)
            children = []
            ctx = mp.get_context('spawn')
            for i, device in enumerate(devices):
                batch = items[i::len(devices)]
                if batch:
                    process = ctx.Process(target=run_partition,args=(spec,out,origin.parent.parent,batch,checkpoint,deadline,device))
                    process.start()
                    children.append(process)
            for process in children:
                process.join(max(1,deadline+65-time.monotonic()))
                if process.is_alive():
                    process.terminate()
                    process.join(10)
            exits = [str(p.exitcode) for p in children if p.exitcode]
            if exits:
                raise RuntimeError('Partition exit codes ' + ', '.join(exits))
        publish(spec,out,started,ngpu,final=True)
    except Exception as error:
        publish(spec,out,started,ngpu,final=True,failure=type(error).__name__+' '+str(error)[:250])
        raise
