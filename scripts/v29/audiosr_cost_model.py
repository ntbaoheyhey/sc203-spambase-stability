"""One fixed AudioSR chunk on Kaggle; cost/shape evidence, no quality metrics."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys
import time


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists()
    import numpy as np
    import soundfile as sf
    import torch
    import torchaudio
    import audiosr.pipeline as pipeline
    started = time.perf_counter()
    out = Path(spec['out']).absolute()
    record = dict(status='ERROR_AUDIOSR_COST_PROBE', utc=datetime.now(timezone.utc).isoformat(),
                  model_calls=0, metric_calls=0, quality_verdict='NOT_MEASURED',
                  official_test_accessed=False, source_id=spec['source']['source_id'],
                  selected_from='first locked K1+ TRAIN source; not quality-ranked',
                  settings=spec['settings'], source_commit=spec['source_commit'])
    try:
        assert torch.cuda.is_available() and torch.cuda.device_count() == 1
        device = torch.device('cuda:0')
        properties = torch.cuda.get_device_properties(device)
        assert 'T4' in properties.name
        torch.set_num_threads(2)
        torch.set_float32_matmul_precision('highest')
        torch.backends.cuda.matmul.allow_tf32 = False
        torch.backends.cudnn.allow_tf32 = False
        pipeline.seed_everything(42)
        assert torch.get_default_dtype() == torch.float32 and not torch.is_autocast_enabled()
        record['runtime'] = dict(python=sys.version, torch=torch.__version__,
            torchaudio=torchaudio.__version__, numpy=np.__version__, cuda=torch.version.cuda,
            cudnn=torch.backends.cudnn.version(), device=properties.name,
            total_memory_bytes=properties.total_memory, used_gpu_indices=[0],
            cudnn_deterministic=torch.backends.cudnn.deterministic,
            cudnn_benchmark=torch.backends.cudnn.benchmark,
            cudnn_allow_tf32=torch.backends.cudnn.allow_tf32,
            matmul_allow_tf32=torch.backends.cuda.matmul.allow_tf32,
            float32_matmul_precision=torch.get_float32_matmul_precision(), cpu_threads=2)
        checkpoint = Path(spec['checkpoint_path'])
        assert sha(checkpoint) == spec['checkpoint']['sha256']
        original_download = pipeline.download_checkpoint
        original_load = pipeline.LatentDiffusion.load_state_dict
        keys = []

        def pinned_download(name):
            assert name == 'basic'
            return str(checkpoint)

        def checked_load(model, state, strict=True):
            result = original_load(model, state, strict=strict)
            keys.append(dict(missing=list(result.missing_keys), unexpected=list(result.unexpected_keys)))
            record['state_keys'] = keys
            assert not result.missing_keys and not result.unexpected_keys, 'Checkpoint/model state mismatch'
            return result

        pipeline.download_checkpoint = pinned_download
        pipeline.LatentDiffusion.load_state_dict = checked_load
        record['phase'] = 'model_load'
        (out / 'model-progress.json').write_text(json.dumps(record, indent=2) + '\n')
        torch.cuda.reset_peak_memory_stats(device)
        load_started = time.perf_counter()
        try:
            model = pipeline.build_model(device=device, model_name='basic')
        finally:
            pipeline.download_checkpoint = original_download
            pipeline.LatentDiffusion.load_state_dict = original_load
        torch.cuda.synchronize(device)
        record['model_load_s'] = time.perf_counter() - load_started
        record['load_peak_allocated_bytes'] = torch.cuda.max_memory_allocated(device)
        record['load_peak_reserved_bytes'] = torch.cuda.max_memory_reserved(device)
        assert len(keys) == 1
        assert {str(p.dtype) for p in model.parameters()} == {'torch.float32'}
        assert {str(p.device) for p in model.parameters()} == {'cuda:0'}
        input_path = Path(spec['input_path'])
        assert sha(input_path) == spec['source']['X_flac_sha256']
        prep_started = time.perf_counter()
        wave, rate = torchaudio.load(input_path)
        assert list(wave.shape) == [2, 1323000] and rate == 44100
        wave = torchaudio.transforms.Resample(rate, 48000)(wave)
        wave = torch.mean(wave, dim=0, keepdim=True)[:, :720000]
        assert list(wave.shape) == [1, 720000] and torch.isfinite(wave).all()
        record['input_preprocessing_s'] = time.perf_counter() - prep_started
        record['input_chunk_float32_sha256'] = hashlib.sha256(wave.numpy().astype('<f4').tobytes()).hexdigest()
        record['input_flac_sha256'] = sha(input_path)
        pipeline.seed_everything(42)
        torch.cuda.reset_peak_memory_stats(device)
        torch.cuda.synchronize(device)
        chunk_started = time.perf_counter()
        batch, duration = pipeline.make_batch_for_super_resolution(None, waveform=wave.numpy())
        assert duration == 15.0
        record['batch_shapes'] = {k: list(v.shape) for k, v in batch.items() if isinstance(v, torch.Tensor)}
        record['model_calls'] = 1
        record['phase'] = 'generate_batch_entered'
        (out / 'model-progress.json').write_text(json.dumps(record, indent=2) + '\n')
        with torch.no_grad():
            raw = model.generate_batch(batch, unconditional_guidance_scale=3.5,
                                       ddim_steps=50, duration=duration)
        if isinstance(raw, np.ndarray):
            raw = torch.from_numpy(raw)
        assert raw.dtype == torch.float32 and raw.ndim == 3 and tuple(raw.shape[:2]) == (1, 1)
        assert raw.shape[-1] >= 720000 and torch.isfinite(raw).all()
        record['raw_generated_shape'] = list(raw.shape)
        output = raw[:, :, :720000]
        original_peak = torch.max(torch.abs(wave)) + 1e-8
        processed_peak = torch.max(torch.abs(output)) + 1e-8
        output = torch.clamp(output / processed_peak * original_peak, -1.0, 1.0)
        assert torch.isfinite(output).all()
        output_path = out / 'probe.wav'
        sf.write(output_path, output[0, 0].cpu().numpy(), 48000, subtype='FLOAT')
        torch.cuda.synchronize(device)
        record['first_chunk_wall_s'] = time.perf_counter() - chunk_started
        record['peak_allocated_bytes'] = torch.cuda.max_memory_allocated(device)
        record['peak_reserved_bytes'] = torch.cuda.max_memory_reserved(device)
        record['audio_output'] = dict(path='probe.wav', sha256=sha(output_path),
            bytes=output_path.stat().st_size, sample_rate=48000, frames=720000, channels=1, subtype='FLOAT')
        record['cheap_gate'] = dict(first_chunk_wall_le_180s=record['first_chunk_wall_s'] <= 180,
            peak_reserved_le_14GiB=max(record['peak_reserved_bytes'], record['load_peak_reserved_bytes']) <= 14 * 1024**3,
            finite_float32_full_chunk=True, complete_checkpoint_state=True)
        record['cheap_gate']['all_pass'] = all(record['cheap_gate'].values())
        record['status'] = 'COMPLETE_AUDIOSR_COST_PROBE'
        record['feasibility'] = ('PASS_LOCKED_COST_GATE' if record['cheap_gate']['all_pass']
                                 else 'NOT_CHEAP_AT_LOCKED_SETTINGS')
    except torch.cuda.OutOfMemoryError:
        record['status'] = 'COMPLETE_AUDIOSR_COST_PROBE'
        record['feasibility'] = 'NOT_CHEAP_AT_LOCKED_SETTINGS'
        record['error'] = dict(type='OutOfMemoryError', detail='No precision, step or chunk fallback')
    except Exception as exc:
        record['error'] = dict(type=type(exc).__name__, detail=re.sub(r'https?://\S+', '[URL]', str(exc))[:2000])
    finally:
        record['phase'] = 'finished'
        record['wall_s'] = time.perf_counter() - started
        (out / 'model-result.json').write_text(json.dumps(record, indent=2) + '\n')
    if record['status'].startswith('ERROR'):
        raise RuntimeError('AudioSR cost probe failed; retained model-result.json')


if __name__ == '__main__':
    main(json.loads(Path(sys.argv[1]).read_text()))
