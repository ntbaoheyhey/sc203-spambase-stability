"""DisCoder-inspired frozen encoder-X skip; preparation, not an F1 result.

The first Oobleck encoder convolution supplies all 128 channels. A grouped
128->32 projection and a dense temporal convolution replace the waveform
conditioner with the same number of active trainable parameters. The original
FGD module, gate, decoder attachments and scientific recipe are unchanged.
"""
from __future__ import annotations

import hashlib
import math

import torch
from torch import nn

from sonic_panel.fgd import FGDDecoder, PromptRouter


TAP = 'oobleck.encoder.conv1.output'
CONTEXT = 'first-convolution-on-padded-window-with-zero-outside-window'


def _digest(value: torch.Tensor) -> str:
    return hashlib.sha256(value.detach().cpu().contiguous().numpy().tobytes()).hexdigest()


def feature_receipt(features: torch.Tensor, *, x_sha256: str,
                    encoder_sha256: str, start_sample: int,
                    source_samples: int, hop: int) -> dict:
    """Bind a cached X-only feature window to immutable input/model identities.

    The caller verifies x_sha256 against its original decoded-X receipt. No
    target C or restoration latent is accepted by this function.
    """
    if features.ndim != 3 or features.shape[0] < 1 or features.shape[1] != 128:
        raise ValueError('Expected B,128,T encoder features')
    if features.dtype != torch.float32 or not torch.isfinite(features).all():
        raise ValueError('Finite float32 features required')
    for digest in (x_sha256, encoder_sha256):
        if len(digest) != 64 or any(c not in '0123456789abcdef' for c in digest):
            raise ValueError('Expected SHA256 identities')
    if (type(hop) is not int or hop < 1 or type(start_sample) is not int
            or type(source_samples) is not int or start_sample < 0
            or start_sample % hop or features.shape[-1] % hop
            or start_sample + features.shape[-1] > source_samples):
        raise ValueError('Invalid aligned window coordinates')
    return dict(schema=1, input_role='X', x_sha256=x_sha256,
                encoder_sha256=encoder_sha256, tap=TAP, context=CONTEXT,
                start_sample=start_sample, source_samples=source_samples,
                hop=hop, dtype='float32', shape=list(features.shape),
                feature_sha256=_digest(features))


def verify_feature_reuse(features: torch.Tensor, receipt: dict, **expected) -> None:
    """Refuse stale/relabelled X, model, tap, coordinates or feature bytes."""
    actual = feature_receipt(features, **expected)
    if actual != receipt:
        raise ValueError('Encoder-X feature receipt mismatch')


class EncoderXFGDDecoder(FGDDecoder):
    """Same-capacity FGD with frozen early encoder features of degraded X.

    Extract the tap on exactly the supplied padded waveform window. This is
    intentionally not claimed equivalent to cropping a full-clip encoding at
    the three boundary samples: the explicit window-context policy is pinned
    in feature receipts. Inference on a full clip uses its full padded window.
    """

    def __init__(self, encoder: nn.Module, decoder: nn.Module, router: PromptRouter):
        if (encoder.conv1.in_channels != 2 or encoder.conv1.out_channels != 128
                or decoder.conv2.out_channels != 2):
            raise ValueError('Pinned stereo / 128-channel Oobleck tap required')
        super().__init__(decoder, router, width=32)
        self.encoder = encoder.requires_grad_(False).eval()
        for adapter in self.adapters:
            # 128*32/8 + 32*32*3 = 3584 active weights, equal to the
            # original (2*32*7+32) + (32*32*3+32) waveform network.
            adapter.wave_features = nn.Sequential(
                nn.Conv1d(128, 32, 1, groups=8, bias=False), nn.SiLU(),
                nn.Conv1d(32, 32, 3, padding=1, bias=False), nn.SiLU())

    def train(self, mode: bool = True):
        super().train(mode)
        self.encoder.eval()
        return self

    def extract_x_features(self, waveform: torch.Tensor) -> torch.Tensor:
        if (waveform.ndim != 3 or waveform.shape[0] < 1 or waveform.shape[1] != 2
                or waveform.shape[-1] < 1 or not torch.isfinite(waveform).all()):
            raise ValueError('Finite nonempty B,2,T degraded-X window required')
        if waveform.dtype != torch.float32:
            raise ValueError('Pinned float32 encoder-X execution required')
        self.encoder.eval()
        with torch.no_grad():
            features = self.encoder.conv1(waveform)
        if (features.shape != (waveform.shape[0], 128, waveform.shape[-1])
                or not torch.isfinite(features).all()):
            raise ValueError('Frozen encoder tap shape/finite check failed')
        return features.detach()

    def forward(self, z: torch.Tensor, waveform: torch.Tensor | None,
                prompts: list[str] | None, *, strength: float = 1.0,
                no_gate: bool = False) -> torch.Tensor:
        if not isinstance(strength, (int, float)) or not math.isfinite(strength) or not 0 <= strength <= 1:
            raise ValueError('Strength must be finite and in [0, 1]')
        if strength == 0:
            return self.decoder(z)
        if z.ndim != 3 or z.shape[0] < 1 or z.dtype != torch.float32 or not torch.isfinite(z).all():
            raise ValueError('Finite nonempty float32 B,C,T latent required')
        if waveform is None or waveform.shape[:2] != (z.shape[0], 2) or waveform.ndim != 3:
            raise ValueError('Expected matching B,2,T degraded waveform')
        if waveform.device != z.device or waveform.dtype != z.dtype:
            raise ValueError('Latent and waveform dtype/device must match')
        if prompts is None or len(prompts) != z.shape[0] or any(not isinstance(p, str) for p in prompts):
            raise ValueError('One original prompt per sample required')
        length = z.shape[-1]
        for block in self.decoder.block:
            conv = block.conv_t1
            length = ((length - 1) * conv.stride[0] - 2 * conv.padding[0]
                      + conv.dilation[0] * (conv.kernel_size[0] - 1) + conv.output_padding[0] + 1)
        if waveform.shape[-1] != length or not torch.isfinite(waveform).all():
            raise ValueError('Finite X with exact padded decode length required')
        gates = z.new_ones((z.shape[0], 1, 1)) if no_gate else self.gate(prompts).to(z)
        if not torch.any(gates):
            return self.decoder(z)
        features = self.extract_x_features(waveform)
        hidden = self.decoder.conv1(z)
        for block, adapter in zip(self.decoder.block, self.adapters):
            hidden = block(hidden)
            hidden = hidden + strength * gates * adapter(features, hidden)
        return self.decoder.conv2(self.decoder.snake1(hidden))

    def adapter_state_dict(self) -> dict:
        return {k: v for k, v in self.state_dict().items()
                if not k.startswith(('encoder.', 'decoder.'))}
