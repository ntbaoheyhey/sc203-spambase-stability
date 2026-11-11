"""Fixed train-dev SonicMaster inference with reusable, hashed latents; no training/metrics."""
from pathlib import Path
import collections
import hashlib
import json
import time


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(8*1024*1024), b''):
            digest.update(block)
    return digest.hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def write(path, value):
    with Path(path).open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write('\n')


def validate_support(rows, summary, manifest_hash, lfs_hash):
    assert summary['status'] == 'COMPLETE_VERIFIED_TRAIN_AUDIO'
    assert summary['manifest_sha256'] == manifest_hash and summary['expected_lfs_sha256'] == lfs_hash
    assert summary['test_or_validation_audio'] is False
    expected = {r['id']: r for r in rows}
    assert len(expected) == len(rows) and all(r['role'] == 'fgd-dev' and r['official_split'] == 'train' for r in rows)
    actual = {r['id']: r for r in summary['rows']}
    assert len(actual) == len(summary['rows']) and set(expected) <= set(actual)
    counts = collections.Counter(r['source_id'] for r in rows)
    assert all(count == 7 for count in counts.values())
    for sid, meta in expected.items():
        record = actual[sid]
        assert record['source_id'] == meta['source_id'] and record['role'] == meta['role']
        assert record['official_split'] == 'train' and record['metadata_row_sha256'] == meta['metadata_row_sha256']
        assert record['manifest_sha256'] == manifest_hash
        assert set(record['hashes']) == {'X', 'C'}
    return {sid: actual[sid] for sid in expected}


def verified_assets(spec):
    """Require every frozen model byte to be mounted; no network fallback."""
    by_size = collections.defaultdict(list)
    for path in Path('/kaggle/input').rglob('*'):
        if path.is_file():
            by_size[path.stat().st_size].append(path)
    dest = Path('/kaggle/temp/v21-frozen-assets')
    for pin in spec['assets']['files']:
        if pin['path'].endswith('.md'):
            continue
        matches = [p for p in by_size[pin['bytes']] if sha(p) == pin['sha256']]
        assert matches, 'Missing mounted pinned model: '+pin['role']+'/'+pin['path']
        target = dest/pin['role']/pin['path']
        target.parent.mkdir(parents=True, exist_ok=True)
        target.symlink_to(matches[0])
        assert sha(target) == pin['sha256']
    return dest


def main(spec):
    import numpy as np
    import soundfile as sf
    import torch
    import yaml
    from diffusers import AutoencoderOobleck
    from safetensors.torch import load_file
    from sonic_panel.fgd_contracts import decoded_audio_digest, verify_stored_shard
    from model import TangoFlux

    started = time.monotonic()
    assert not Path('STOP').exists()
    assert torch.cuda.is_available() and 1 <= torch.cuda.device_count() <= 2
    assert all('T4' in torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count()))
    assert {p: sha(p) for p in spec['source_hashes']} == spec['source_hashes']
    assert sha('fgd-dev.json') == spec['manifest_sha256']
    assert sha('expected-lfs.json') == spec['lfs_sha256']
    manifest, lfs = read('fgd-dev.json'), read('expected-lfs.json')
    assert manifest['role'] == 'fgd-dev' and manifest['sources'] == 64
    expected = {r['id']: r for r in manifest['rows']}
    assert all(expected[r['id']] == r for r in spec['rows'])
    candidates = [p for p in Path('/kaggle/input').rglob('fgd-audio/result.json') if sha(p) == spec['input_result_sha256']]
    assert len(candidates) == 1
    source_result = candidates[0]
    source_root = source_result.parent.parent
    summary = read(source_result)
    originals = validate_support(spec['rows'], summary, spec['manifest_sha256'], spec['lfs_sha256'])
    pins = {r['path']: r for r in lfs['files']}
    for transfer in summary['transfers']:
        assert transfer['status'] == 'VERIFIED_LFS_BYTES'
        assert transfer['expected_manifest_sha256'] == spec['lfs_sha256']
        assert transfer['dataset_revision'] == spec['dataset_revision']
        verify_stored_shard(source_root/transfer['stored_path'], pins[transfer['shard']])
    for sid, record in originals.items():
        folder = source_result.parent/sid
        assert read(folder/'receipt.json') == record
        assert record['revision'] == spec['dataset_revision']
        for branch in ['X', 'C']:
            branch_pin = record['hashes'][branch]
            assert sha(folder/(branch+'.flac')) == branch_pin['original_flac_sha256']
            assert sha(folder/(branch+'-pcm16.wav')) == branch_pin['pcm16_wav_sha256']
            first = branch_pin['first_seen_receipt']
            assert sha(source_root/first['path']) == first['sha256']
            wave, rate = sf.read(folder/(branch+'.flac'), dtype='float32', always_2d=True)
            assert decoded_audio_digest(wave, rate) == branch_pin['decoded'] == read(source_root/first['path'])['decoded']
    runtime = verified_assets(spec)
    model = TangoFlux(yaml.safe_load(Path('configs/tangoflux_config.yaml').read_text())['model'], text_encoder_dir=str(runtime/'text'))
    state = load_file(str(runtime/'sonicmaster/model.safetensors'))
    loaded = model.load_state_dict(state, strict=False)
    assert set(loaded.missing_keys) <= {'text_encoder.encoder.embed_tokens.weight'} and not loaded.unexpected_keys
    del state
    model = model.to('cuda').eval().requires_grad_(False)
    vae = AutoencoderOobleck.from_pretrained(str(runtime/'vae/vae'), local_files_only=True).to('cuda').eval().requires_grad_(False)
    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.allow_tf32 = True
    out = Path('fgd-baseline-generated')
    out.mkdir(exist_ok=False)
    write(out/'run-lock.json', dict(seed=0, steps=10, guidance=1, solver='Euler', precision='float32',
        vae_mode='mode', tf32_matmul=True, tf32_cudnn=True, allocated_t4_count=torch.cuda.device_count(),
        runtime=read('runtime-lock.json'), source_hashes=spec['source_hashes'],
        manifest_sha256=spec['manifest_sha256'], input_result_sha256=spec['input_result_sha256'],
        official_split='train', training=False, metric_calls=0,
        latent_storage='float16 protocol copy plus float32 lossless inference copy; each SHA256'))
    grouped = collections.defaultdict(list)
    for row in spec['rows']:
        grouped[row['source_id']].append(row)
    done, times = [], []
    for source, rows in sorted(grouped.items()):
        assert not Path('STOP').exists()
        estimate = max(times[-14:])*1.5 if times else spec['conservative_seconds_per_clip']
        assert time.monotonic()-started+7*estimate+120 < spec['worker_timeout_s'], 'Complete-source session headroom exhausted'
        rows = sorted(rows, key=lambda r:r['id'])
        clean_hashes = {originals[r['id']]['hashes']['C']['pcm16_wav_sha256'] for r in rows}
        assert len(clean_hashes) == 1
        clean, sr = sf.read(source_result.parent/rows[0]['id']/'C-pcm16.wav', dtype='float32', always_2d=True)
        assert sr == 44100 and clean.shape == (1323000, 2)
        source_folder = out/source
        source_folder.mkdir()
        with torch.inference_mode():
            ec = vae.encode(torch.from_numpy(clean.T.copy())[None].to('cuda')).latent_dist.mode()
            cv = vae.decode(ec).sample.cpu().clamp(-1, 1).squeeze(0).numpy().T
        assert ec.shape == (1, 64, 645) and cv.shape == (1320960, 2)
        np.save(source_folder/'EC-float32.npy', ec.cpu().numpy(), allow_pickle=False)
        np.save(source_folder/'EC.npy', ec.cpu().numpy().astype('<f2'), allow_pickle=False)
        sf.write(source_folder/'Cv.wav', cv, 44100, subtype='PCM_16')
        clean_receipt = dict(source_id=source, C_pcm16_sha256=next(iter(clean_hashes)),
            hashes={p.name:sha(p) for p in source_folder.iterdir() if p.is_file()},
            EC_input='verified PCM16 baseline export of C', metric_calls=0)
        write(source_folder/'receipt.json', clean_receipt)
        for row in rows:
            tick = time.monotonic()
            sid = row['id']
            folder = out/sid
            folder.mkdir()
            pin = originals[sid]['hashes']['X']['pcm16_wav_sha256']
            xp = source_result.parent/sid/'X-pcm16.wav'
            assert sha(xp) == pin
            x, sr = sf.read(xp, dtype='float32', always_2d=True)
            assert sr == 44100 and x.shape == (1323000, 2)
            write(folder/'intent.json', dict(id=sid, source_id=source, prompt=row['prompt'], input_sha256=pin, settings='run-lock.json'))
            with torch.inference_mode():
                latent = vae.encode(torch.tensor(x.T, dtype=torch.float32, device='cuda').unsqueeze(0)).latent_dist.mode()
                v = vae.decode(latent).sample.cpu().clamp(-1, 1).squeeze(0).numpy().T
                pred = model.inference_flow(latent.transpose(1, 2), row['prompt'], audiocond_latents=None,
                    num_inference_steps=10, timesteps=None, guidance_scale=1., duration=30, seed=0,
                    disable_progress=True, num_samples_per_prompt=1, callback_on_step_end=None, solver='Euler')
                z = pred.transpose(2, 1)
                s = vae.decode(z).sample.cpu().clamp(-1, 1).squeeze(0).numpy().T
            assert v.shape == s.shape == (1320960, 2) and np.isfinite(v).all() and np.isfinite(s).all()
            for branch, wave in [('V', v), ('S', s)]:
                sf.write(folder/(branch+'.wav'), wave, 44100, subtype='PCM_16')
            for branch, value in [('EX', latent), ('Zhat', z)]:
                array = value.cpu().numpy()
                assert array.shape == (1, 64, 645) and np.isfinite(array).all()
                np.save(folder/(branch+'-float32.npy'), array, allow_pickle=False)
                np.save(folder/(branch+'.npy'), array.astype('<f2'), allow_pickle=False)
            seconds = time.monotonic()-tick
            times.append(seconds)
            record = dict(id=sid, source_id=source, role='fgd-dev', official_split='train', seconds=seconds,
                X_pcm16_sha256=pin, C_pcm16_sha256=next(iter(clean_hashes)),
                hashes={p.name:sha(p) for p in folder.iterdir() if p.name != 'intent.json'},
                clean_receipt=dict(path=str(source_folder/'receipt.json'), sha256=sha(source_folder/'receipt.json')),
                manifest_sha256=spec['manifest_sha256'], input_result_sha256=spec['input_result_sha256'],
                metric_calls=0, training_steps=0)
            write(folder/'receipt.json', record)
            done.append(record)
            print(json.dumps(dict(completed=len(done), expected=len(spec['rows']), seconds=seconds)), flush=True)
    write(out/'result.json', dict(status='COMPLETE_FIXED_BASELINE_GENERATION', rows=done,
        sources=len(grouped), samples=len(done), manifest_sha256=spec['manifest_sha256'],
        input_result_sha256=spec['input_result_sha256'], wall_s=time.monotonic()-started,
        seconds_per_clip=times, allocated_t4_count=torch.cuda.device_count(),
        metric_calls=0, training_steps=0, official_split='train', fresh_test_accessed=False))
