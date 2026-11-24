"""Configured frozen inference with verified deterministic input/text caches."""

from pathlib import Path
import re
import time

import numpy as np
import torch

from sonic_panel.b0 import SAMPLES
from sonic_refine.backend import SonicMaster, CHECKPOINT_SHA
from sonic_refine.common import digest, read_json, sha, source_digest, write_json


def selected_prompt(prompt, mode):
    if mode == "original":
        return prompt
    if mode == "empty":
        return ""
    if mode == "short":
        return " ".join(re.split(r"[.;\n]", prompt, maxsplit=1)[0].split()[:12])
    raise ValueError("Unregistered prompt mode")


def segments(seconds):
    if seconds == 30:
        return [(0, 30 * 44100, 30)]
    if seconds not in (10, 20):
        raise ValueError("Unregistered segment duration")
    length = seconds * 44100
    return [(start, min(length, SAMPLES - start), min(length, SAMPLES - start) / 44100)
            for start in range(0, SAMPLES, length)]


class ConfiguredSonicMaster(SonicMaster):
    def __init__(self, assets, cache, seed=0):
        super().__init__(assets, device="cuda:0", seed=seed)
        self.cache = Path(cache)
        self.cache.mkdir(parents=True, exist_ok=True)
        self.cache_identity = {"recipe": sha(Path(__file__)), "frozen_source": source_digest(),
                               "checkpoint": CHECKPOINT_SHA}
        self.memory = {}
        self.use_cache = True
        self.original_plain = self.model.encode_text
        self.original_cfg = self.model.encode_text_classifier_free
        self.model.encode_text = self.encode_plain
        self.model.encode_text_classifier_free = self.encode_cfg
        self.events = []
        self.model.transformer.register_forward_pre_hook(self.start_transformer)
        self.model.transformer.register_forward_hook(self.end_transformer)

    def start_transformer(self, module, inputs):
        event = torch.cuda.Event(enable_timing=True)
        event.record()
        self.events.append([event])

    def end_transformer(self, module, inputs, output):
        event = torch.cuda.Event(enable_timing=True)
        event.record()
        self.events[-1].append(event)

    def cached(self, descriptor, calculate):
        if not self.use_cache:
            return calculate()
        key = digest({"identity": self.cache_identity, "descriptor": descriptor})
        if key in self.memory:
            return self.memory[key]
        path = self.cache / f"{key}.npz"
        receipt = path.with_suffix(".json")
        if receipt.exists():
            saved = read_json(receipt)
            if saved["key"] != key or sha(path) != saved["sha256"]:
                raise ValueError("Corrupt inference cache")
            with np.load(path, allow_pickle=False) as archive:
                restored = []
                for index in range(saved["count"]):
                    source = torch.from_numpy(archive[f"arr_{index}"])
                    value = torch.empty_strided(source.shape, saved["strides"][index],
                                                dtype=source.dtype, device=self.device)
                    restored.append(value.copy_(source))
                values = tuple(restored)
        else:
            values = calculate()
            temporary = path.with_suffix(".part")
            with temporary.open("wb") as stream:
                np.savez(stream, *[value.cpu().numpy() for value in values])
            temporary.replace(path)
            write_json(receipt, {"key": key, "sha256": sha(path), "count": len(values),
                                "strides": [list(value.stride()) for value in values]})
        self.memory[key] = values
        return values

    def encode_plain(self, prompts):
        def calculate():
            with torch.autocast("cuda", enabled=False):
                return self.original_plain(prompts)
        return self.cached({"text": prompts, "cfg": False}, calculate)

    def encode_cfg(self, prompts, num_samples_per_prompt=1):
        if num_samples_per_prompt != 1:
            raise ValueError("The registered protocol uses one sample per prompt")

        def calculate():
            with torch.autocast("cuda", enabled=False):
                return self.original_cfg(prompts, num_samples_per_prompt=1)
        return self.cached({"text": prompts, "cfg": True}, calculate)

    def latent(self, audio, input_sha, start, length):
        def calculate():
            padded = np.zeros((2, 30 * 44100), dtype=np.float32)
            padded[:, :length] = audio[:, start:start + length]
            waveform = torch.as_tensor(padded, device=self.device).unsqueeze(0)
            latent = self.vae.encode(waveform).latent_dist.mode().transpose(1, 2)
            if latent.shape != (1, 645, 64):
                raise ValueError("Configured inference requires the fixed upstream latent support")
            return (latent,)
        return self.cached({"input_sha256": input_sha, "start": start, "length": length}, calculate)[0]

    @torch.inference_mode()
    def warm(self, audio, prompt, input_sha):
        self.use_cache = True
        for seconds in (30, 20, 10):
            for start, length, _ in segments(seconds):
                self.latent(audio, input_sha, start, length)
        for mode in ("original", "short", "empty"):
            text = selected_prompt(prompt, mode)
            self.encode_plain([text])
            self.encode_cfg([text])
        torch.cuda.synchronize()

    @torch.inference_mode()
    def infer(self, audio, prompt, config, input_sha, *, use_cache=True):
        if audio.shape != (2, 30 * 44100) or audio.dtype != np.float32 or not np.isfinite(audio).all():
            raise ValueError("Configured inference requires finite float32 stereo 30-second input")
        if config["steps"] not in (5, 10, 20, 50) or config["guidance"] not in (1, 2, 3, 5):
            raise ValueError("Unregistered steps or guidance")
        if config["solver"] not in ("Euler", "rk4"):
            raise ValueError("Unregistered solver")
        self.use_cache = use_cache
        self.events.clear()
        torch.cuda.reset_peak_memory_stats()
        torch.cuda.synchronize()
        started = time.perf_counter()
        text = selected_prompt(prompt, config["prompt"])
        pieces = []
        for start, length, duration in segments(config["segment_seconds"]):
            latent = self.latent(audio, input_sha, start, length)
            with torch.autocast("cuda", dtype=torch.float16):
                prediction = self.model.inference_flow(
                    latent, text, audiocond_latents=None, num_inference_steps=config["steps"],
                    guidance_scale=config["guidance"], duration=duration, seed=self.seed,
                    disable_progress=True, solver=config["solver"])
            output = self.vae.decode(prediction.float().transpose(1, 2)).sample[0]
            if output.shape != (2, SAMPLES):
                raise ValueError("Unexpected decoder support")
            pieces.append(output[:, :min(length, SAMPLES)].clamp(-1, 1).float().cpu().numpy())
        result = np.concatenate(pieces, axis=1)
        torch.cuda.synchronize()
        seconds = time.perf_counter() - started
        if result.shape != (2, SAMPLES) or not np.isfinite(result).all():
            raise ValueError("Invalid configured output waveform")
        evaluations = config["steps"] * (4 if config["solver"] == "rk4" else 1)
        evaluations *= len(segments(config["segment_seconds"]))
        if len(self.events) != evaluations:
            raise ValueError("Unexpected transformer call count")
        timing = {"seconds": seconds, "rtf": seconds / 30,
                  "transformer_seconds": sum(start.elapsed_time(end) for start, end in self.events) / 1000,
                  "transformer_evaluations": len(self.events), "cache_enabled": use_cache,
                  "peak_cuda_bytes": torch.cuda.max_memory_allocated()}
        return result, timing

    def repeated_baseline(self, audio, prompt):
        self.use_cache = False
        self.events.clear()
        output, _, _, timing = super().__call__(audio, prompt)
        timing.update(transformer_seconds=sum(start.elapsed_time(end) for start, end in self.events) / 1000,
                      transformer_evaluations=len(self.events), cache_enabled=False)
        return output, timing
