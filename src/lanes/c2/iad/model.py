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
    def __init__(self, vae, width=32, no_x=False, gradient_checkpointing=False,
                 prompt_mode="off", vocal_mode="off"):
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

        if prompt_mode not in ('off','labels','null') or vocal_mode not in ('off','stem','null'):
            raise ValueError('Unsupported prompt or vocal mode')
        self.prompt_mode, self.vocal_mode = prompt_mode, vocal_mode
        self.extended = prompt_mode != 'off' or vocal_mode != 'off'
        if self.no_x and self.extended:
            raise ValueError('DFT0 cannot condition on prompt or vocal')
        self.extra = nn.ModuleDict()
        if prompt_mode != 'off':
            from .round2 import TYPES
            gate = nn.Linear(len(TYPES), len(self.channels))
            nn.init.zeros_(gate.weight)
            nn.init.zeros_(gate.bias)
            self.extra['gate'] = gate
        if vocal_mode != 'off':
            self.extra['vocal'] = nn.ModuleList(Fusion(c, width) for c in self.channels)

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

    def forward(self, z, x=None, *, w=1.0, labels=None, vocal=None):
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
        gates = None
        if self.prompt_mode != 'off':
            gate = self.extra['gate']
            if self.prompt_mode == 'null':
                if labels is not None:
                    raise ValueError('Null prompt must not receive labels')
                labels = z.new_zeros((z.shape[0], gate.in_features))
            if labels is None or labels.shape != (z.shape[0], gate.in_features) or not torch.isfinite(labels).all():
                raise ValueError('Prompt labels must match the batch and vocabulary')
            gates = gate(labels.to(z)).sigmoid()
        elif labels is not None:
            raise ValueError('Prompt input supplied without a gate')
        vocal_features = None
        if self.vocal_mode != 'off':
            if self.vocal_mode == 'null':
                if vocal is not None:
                    raise ValueError('Null vocal must not receive a stem')
                vocal = torch.zeros_like(x)
            if (vocal is None or vocal.shape != x.shape or vocal.dtype != x.dtype
                    or vocal.device != x.device or not torch.isfinite(vocal).all()):
                raise ValueError('Vocal stem must match the native X window')
            vocal_features = self.x_features(vocal)
        elif vocal is not None:
            raise ValueError('Vocal input supplied without a branch')
        decoder = self.vae.decoder
        h = decoder.conv1(z)
        for i, block in enumerate(decoder.block):
            if self.gradient_checkpointing and self.training and torch.is_grad_enabled():
                # non-reentrant preserves gradients to adapters even when z is detached.
                h = checkpoint(block, h, use_reentrant=False)
            else:
                h = block(h)
            if features is not None:
                residual = self.adapters[i](features[i], h)
                if gates is not None:
                    residual = residual * gates[:,i,None,None]
                if vocal_features is not None:
                    residual = residual + self.extra['vocal'][i](vocal_features[i], h)
                h = h + w * residual
        return decoder.conv2(decoder.snake1(h))

    def trainable_parameters(self):
        return (p for p in self.parameters() if p.requires_grad)

    def learned_state(self):
        module = self.vae.decoder if self.no_x else self.adapters
        state = dict(module.state_dict())
        state.update({'extra.'+k:v for k,v in self.extra.state_dict().items()})
        return {k:v.detach().cpu().clone() for k,v in state.items()}

    def load_learned_state(self, state):
        module = self.vae.decoder if self.no_x else self.adapters
        module.load_state_dict({k:v for k,v in state.items() if not k.startswith('extra.')}, strict=True)
        self.extra.load_state_dict({k[6:]:v for k,v in state.items() if k.startswith('extra.')}, strict=True)

    def architecture(self):
        architecture = dict(no_x=self.no_x, width=self.width, hop=self.hop, channels=self.channels,
                    trainable_parameters=sum(p.numel() for p in self.trainable_parameters()),
                    encoder_frozen=not any(p.requires_grad for p in self.vae.encoder.parameters()),
                    decoder_frozen=not any(p.requires_grad for p in self.vae.decoder.parameters()))
        if self.extended:
            architecture.update(prompt_mode=self.prompt_mode, vocal_mode=self.vocal_mode)
        return architecture
