"""Kaggle-only SM5 PR5 latent extraction with per-item durable checkpoints."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from urllib.parse import urlparse
import urllib.request
from .transport import RowCache, retrieve, validate_staged_record

BASE = Path('src/lanes/c3/latent')
OUT = Path('c3-v33-latents')
ROW_CACHE = RowCache()


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1048576), b''):
            digest.update(block)
    return digest.hexdigest()


def write_json(path, value):
    path = Path(path)
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')
    temporary.replace(path)


def stage(item, spec):
    import numpy as np
    import soundfile as sf
    dataset = spec['dataset']
    wrapped = ROW_CACHE.get(item, spec)
    raw = wrapped['row']
    meta = json.loads(raw['meta']) if isinstance(raw['meta'], str) else raw['meta']
    assert wrapped['row_idx'] == item['global_index'] and raw['id'] == item['row_id']
    assert str(meta['source_id']) == item['source_id'] and meta['split'] == 'train'
    for key in ('prompt', 'clip_start', 'clip_end', 'hidden_clipping', 'degradation_tracking'):
        assert meta.get(key) == item.get(key), key
    assert meta['degradations_specifics'] == item['types']
    folder = OUT / 'items' / item['row_id']
    folder.mkdir(parents=True, exist_ok=True)
    hashes = {}
    waves = {}
    for role, column in (('X', 'input_flac'), ('C', 'gt_flac')):
        url = raw[column][0]['src']
        parts = urlparse(url)
        prefix = f'/cached-assets/{dataset}/--/{spec["dataset_revision"]}/--/default/train/{item["global_index"]}/{column}/'
        assert parts.scheme == 'https' and parts.netloc == 'datasets-server.huggingface.co'
        assert parts.path.startswith(prefix), 'Unpinned input revision'
        target = folder / (role + '.flac')
        def download():
            temporary = target.with_suffix('.partial')
            size = 0
            with urllib.request.urlopen(url, timeout=90) as response, temporary.open('wb') as stream:
                for block in iter(lambda: response.read(131072), b''):
                    size += len(block)
                    assert size <= 20_000_000, 'Unexpected audio object size'
                    stream.write(block)
            temporary.replace(target)
        retrieve(download)
        wave, rate = sf.read(target, dtype='float32', always_2d=True)
        assert wave.shape == (1323000, 2) and rate == 44100
        assert np.isfinite(wave).all()
        hashes[role + '_flac_sha256'] = sha(target)
        hashes[role + '_pcm_float32_sha256'] = hashlib.sha256(wave.astype('<f4').tobytes()).hexdigest()
        waves[role] = wave
    return folder, waves, hashes


def prepare_assets(spec):
    # Hub/diffusers constants are captured on import, including inside bootstrap.
    cache = Path('c3-v33-hub-cache').resolve()
    os.environ.update(HF_HUB_CACHE=str(cache), HUGGINGFACE_HUB_CACHE=str(cache),
                      HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', HF_DATASETS_OFFLINE='1',
                      PYTHONDONTWRITEBYTECODE='1', CUDA_VISIBLE_DEVICES='0')
    for key in ('HF_TOKEN', 'HUGGINGFACE_TOKEN', 'HUGGINGFACEHUB_API_TOKEN'):
        os.environ.pop(key, None)
    from src.lanes.c3.latent.c1_runtime import materialize
    materialize(json.loads((BASE / 'c1_sources.json').read_text()), Path.cwd())
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(spec['offline_bootstrap'])
    pin = json.loads((BASE / 'sonicmaster_pins.json').read_text())
    hits = [p for p in (Path('/') / 'kaggle/input').rglob('k0-stage/result.json')
            if sha(p) == spec['runtime_sha256']]
    assert len(hits) == 1, 'Pinned model runtime missing'
    runtime = hits[0].parent
    assets = json.loads(hits[0].read_text())['assets']
    expected = {r['sha256']: r for r in pin['assets']['files']}
    verified = {}
    for row in assets:
        relative = Path(row['path'])
        assert not relative.is_absolute() and '..' not in relative.parts
        assert row['sha256'] in expected
        path = runtime / relative
        assert path.stat().st_size == row['bytes'] == expected[row['sha256']]['bytes']
        assert sha(path) == row['sha256']
        verified[row['sha256']] = path
    for role in ('text', 'vae'):
        model = pin['assets']['models'][role]
        root = cache / ('models--' + model['repo'].replace('/', '--'))
        for digest, path in verified.items():
            item = expected[digest]
            if item['role'] == role:
                target = root / 'snapshots' / model['revision'] / item['path']
                target.parent.mkdir(parents=True, exist_ok=True)
                if target.exists():
                    assert target.resolve() == path.resolve()
                else:
                    target.symlink_to(path.resolve())
        (root / 'refs').mkdir(parents=True, exist_ok=True)
        (root / 'refs/main').write_text(model['revision'])
    return next(path for digest, path in verified.items()
                if expected[digest]['role'] == 'sonicmaster'
                and expected[digest]['path'] == 'model.safetensors')


def stage_only(spec):
    """Release paired C/X for the oracle smoke without waiting for SM latents."""
    global OUT
    assert (Path('/') / 'kaggle/input').is_dir()
    assert all(r['split'] in {'POOL_TRAIN','DEV_FIT'} and r['inner_split'] == 'train' for r in spec['items'])
    OUT = Path('c3-v33-waveforms')
    OUT.mkdir(exist_ok=True)
    started = time.monotonic()
    rows, failures = [], []
    requested = {item['row_id']:item for item in spec['items']}
    assert len(requested)==len(spec['items'])
    resumed = {}
    for pin in spec.get('stage_resume', []):
        hits = [p for p in (Path('/')/'kaggle/input').rglob('c3-v33-waveforms/result.json') if sha(p)==pin['result_sha256']]
        assert len(hits)==1, 'Pinned stage checkpoint missing or ambiguous'
        prior=json.loads(hits[0].read_text())
        assert prior['split_lock_sha256']==spec['split_lock_sha256']
        assert prior['n_complete']==len(prior['rows'])
        for record in prior['rows']:
            row_id=record['row_id']
            assert row_id in requested and row_id not in resumed
            validate_staged_record(record,requested[row_id],spec['split_lock_sha256'])
            source=hits[0].parent/'items'/row_id
            assert json.loads((source/'record.json').read_text())==record
            destination=OUT/'items'/row_id;destination.mkdir(parents=True,exist_ok=True)
            for file in record['files']:
                path=source/file['name']
                assert path.stat().st_size==file['bytes'] and sha(path)==file['sha256']
                shutil.copyfile(path,destination/file['name'])
            write_json(destination/'record.json',record)
            resumed[row_id]=record
    for item in spec['items']:
        try:
            if item['row_id'] in resumed:
                rows.append(resumed[item['row_id']])
                continue
            folder, waves, hashes = stage(item, spec)
            row = dict(item, **hashes, sample_rate=44100, channels=2, frames=1323000,
                       score_support=[0,1320960], split_lock_sha256=spec['split_lock_sha256'],
                       files=[dict(name=role+'.flac', sha256=sha(folder/(role+'.flac')),
                                   bytes=(folder/(role+'.flac')).stat().st_size) for role in ('C', 'X')])
            write_json(folder / 'record.json', row)
            rows.append(row)
            print(json.dumps(dict(event='PAIRED_INPUT_STAGED', row_id=item['row_id'], n_complete=len(rows))), flush=True)
        except Exception as error:
            failures.append(dict(row_id=item['row_id'], error_type=type(error).__name__))
            break
    result = dict(status='COMPLETE' if len(rows)==len(spec['items']) else 'PARTIAL_CHECKPOINT',
                  campaign='v33', purpose=spec.get('purpose','C2 oracle smoke paired inputs'), rows=rows, failures=failures,
                  n_resumed=len(resumed),
                  n_requested=len(spec['items']), n_complete=len(rows), model_calls=0, metric_calls=0,
                  split_lock_sha256=spec['split_lock_sha256'], wall_s=time.monotonic()-started)
    write_json(OUT / 'result.json', result)
    # Kaggle rejects ERROR notebooks as input mounts. A transport checkpoint
    # therefore exits normally with an explicit non-COMPLETE result, retaining
    # failure evidence and allowing the next version to validate and resume it.
    if failures:
        print(json.dumps(dict(event='STAGING_PARTIAL_CHECKPOINT',
                              n_complete=len(rows),failures=failures)),flush=True)


def main(spec, *, stage_input=None, prepared_checkpoint=None):
    stage_input = stage if stage_input is None else stage_input
    assert (Path('/') / 'kaggle/input').is_dir(), 'Model/audio work only on Kaggle'
    assert spec['engine'] == 'SM5_PR5_FP32'
    if spec['campaign'] == 'v34':
        assert all(r['split'] == 'DEV_GATE' for r in spec['items'])
    else:
        assert spec['campaign'] == 'v33'
    assert all(r['inner_split'] == 'train' and r['split'] in {'POOL_TRAIN', 'DEV_FIT', 'DEV_GATE', 'CONFIRM'} for r in spec['items'])
    OUT.mkdir(exist_ok=True)
    started = time.monotonic()
    for name, digest in spec['source_hashes'].items():
        assert sha(name) == digest, name
    checkpoint = prepare_assets(spec) if prepared_checkpoint is None else Path(prepared_checkpoint)
    import numpy as np
    import soundfile as sf
    import torch
    import yaml
    from diffusers import AutoencoderOobleck
    from safetensors.torch import load_file
    assert torch.cuda.is_available()
    vendor = BASE / 'vendor/SM5'
    sys.path.insert(0, str(vendor.resolve()))
    from model import TangoFlux
    from fullsong_chunking import make_vae_native_geometry, make_overlapping_chunks, crossfade_and_trim
    from src.lanes.c3.latent.resume import copy_resume_files
    prior = {}
    for pin in spec.get('resume_receipts', []):
        candidates = [p for p in (Path('/') / 'kaggle/input').rglob('record.json') if sha(p) == pin['sha256']]
        assert len(candidates) == 1
        record = copy_resume_files(candidates[0], OUT / 'items', spec, prior)
        prior[record['row_id']] = record
    first = next((r for r in spec['items'] if r['row_id'] not in prior), None)
    first_staged = stage_input(first, spec) if first else None
    cli_reference = None
    if first and spec.get('verify_author_first'):
        folder = first_staged[0]
        cli_reference = folder / 'S_author_reference.wav'
        with (OUT / 'author_cli.log').open('w') as log:
            subprocess.run([sys.executable, '-B', str(vendor / 'infer_single.py'),
                            '--ckpt', str(checkpoint), '--input', str(folder / 'X.flac'),
                            '--prompt', first['prompt'], '--output', str(cli_reference)],
                           stdout=log, stderr=subprocess.STDOUT, check=True, timeout=600)
    cfg = yaml.safe_load((vendor / 'configs/tangoflux_config.yaml').read_text())['model']
    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.allow_tf32 = True
    model = TangoFlux(config=cfg)
    weights = load_file(str(checkpoint))
    incompatible = model.load_state_dict(weights, strict=False)
    assert not incompatible.unexpected_keys
    assert set(incompatible.missing_keys) <= {'text_encoder.encoder.embed_tokens.weight'}
    del weights
    model.to('cuda').eval().requires_grad_(False)
    vae = AutoencoderOobleck.from_pretrained('stabilityai/stable-audio-open-1.0', subfolder='vae',
        revision=json.loads((BASE/'sonicmaster_pins.json').read_text())['assets']['models']['vae']['revision'],
        cache_dir=str(Path('c3-v33-hub-cache').resolve()),
        local_files_only=True).to('cuda').eval().requires_grad_(False)
    geometry = make_vae_native_geometry(vae_hop_length=vae.hop_length,
        model_audio_seq_len=model.audio_seq_len, vae_sample_rate=vae.sampling_rate)
    completed = list(prior.values())
    failures = []
    artifact_bytes = sum(file['bytes'] for row in completed for file in row['files'])
    for item in spec['items']:
        if item['row_id'] in prior:
            continue
        if time.monotonic() - started >= spec.get('checkpoint_deadline_s', 39600):
            break
        if artifact_bytes + 128_000_000 > spec.get('max_artifact_bytes', 18_000_000_000):
            break
        begin = time.monotonic()
        try:
            folder, waves, hashes = first_staged if item is first else stage_input(item, spec)
            with torch.inference_mode():
                audio = torch.from_numpy(waves['X'].T.copy()).to('cuda')
                chunks = make_overlapping_chunks(audio, geometry)
                z_x = vae.encode(torch.stack(chunks)).latent_dist.mode()
                assert z_x.dtype == torch.float32 and z_x.shape[-1] == 645
                predicted, decoded, codec = [], [], []
                carry = None
                for z in z_x:
                    pred = model.inference_flow(z[None].transpose(1, 2), item['prompt'],
                        audiocond_latents=carry, num_inference_steps=10, timesteps=None,
                        guidance_scale=1.0, duration=30, seed=0, disable_progress=True,
                        num_samples_per_prompt=1, callback_on_step_end=None, solver='Euler')
                    predicted.append(pred.transpose(2, 1).cpu())
                    wave = vae.decode(pred.transpose(2, 1)).sample.cpu().clamp(-1.0, 1.0)
                    assert wave.shape[-1] == geometry.chunk_size and torch.isfinite(wave).all()
                    decoded.append(wave)
                    codec.append(vae.decode(z[None]).sample.cpu().clamp(-1.0, 1.0))
                    carry = vae.encode(wave[:, :, -geometry.overlap:].to('cuda')).latent_dist.mode().transpose(1, 2)
                    assert carry.shape[1] == 215
                restored = crossfade_and_trim(decoded, geometry, audio.shape[-1]).squeeze(0).T.numpy()
                cv = crossfade_and_trim(codec, geometry, audio.shape[-1]).squeeze(0).T.numpy()
                z_hat = torch.cat(predicted).numpy()
                assert z_hat.dtype == np.float32 and np.isfinite(z_hat).all()
                np.savez(folder / 'latents.npz', z_hat=z_hat, z_x=z_x.cpu().numpy())
                sf.write(folder / 'S.wav', restored, 44100, subtype='PCM_16')
                sf.write(folder / 'S_FLOAT.wav', restored, 44100, subtype='FLOAT')
                sf.write(folder / 'Cv_FLOAT.wav', cv, 44100, subtype='FLOAT')
            parity = None
            if item is first and cli_reference:
                ref, rate = sf.read(cli_reference, dtype='float32', always_2d=True)
                current, _ = sf.read(folder / 'S.wav', dtype='float32', always_2d=True)
                assert ref.shape == current.shape == (1323000, 2) and rate == 44100
                delta = float(np.max(np.abs(ref - current)))
                parity = dict(max_abs_pcm_delta=delta, exact_pcm=np.array_equal(ref, current),
                              technical_tolerance=0.0001, scope='one TRAIN item, author CLI vs persistent extraction')
                assert delta <= 0.0001, 'Author CLI waveform parity requires diagnosis'
            files = [dict(name=p.name, bytes=p.stat().st_size, sha256=sha(p))
                     for p in sorted(folder.iterdir()) if p.suffix in {'.wav', '.flac', '.npz'}]
            row = dict(item, **hashes, files=files, engine=spec['engine'], seed=0,
                contract_sha256=spec['contract_sha256'], split_lock_sha256=spec['split_lock_sha256'],
                dataset_revision=spec['dataset_revision'], source_hashes=spec['source_hashes'],
                latent_shape=list(z_hat.shape), latent_dtype='float32', author_export='PCM_16', internal_export='FLOAT',
                starts=[i * geometry.stride for i in range(len(chunks))],
                valid_samples=[min(geometry.chunk_size, 1323000-i*geometry.stride) for i in range(len(chunks))],
                sample_rate=44100, input_frames=1323000, score_support=[0,1320960],
                chunk_samples=geometry.chunk_size, overlap_samples=geometry.overlap,
                author_cli_parity=parity, wall_s=time.monotonic()-begin)
            write_json(folder / 'record.json', row)
            completed.append(row)
            artifact_bytes += sum(file['bytes'] for file in files)
            print(json.dumps(dict(event='LATENT_ITEM_COMPLETE', row_id=item['row_id'],
                                  split=item['split'], n_complete=len(completed), wall_s=row['wall_s'])), flush=True)
        except Exception as error:
            failures.append(dict(row_id=item['row_id'], error_type=type(error).__name__))
            break
    complete_ids = {r['row_id'] for r in completed}
    result = dict(status='COMPLETE' if len(complete_ids) == len(spec['items']) else 'PARTIAL_CHECKPOINT',
        campaign=spec['campaign'], engine=spec['engine'], account=spec['account'], n_requested=len(spec['items']),
        n_complete=len(complete_ids), remaining_ids=[r['row_id'] for r in spec['items'] if r['row_id'] not in complete_ids],
        failures=failures, contract_sha256=spec['contract_sha256'], split_lock_sha256=spec['split_lock_sha256'],
        wall_s=time.monotonic()-started, artifact_bytes=artifact_bytes,
        metrics_computed=0, audio_or_latents_local_to_mac=False,
        items=[dict(row_id=r['row_id'], source_id=r['source_id'], split=r['split'],
                    record_sha256=sha(OUT/'items'/r['row_id']/'record.json')) for r in completed],
        runtime=dict(python=sys.version.split()[0], torch=torch.__version__, numpy=np.__version__,
                     cuda=torch.version.cuda, gpu=torch.cuda.get_device_name(0),
                     tf32_matmul=torch.backends.cuda.matmul.allow_tf32, tf32_cudnn=torch.backends.cudnn.allow_tf32))
    write_json(OUT / 'result.json', result)
    print(json.dumps({k:v for k,v in result.items() if k != 'items'}), flush=True)
    if failures:
        print(json.dumps(dict(event='LATENT_PARTIAL_CHECKPOINT', failures=failures,
                              n_complete=len(complete_ids))), flush=True)
