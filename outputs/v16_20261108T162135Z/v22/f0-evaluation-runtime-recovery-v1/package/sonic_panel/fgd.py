"""Preparatory frozen Oobleck decoder adapter; no training or metric entry point.

The exact off path calls the original decoder directly. Learned residuals enter
after each upsampling block, with the frozen decoder still in the autograd graph.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
import re
import unicodedata

import torch
from torch import nn
from torch.nn import functional as F


def normalize_prompt(text: str) -> str:
    text = unicodedata.normalize('NFKC', text).casefold()
    return ' '.join(re.findall(r"\w+", text))


@dataclass(frozen=True)
class PromptRoute:
    families: tuple[str, ...]
    known: bool
    ambiguous: bool


class PromptRouter:
    """Fixed exact-clause table; unknown text disables the residual path.

    Ambiguous clauses retain *all* candidate labels. Composite prompts are
    segmented deterministically; no label from hidden metadata enters forward.
    """

    def __init__(self, table: dict):
        self.families = tuple(table['families'])
        if not self.families or len(set(self.families)) != len(self.families):
            raise ValueError('Expected unique nonempty gate families')
        self.clauses = {}
        for phrase, families in table['clauses'].items():
            words = tuple(normalize_prompt(phrase).split())
            values = frozenset(families)
            if not words or not values or not values <= set(self.families):
                raise ValueError('Invalid gate clause')
            self.clauses[words] = self.clauses.get(words, frozenset()) | values
        self.starts = {}
        for words, families in self.clauses.items():
            self.starts.setdefault(words[0], []).append((words, families))
        for entries in self.starts.values():
            entries.sort(key=lambda pair: (-len(pair[0]), pair[0]))

    def parse(self, prompt: str) -> PromptRoute:
        words = tuple(normalize_prompt(prompt).split())
        if not words:
            return PromptRoute((), False, False)
        # Enumerate every exact segmentation, unioning labels at each suffix.
        # A token may be skipped only if it is a fixed clause separator.
        suffix = {len(words): (frozenset(), False)}
        for start in range(len(words) - 1, -1, -1):
            options = []
            for phrase, labels in self.starts.get(words[start], ()):
                end = start + len(phrase)
                if words[start:end] == phrase and end in suffix:
                    tail, ambiguous = suffix[end]
                    options.append((labels | tail, ambiguous or len(labels) > 1))
            if words[start] in {'and', 'also', 'then'} and start + 1 in suffix:
                options.append(suffix[start + 1])
            if options:
                union = frozenset().union(*(entry[0] for entry in options))
                suffix[start] = (union, any(entry[1] for entry in options)
                                  or len({entry[0] for entry in options}) > 1)
        if 0 not in suffix or not suffix[0][0]:
            return PromptRoute((), False, False)
        labels, ambiguous = suffix[0]
        return PromptRoute(tuple(name for name in self.families if name in labels), True, ambiguous)


class PromptGate(nn.Module):
    def __init__(self, router: PromptRouter):
        super().__init__()
        self.router = router
        self.logits = nn.Parameter(torch.zeros(len(router.families)))
        self.family_index = {name: i for i, name in enumerate(router.families)}

    def forward(self, prompts: list[str]) -> torch.Tensor:
        values = self.logits.sigmoid()
        gates = []
        for prompt in prompts:
            route = self.router.parse(prompt)
            if route.known:
                indices = [self.family_index[name] for name in route.families]
                gates.append(values[indices].amin())
            else:
                gates.append(values.new_zeros(()))
        return torch.stack(gates).reshape(-1, 1, 1)


class GroundedResidual(nn.Module):
    def __init__(self, channels: int, audio_channels: int, width: int):
        super().__init__()
        self.wave_features = nn.Sequential(nn.Conv1d(audio_channels, width, 7, padding=3),
                                           nn.SiLU(), nn.Conv1d(width, width, 3, padding=1), nn.SiLU())
        self.decoder_features = nn.Conv1d(channels, width, 1)
        self.mix = nn.Sequential(nn.Conv1d(2 * width, width, 3, padding=1), nn.SiLU())
        self.zero_out = nn.Conv1d(width, channels, 1)
        nn.init.zeros_(self.zero_out.weight)
        nn.init.zeros_(self.zero_out.bias)

    def forward(self, waveform: torch.Tensor, decoded: torch.Tensor) -> torch.Tensor:
        # Every scale derives from the original X, not from an encoded target.
        x = F.adaptive_avg_pool1d(waveform, decoded.shape[-1])
        x = self.wave_features(x)
        d = self.decoder_features(decoded)
        return self.zero_out(self.mix(torch.cat((x, d), dim=1)))


class FGDDecoder(nn.Module):
    """Wrap an OobleckDecoder with frozen weights and trainable residuals.

    Inputs are B,C,T tensors on one dtype/device. X must have the exact decoded
    padded length. Cropping/padding policy belongs to the pinned audio loader.
    Strength is an inference control, not a trainable parameter. No hidden state
    or forward hooks are installed on the original model.
    """

    def __init__(self, decoder: nn.Module, router: PromptRouter, width: int = 32):
        super().__init__()
        if width < 1 or not len(decoder.block):
            raise ValueError('Positive width and Oobleck upsampling blocks required')
        self.decoder = decoder.requires_grad_(False).eval()
        self.audio_channels = decoder.conv2.out_channels
        self.gate = PromptGate(router)
        self.adapters = nn.ModuleList([
            GroundedResidual(block.conv_t1.out_channels, self.audio_channels, width)
            for block in decoder.block
        ])
        self.width = width

    def train(self, mode: bool = True):
        super().train(mode)
        self.decoder.eval()
        return self

    def forward(self, z: torch.Tensor, waveform: torch.Tensor | None,
                prompts: list[str] | None, *, strength: float = 1.0,
                no_gate: bool = False) -> torch.Tensor:
        if not isinstance(strength, (int, float)) or not math.isfinite(strength) or not 0 <= strength <= 1:
            raise ValueError('Strength must be finite and in [0, 1]')
        if strength == 0:
            return self.decoder(z)
        if z.ndim != 3 or z.shape[0] < 1:
            raise ValueError('Expected a nonempty B,C,T latent tensor')
        if waveform is None or waveform.ndim != 3 or waveform.shape[:2] != (z.shape[0], self.audio_channels):
            raise ValueError('Expected matching B,audio_channels,T waveform')
        if waveform.device != z.device or waveform.dtype != z.dtype:
            raise ValueError('Latent and waveform dtype/device must match')
        if prompts is None or len(prompts) != z.shape[0] or any(not isinstance(p, str) for p in prompts):
            raise ValueError('One prompt string per sample is required')
        if not torch.isfinite(waveform).all():
            raise ValueError('Waveform contains nonfinite samples')
        # Exact transposed-convolution length; no silent alignment changes.
        length = z.shape[-1]
        for block in self.decoder.block:
            conv = block.conv_t1
            length = ((length - 1) * conv.stride[0] - 2 * conv.padding[0]
                      + conv.dilation[0] * (conv.kernel_size[0] - 1) + conv.output_padding[0] + 1)
        if waveform.shape[-1] != length:
            raise ValueError('Waveform length must match the exact padded decode length')
        gates = z.new_ones((z.shape[0], 1, 1)) if no_gate else self.gate(prompts).to(z)
        # Unknown prompts are a true reference path, also after training.
        if not torch.any(gates):
            return self.decoder(z)
        hidden = self.decoder.conv1(z)
        for block, adapter in zip(self.decoder.block, self.adapters):
            hidden = block(hidden)
            hidden = hidden + strength * gates * adapter(waveform, hidden)
        return self.decoder.conv2(self.decoder.snake1(hidden))

    def adapter_state_dict(self) -> dict:
        """Checkpoint trainable state only; the frozen base is separately pinned."""
        return {key: value for key, value in self.state_dict().items() if not key.startswith('decoder.')}
