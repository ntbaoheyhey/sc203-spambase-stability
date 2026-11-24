"""Run unchanged Apollo author-default inference on two fixed TRAIN inputs."""
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import sys
import time
import urllib.request


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1048576), b''):
            digest.update(chunk)
    return digest.hexdigest()


def main(spec):
    assert (Path('/')/'kaggle/input').is_dir()
    started = time.perf_counter()
    for name, digest in spec['source_hashes'].items():
        assert sha(name) == digest
    os.environ['CUDA_VISIBLE_DEVICES'] = '0'
    import numpy as np
    import torch
    import soundfile as sf
    torch.set_num_threads(2)
    torch.manual_seed(0)
    assert torch.cuda.is_available() and torch.cuda.device_count() == 1
    assert 'T4' in torch.cuda.get_device_name(0)
    out = Path('c4-apollo-smoke'); out.mkdir(exist_ok=False)
    pin = json.loads(Path('src/lanes/c4/baselines/apollo_pins.json').read_text())
    base = Path('src/lanes/c4/baselines/vendor/apollo')
    for row in pin['files']:
        assert sha(base/row['path']) == row['sha256']
    weight = next(r for r in pin['model']['files'] if r['rfilename'] == 'pytorch_model.bin')
    checkpoint = out/'pytorch_model.bin'
    url = ('https://huggingface.co/'+pin['model']['repo']+'/resolve/'+
           pin['model']['revision']+'/'+weight['rfilename'])
    with urllib.request.urlopen(url, timeout=120) as response, checkpoint.open('xb') as stream:
        total = 0
        while chunk := response.read(1048576):
            total += len(chunk); assert total <= weight['lfs']['size']
            stream.write(chunk)
    assert checkpoint.stat().st_size == weight['lfs']['size']
    assert sha(checkpoint) == weight['lfs']['sha256']
    sys.path.insert(0, str(base.resolve()))
    import inference as upstream
    profile = spec.get('apollo_profile', 'full_file')
    config = pin['profiles'][profile]
    chunk, overlap, padding = upstream.resolve_chunking(
        config['chunk_seconds'], config['overlap_seconds'], config['chunk_pad_seconds'])
    params = dict(sr=44100, win=20, feature_dim=256, layer=6)
    model = upstream.look2hear.models.BaseModel.from_pretrain(str(checkpoint), **params).to('cuda:0').eval()
    torch.cuda.synchronize()
    setup_s = time.perf_counter()-started
    torch.cuda.reset_peak_memory_stats()
    results = []
    input_arm = spec.get('input_arm', 'X')
    assert input_arm in ('X', 'P5')
    for entry in spec['entries']:
        assert entry['official_split'] == 'train'
        source = entry['arms'][input_arm]
        hits = [p for p in (Path('/')/'kaggle/input').rglob(source['path'])
                if p.is_file() and sha(p) == source['sha256']]
        assert len(hits) == 1
        audio, sr = upstream.load_audio(hits[0])
        assert sr == 44100 and tuple(audio.shape) == (1, 2, source['frames'])
        assert torch.isfinite(audio).all()
        torch.cuda.synchronize(); tick = time.perf_counter()
        with torch.inference_mode():
            restored = upstream.run_model(model, audio, torch.device('cuda:0'),
                chunk_samples=chunk, overlap_samples=overlap,
                chunk_batch_size=config['chunk_batch_size'], chunk_pad_samples=padding)
        torch.cuda.synchronize(); inference_s = time.perf_counter()-tick
        assert restored.shape == audio.shape and torch.isfinite(restored).all()
        target = out/(entry['source_id']+'-apollo-44100.wav')
        upstream.save_audio(target, restored, sr)
        rendered, rendered_sr = sf.read(target, dtype='float32', always_2d=True)
        assert rendered_sr == sr and rendered.shape == (source['frames'], 2)
        assert np.isfinite(rendered).all()
        assert np.array_equal(rendered, restored.squeeze(0).numpy().T)
        results.append(dict(source_id=entry['source_id'], input_arm=input_arm, input_pin=source,
            input_sha256=source['sha256'],
            input_frames=source['frames'], output_frames=rendered.shape[0], channels=2,
            inference_s=inference_s, output_finite=True, export_exact=True,
            output=dict(path=target.name, sha256=sha(target), bytes=target.stat().st_size)))
        del audio, restored, rendered
    receipt = dict(status='COMPLETE_C4_APOLLO_SMOKE', all_pass=True,
        source_hashes=spec['source_hashes'], source_commit=pin['source_commit'],
        model_revision=pin['model']['revision'], checkpoint_sha256=weight['lfs']['sha256'],
        license=pin['license'], params=params, results=results,
        author_profile=profile, author_profile_config=config,
        inference_config=dict(chunk_samples=chunk, overlap_samples=overlap,
            chunk_batch_size=config['chunk_batch_size'], chunk_pad_samples=padding,
            precision='FP32', export='FLOAT', gain_normalization=False),
        tf32=dict(matmul=torch.backends.cuda.matmul.allow_tf32, cudnn=torch.backends.cudnn.allow_tf32),
        setup_s=setup_s, wall_s=time.perf_counter()-started,
        gpu_h=None, gpu_hours_scope='One visible T4 used; full Kaggle reservation duration unavailable',
        gpu=torch.cuda.get_device_name(0), used_gpus=1,
        peak_allocated_bytes=torch.cuda.max_memory_allocated(),
        peak_reserved_bytes=torch.cuda.max_memory_reserved(), python=platform.python_version(),
        packages={n: importlib.metadata.version(n) for n in ['torch','numpy','soundfile','huggingface-hub']},
        input_arm=input_arm,
        output_semantics=('Apollo post-filter of exact saved H1 P5 waveform' if input_arm == 'P5'
                          else 'Full-mixture restoration; no quality selection in smoke'),
        author_benchmark_reproduction='NOT_VALIDATED', metric_calls=0, training_steps=0,
        official_split='train')
    (out/'result.json').write_text(json.dumps(receipt, indent=2)+'\n')
