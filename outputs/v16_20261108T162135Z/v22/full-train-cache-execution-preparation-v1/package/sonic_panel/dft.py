"""Capacity-matched z-only decoder adaptation for the v22 control arm.

This is the small-adapter control permitted by v22, not a reproduction of
AudioGAR's full-decoder/adversarial training. It has no waveform/text input.
"""
from __future__ import annotations

import math

import torch
from torch import nn

from sonic_panel.fgd import GroundedResidual


class DFTDecoder(nn.Module):
    """Frozen decoder with the same residual core and parameter count as FGD.

The two-channel side input at each block is a parameter-free channel fold of
that block's latent-derived features. The other branch sees *all* features via
the same learned projection as FGD. No clean/degraded waveform is accessible.
FGD's prompt gate parameters are replaced by active channel-group gates. The
groups are fixed before outcomes; they do not encode degradation labels.
"""

    def __init__(self, decoder: nn.Module, width: int = 32, gate_groups: int = 19):
        super().__init__()
        if width < 1 or gate_groups < 1 or not len(decoder.block):
            raise ValueError('Positive width, gate groups and decoder blocks required')
        self.decoder = decoder.requires_grad_(False).eval()
        self.audio_channels = decoder.conv2.out_channels
        channels = [block.conv_t1.out_channels for block in decoder.block]
        if any(c < self.audio_channels for c in channels) or max(channels) < gate_groups:
            raise ValueError('Every gate must address an active decoder channel')
        self.gate_logits = nn.Parameter(torch.zeros(gate_groups))
        self.adapters = nn.ModuleList([
            GroundedResidual(c, self.audio_channels, width) for c in channels
        ])
        self.width = width

    def train(self, mode: bool = True):
        super().train(mode)
        self.decoder.eval()
        return self

    def forward(self, z: torch.Tensor, *, strength: float = 1.0,
                no_gate: bool = False) -> torch.Tensor:
        if not isinstance(strength, (int, float)) or not math.isfinite(strength) or not 0 <= strength <= 1:
            raise ValueError('Strength must be finite and in [0, 1]')
        if strength == 0:
            return self.decoder(z)
        if z.ndim != 3 or z.shape[0] < 1 or z.shape[-1] < 1 or not torch.isfinite(z).all():
            raise ValueError('Expected finite nonempty B,C,T latents')
        hidden = self.decoder.conv1(z)
        for block, adapter in zip(self.decoder.block, self.adapters):
            hidden = block(hidden)
            side = torch.cat([part.mean(dim=1, keepdim=True)
                              for part in torch.tensor_split(hidden, self.audio_channels, dim=1)], dim=1)
            residual = adapter(side, hidden)
            if not no_gate:
                indices = torch.arange(hidden.shape[1], device=hidden.device) % self.gate_logits.numel()
                residual = residual * self.gate_logits.sigmoid()[indices][None, :, None].to(hidden)
            hidden = hidden + strength * residual
        return self.decoder.conv2(self.decoder.snake1(hidden))

    def adapter_state_dict(self) -> dict:
        return {key: value for key, value in self.state_dict().items() if not key.startswith('decoder.')}
