"""SonicMaster diagnostic engine, derived from the supplied SonicBoost worker.

No training. Model objects stay private to one CUDA worker. FLOAT WAV is the
canonical v25 export; raw decoded lengths are retained beside padded exports.
"""
from dataclasses import dataclass, asdict
from pathlib import Path
from contextlib import nullcontext
import json
import time
import numpy as np
import soundfile as sf
import torch
from runlog import append_run

SR = 44100
CHUNK = 30 * SR
OVERLAP = 10 * SR
STRIDE = CHUNK - OVERLAP


@dataclass(frozen=True)
class Config:
    mode: str = 'EXACT'
    persistent: bool = True
    two_gpu: bool = True
    vae_fp16: bool = False
    amp: bool = False
    skip_redundant: bool = True
    stitch: str = 'official'
    save_chunks: bool = False
    steps: int = 10
    solver: str = 'Euler'
    guidance: float = 1.0
    seed: int = 0
    prompt_mode: str = 'given'
    vae_mode: str = 'mode'
    input_gain: str = 'none'
    clamp: bool = True
    vae_batch_size: int = 10

    @classmethod
    def preset(cls, mode, **kwargs):
        flags = dict(mode=mode, vae_fp16=mode == 'APPROX', amp=mode == 'APPROX',
                     skip_redundant=mode != 'OFFICIAL')
        flags.update(kwargs)
        return cls(**flags)

    def validate(self):
        assert self.steps > 0 and self.solver in ('Euler', 'rk4')
        assert self.stitch in ('official', 'fix')
        assert self.vae_mode in ('mode', 'sample')
        assert self.prompt_mode in ('given', 'alt_prompt', 'empty')
        assert self.input_gain in ('none', 'peak_minus1', 'lufs_minus14')
        assert self.vae_batch_size > 0
        assert self.mode in ('EXACT', 'APPROX', 'OFFICIAL', 'CUSTOM')
        if self.mode != 'CUSTOM':
            assert self.persistent and self.two_gpu
            assert self.vae_fp16 == (self.mode == 'APPROX')
            assert self.amp == (self.mode == 'APPROX')
            assert self.skip_redundant == (self.mode != 'OFFICIAL')


def chunk_starts(length, skip_redundant=True):
    assert length > 0
    starts = []
    for start in range(0, length, STRIDE):
        starts.append(start)
        if skip_redundant and start + CHUNK >= length:
            break
    return starts


def fit_length(wave, length):
    """Right-pad with digital silence; never resample or move the time origin."""
    if wave.shape[-1] >= length:
        return wave[..., :length]
    return torch.nn.functional.pad(wave, (0, length - wave.shape[-1]))


def stitch_chunks(chunks, starts, length, method='official'):
    if method == 'official':
        final = chunks[0]
        for current in chunks[1:]:
            alpha = torch.linspace(1., 0., OVERLAP).reshape(1, 1, -1)
            blend = final[..., -OVERLAP:] * alpha + current[..., :OVERLAP] * (1-alpha)
            final = torch.cat((final[..., :-OVERLAP], blend, current[..., OVERLAP:]), -1)
        return final
    assert method == 'fix'
    final = torch.zeros((1, 2, length), dtype=chunks[0].dtype)
    denominator = torch.zeros(length, dtype=chunks[0].dtype)
    for i, (wave, start) in enumerate(zip(chunks, starts)):
        stop = min(start + wave.shape[-1], length)
        if stop <= start:
            continue
        weight = torch.ones(stop-start, dtype=wave.dtype)
        if i:
            overlap_end = min(starts[i-1] + chunks[i-1].shape[-1], stop)
            size = max(0, overlap_end-start)
            if size:
                weight[:size] *= torch.linspace(0., 1., size)
        if i+1 < len(chunks):
            overlap_start = max(starts[i+1], start)
            size = max(0, stop-overlap_start)
            if size:
                weight[-size:] *= torch.linspace(1., 0., size)
        final[..., start:stop] += wave[..., :stop-start] * weight
        denominator[start:stop] += weight
    covered = denominator > 0
    final[..., covered] /= denominator[covered]
    return final


def tensor_stats(value):
    x = value.detach()
    return dict(shape=list(x.shape), dtype=str(x.dtype), samples=int(x.shape[-1]),
                rms=float(x.float().square().mean().sqrt()), peak=float(x.abs().max()),
                clamp_hits=int((x.abs() >= 1).sum()), over_range=int((x.abs() > 1).sum()),
                nonfinite=int((~torch.isfinite(x)).sum()))


class Engine:
    def __init__(self, runtime, model_config, registry_path='RUN_REGISTRY.csv', context=None):
        assert torch.cuda.is_available(), 'All model computation must run on Kaggle CUDA'
        self.runtime = Path(runtime)
        self.model_config = model_config
        self.model = self.vae32 = self.vae16 = None
        self.load_seconds = 0.
        self.registry_path = registry_path
        self.context = context or {}

    def load(self):
        if self.model is not None:
            return
        import yaml
        from diffusers import AutoencoderOobleck
        from safetensors.torch import load_file
        from model import TangoFlux
        begin = time.perf_counter()
        self.model = TangoFlux(yaml.safe_load(Path(self.model_config).read_text())['model'],
                               text_encoder_dir=str(self.runtime/'text'))
        state = load_file(str(self.runtime/'sonicmaster/model.safetensors'))
        loaded = self.model.load_state_dict(state, strict=False)
        assert set(loaded.missing_keys) <= {'text_encoder.encoder.embed_tokens.weight'}
        assert not loaded.unexpected_keys
        del state
        self.model.to('cuda').eval().requires_grad_(False)
        for name in ('encode_text', 'encode_text_classifier_free'):
            original = getattr(self.model, name)
            def keep_fp32(*args, _original=original, **kwargs):
                with torch.autocast('cuda', enabled=False):
                    return _original(*args, **kwargs)
            setattr(self.model, name, keep_fp32)
        self.vae32 = AutoencoderOobleck.from_pretrained(str(self.runtime/'vae/vae'),
            local_files_only=True).to('cuda').eval().requires_grad_(False)
        torch.backends.cuda.matmul.allow_tf32 = True
        torch.backends.cudnn.allow_tf32 = True
        torch.cuda.synchronize()
        self.load_seconds += time.perf_counter()-begin

    def unload(self):
        self.model = self.vae32 = self.vae16 = None
        torch.cuda.empty_cache()

    @torch.inference_mode()
    def infer(self, audio, item, config, chunk_directory=None):
        config.validate()
        wall_begin = time.perf_counter()
        load_before = self.load_seconds
        self.load()
        if config.vae_fp16 and self.vae16 is None:
            # A freshly loaded weight-normalized VAE can contain nonleaf cached
            # weights, so deepcopy fails when FP16 is the first configuration.
            # Reload the same pinned local checkpoint into a separate object;
            # never round the FP32 baseline through half()->float().
            from diffusers import AutoencoderOobleck
            begin = time.perf_counter()
            self.vae16 = AutoencoderOobleck.from_pretrained(
                str(self.runtime/'vae/vae'), local_files_only=True
            ).to('cuda').eval().requires_grad_(False).half()
            torch.cuda.synchronize()
            self.load_seconds += time.perf_counter()-begin
        vae = self.vae16 if config.vae_fp16 else self.vae32
        dtype = torch.float16 if config.vae_fp16 else torch.float32
        assert audio.ndim == 2 and audio.shape[0] == 2
        assert torch.isfinite(audio).all()
        torch.manual_seed(config.seed)
        torch.cuda.manual_seed_all(config.seed)
        timings, trace = {'load_s': self.load_seconds-load_before, 'io_s': 0.}, []
        def stamp(name, begin):
            torch.cuda.synchronize()
            timings[name] = timings.get(name, 0.) + time.perf_counter()-begin
        begin = time.perf_counter()
        gain_db = 0.
        if config.input_gain == 'peak_minus1':
            peak = float(audio.abs().max())
            gain_db = -1.-20*np.log10(peak) if peak > 0 else 0.
        elif config.input_gain == 'lufs_minus14':
            import pyloudnorm as pyln
            loudness = pyln.Meter(SR).integrated_loudness(audio.T.numpy())
            gain_db = -14.-loudness if np.isfinite(loudness) else 0.
        audio = audio * 10**(gain_db/20)
        length = audio.shape[-1]
        starts = chunk_starts(length, config.skip_redundant)
        chunks = [fit_length(audio[:, s:s+CHUNK], CHUNK) for s in starts]
        encoded = []
        for b in range(0, len(chunks), config.vae_batch_size):
            x = torch.stack(chunks[b:b+config.vae_batch_size]).to('cuda', dtype=dtype)
            dist = vae.encode(x).latent_dist
            encoded.append((dist.mode() if config.vae_mode == 'mode' else dist.sample()).float())
        latent = torch.cat(encoded)
        stamp('vae_encode_s', begin)
        trace.append(dict(stage='encoded', **tensor_stats(latent)))
        prompt = '' if config.prompt_mode == 'empty' else item['alt_prompt' if config.prompt_mode == 'alt_prompt' else 'prompt']
        decoded, carry = [], None
        for i, z in enumerate(latent):
            begin = time.perf_counter()
            with torch.autocast('cuda', dtype=torch.float16, enabled=config.amp):
                pred = self.model.inference_flow(z[None].transpose(1, 2), prompt,
                    audiocond_latents=carry, num_inference_steps=config.steps, timesteps=None,
                    guidance_scale=config.guidance, duration=30, seed=config.seed,
                    disable_progress=True, num_samples_per_prompt=1, callback_on_step_end=None,
                    solver=config.solver)
            stamp('inference_s', begin)
            begin = time.perf_counter()
            wave = vae.decode(pred.transpose(2, 1).to(dtype)).sample.float().cpu()
            trace.append(dict(stage='decoded_preclamp', chunk=i, input_start=starts[i], **tensor_stats(wave)))
            assert torch.isfinite(wave).all(), 'Nonfinite output is a failed sample'
            if config.clamp:
                wave = wave.clamp(-1, 1)
            decoded.append(wave)
            stamp('vae_decode_s', begin)
            if config.save_chunks:
                io_begin = time.perf_counter()
                assert chunk_directory is not None
                p = Path(chunk_directory);p.mkdir(parents=True, exist_ok=True)
                sf.write(p/f'chunk_{i}.wav', wave[0].T.numpy(), SR, subtype='FLOAT')
                timings['io_s'] += time.perf_counter()-io_begin
            if i < len(latent)-1:
                begin = time.perf_counter()
                dist = vae.encode(wave[..., -OVERLAP:].to('cuda', dtype=dtype)).latent_dist
                carry = (dist.mode() if config.vae_mode == 'mode' else dist.sample()).float().transpose(1, 2)
                stamp('carry_encode_s', begin)
        begin = time.perf_counter()
        raw = stitch_chunks(decoded, starts, length, config.stitch)
        final = fit_length(raw, length)
        stamp('stitch_s', begin)
        record = dict(config=asdict(config), input_frames=length, decoded_frames=[x.shape[-1] for x in decoded],
                      stitched_frames=raw.shape[-1], output_frames=final.shape[-1],
                      common_frames=min(length, decoded[0].shape[-1]) if len(decoded)==1 else length,
                      starts=starts, n_chunks=len(decoded), gain_db=float(gain_db), timings=timings, trace=trace,
                      output_length_rule='right_pad_zero_or_trim_to_input; score_common_valid_support')
        if not config.persistent:
            self.unload()
        record['wall_s'] = time.perf_counter()-wall_begin
        record['run_id'] = append_run(self.registry_path, self.context, config, item,
            record['wall_s'], dict(n_chunks=len(decoded), output_frames=final.shape[-1]))
        return final, record
