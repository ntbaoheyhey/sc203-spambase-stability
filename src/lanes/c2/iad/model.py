"""CFW-style 1-D residuals around the pinned Diffusers Oobleck decoder."""
from __future__ import annotations
import math
import torch
from torch import nn
from torch.utils.checkpoint import checkpoint


class Fusion(nn.Module):
    def __init__(self, channels: int, width: int):
        super().__init__()
        self.x_proj = nn.Conv1d(channels, width, 1)
        self.d_proj = nn.Conv1d(channels, width, 1)
        self.mix = nn.Sequential(nn.Conv1d(width * 2, width, 3, padding=1), nn.SiLU())
        self.out = nn.Conv1d(width, channels, 1)
        nn.init.zeros_(self.out.weight)
        nn.init.zeros_(self.out.bias)

    def forward(self, x, h):
        if x.shape != h.shape:
            raise ValueError("X and decoder features must have identical shape; no interpolation")
        return self.out(self.mix(torch.cat((self.x_proj(x), self.d_proj(h)), dim=1)))


class IADDecoder(nn.Module):
    """No hooks or copy of weight_norm modules. w=0 calls the original decoder.

    no_x=True is full-decoder fine-tuning (DFT0), not parameter-matched PEFT.
    It never consumes X. Strength control applies only to the frozen-base IAD.
    """
    def __init__(self, vae, width=32, no_x=False, gradient_checkpointing=False):
        super().__init__()
        if width < 1 or not hasattr(vae.decoder, "block"):
            raise ValueError("Expected Diffusers Oobleck with positive adapter width")
        self.vae = vae.requires_grad_(False).eval()
        self.no_x = bool(no_x)
        self.width = width
        self.gradient_checkpointing = gradient_checkpointing
        self.hop = math.prod(int(b.conv_t1.stride[0]) for b in vae.decoder.block)
        self.channels = [int(b.conv_t1.out_channels) for b in vae.decoder.block]
        if len(vae.encoder.block) != len(self.channels):
            raise ValueError("Encoder/decoder depth mismatch")
        if self.no_x:
            self.vae.decoder.requires_grad_(True)
            self.adapters = nn.ModuleList()
        else:
            self.adapters = nn.ModuleList(Fusion(c, width) for c in self.channels)

    def train(self, mode=True):
        super().train(mode)
        self.vae.eval()
        self.vae.decoder.train(mode and self.no_x)
        return self

    @torch.no_grad()
    def encode_clean(self, clean):
        return self.vae.encode(clean).latent_dist.mode().detach()

    @torch.no_grad()
    def x_features(self, x):
        h = self.vae.encoder.conv1(x)
        features = [h]
        # Stop before the latent bottleneck: all five decoder scales have a match.
        for block in list(self.vae.encoder.block)[:-1]:
            h = block(h)
            features.append(h)
        return list(reversed(features))

    def forward(self, z, x=None, *, w=1.0):
        if not isinstance(w, (int, float)) or not math.isfinite(w) or not 0 <= w <= 1:
            raise ValueError("w must be finite and in [0, 1]")
        if self.no_x:
            if x is not None:
                raise ValueError("--no-x forbids passing X")
            if w != 1:
                raise ValueError("DFT0 has no frozen reference for a w sweep")
        elif w == 0:
            return self.vae.decoder(z)
        if z.ndim != 3 or z.shape[0] < 1 or not torch.isfinite(z).all():
            raise ValueError("Expected finite nonempty B,C,T latents")
        features = None
        if not self.no_x:
            expected = (z.shape[0], self.vae.config.audio_channels, z.shape[-1] * self.hop)
            if x is None or tuple(x.shape) != expected or not torch.isfinite(x).all():
                raise ValueError("X must match exact latent support and audio channels")
            if x.device != z.device or x.dtype != z.dtype:
                raise ValueError("X and z dtype/device differ")
            features = self.x_features(x)
        decoder = self.vae.decoder
        h = decoder.conv1(z)
        for i, block in enumerate(decoder.block):
            if self.gradient_checkpointing and self.training and torch.is_grad_enabled():
                # non-reentrant preserves gradients to adapters even when z is detached.
                h = checkpoint(block, h, use_reentrant=False)
            else:
                h = block(h)
            if features is not None:
                h = h + w * self.adapters[i](features[i], h)
        return decoder.conv2(decoder.snake1(h))

    def trainable_parameters(self):
        return (p for p in self.parameters() if p.requires_grad)

    def learned_state(self):
        module = self.vae.decoder if self.no_x else self.adapters
        return {k: v.detach().cpu().clone() for k, v in module.state_dict().items()}

    def load_learned_state(self, state):
        module = self.vae.decoder if self.no_x else self.adapters
        module.load_state_dict(state, strict=True)

    def architecture(self):
        return dict(no_x=self.no_x, width=self.width, hop=self.hop, channels=self.channels,
                    trainable_parameters=sum(p.numel() for p in self.trainable_parameters()),
                    encoder_frozen=not any(p.requires_grad for p in self.vae.encoder.parameters()),
                    decoder_frozen=not any(p.requires_grad for p in self.vae.decoder.parameters()))
