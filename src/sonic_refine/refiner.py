"""Small bounded stereo STFT residual head, initialized at frozen baseline."""

import torch
from torch import nn
import torch.nn.functional as F


class Refiner(nn.Module):
    def __init__(
        self,
        width=32,
        depth=2,
        prompt_dim=1024,
        conditioning=True,
        n_fft=512,
        hop=128,
        bound=0.1,
        smoothing=3,
    ):
        super().__init__()
        if (
            width < 1
            or depth < 1
            or n_fft < 16
            or hop <= 0
            or hop > n_fft // 2
            or bound <= 0
            or smoothing % 2 != 1
        ):
            raise ValueError("Invalid head config")
        self.config = dict(
            width=width,
            depth=depth,
            prompt_dim=prompt_dim,
            conditioning=conditioning,
            n_fft=n_fft,
            hop=hop,
            bound=bound,
            smoothing=smoothing,
        )
        self.input = nn.Conv2d(14, width, 3, padding=1)
        self.layers = nn.ModuleList(
            [nn.Conv2d(width, width, 3, padding=1) for _ in range(depth - 1)]
        )
        self.film = nn.Linear(prompt_dim, 2 * width) if conditioning else None
        self.output = nn.Conv2d(width, 6, 1)
        nn.init.zeros_(self.output.weight)
        nn.init.zeros_(self.output.bias)
        self.register_buffer("window", torch.hann_window(n_fft), persistent=False)
        if sum(p.numel() for p in self.parameters()) > 2000000:
            raise ValueError("Head exceeds 2M parameter cap")

    def forward(self, x, y, prompt):
        if x.shape != y.shape or x.ndim != 3 or x.shape[1] != 2:
            raise ValueError("Expected aligned [batch,2,time]")
        c = self.config
        b, _, n = x.shape
        scale = x.square().mean((1, 2), keepdim=True).add(1e-8).sqrt()

        def stft(a):
            return torch.stft(
                (a / scale).reshape(b * 2, n),
                c["n_fft"],
                c["hop"],
                window=self.window,
                return_complex=True,
                pad_mode="constant",
            ).reshape(b, 2, c["n_fft"] // 2 + 1, -1) / (c["n_fft"] ** 0.5)

        sx, sy = stft(x), stft(y)
        diff = sy - sx
        coherence = (sx * sy.conj()).real / (sx.abs() * sy.abs() + 1e-6)
        feat = torch.cat(
            [sx.real, sx.imag, sy.real, sy.imag, diff.real, diff.imag, coherence], dim=1
        )
        h = F.silu(self.input(feat))
        if self.film is not None:
            gamma, beta = self.film(prompt).chunk(2, dim=1)
            h = (
                h * (1 + 0.1 * torch.tanh(gamma)[:, :, None, None])
                + 0.1 * beta[:, :, None, None]
            )
        for layer in self.layers:
            h = F.silu(layer(h))
        z = self.output(h)
        gate = torch.sigmoid(z[:, 4:])
        if c["smoothing"] > 1:
            gate = F.avg_pool2d(
                gate,
                (1, c["smoothing"]),
                stride=1,
                padding=(0, c["smoothing"] // 2),
                count_include_pad=False,
            )
        delta = (
            torch.complex(torch.tanh(z[:, :2]), torch.tanh(z[:, 2:4]))
            * gate
            * (c["n_fft"] ** 0.5)
        )
        wave = (
            torch.istft(
                delta.reshape(b * 2, delta.shape[-2], delta.shape[-1]),
                c["n_fft"],
                c["hop"],
                window=self.window,
                length=n,
            ).reshape(b, 2, n)
            * scale
        )
        rms = wave.square().mean((1, 2), keepdim=True).add(1e-12).sqrt()
        cap = c["bound"] * scale
        wave = wave * torch.minimum(torch.ones_like(rms), cap / rms)
        return y + wave


def infer_chunks(model, x, y, prompt, chunk=176400, overlap=0.5):
    if x.shape != y.shape or not 0 <= overlap < 1 or chunk <= 0:
        raise ValueError("Invalid chunk input")
    n = x.shape[-1]
    stride = max(1, int(chunk * (1 - overlap)))
    result = torch.zeros_like(y)
    norm = torch.zeros_like(y[:, :1])
    window = torch.hann_window(chunk, device=x.device).clamp_min(1e-3)[None, None]
    for start in range(0, n, stride):
        stop = min(start + chunk, n)
        length = stop - start
        a = F.pad(x[..., start:stop], (0, chunk - length))
        b = F.pad(y[..., start:stop], (0, chunk - length))
        pred = model(a, b, prompt)[..., :length]
        result[..., start:stop] += pred * window[..., :length]
        norm[..., start:stop] += window[..., :length]
        if stop == n:
            break
    return result / norm.clamp_min(1e-12)


def losses(pred, target, input_audio, identity_pred, identity_target, group, n_fft=512):
    """MRSTFT + group-specific differentiable attribute surrogates + no-op loss."""
    mr = pred.new_zeros(())
    for fft in (512, 1024, 2048):
        window = torch.hann_window(fft, device=pred.device)
        a = torch.stft(
            pred.flatten(0, 1),
            fft,
            fft // 4,
            window=window,
            return_complex=True,
            pad_mode="constant",
        ).abs()
        b = torch.stft(
            target.flatten(0, 1),
            fft,
            fft // 4,
            window=window,
            return_complex=True,
            pad_mode="constant",
        ).abs()
        mr = (
            mr
            + (a - b).norm() / (b.norm() + 1e-6)
            + (a.clamp_min(1e-5).log() - b.clamp_min(1e-5).log()).abs().mean()
        )
    mr = mr / 3

    # EQ uses normalized multiband spectral energy; Dynamics uses frame RMS spread.
    def attributes(a):
        mono = a.mean(1)
        spec = (
            torch.stft(
                mono,
                2048,
                512,
                window=torch.hann_window(2048, device=a.device),
                return_complex=True,
                pad_mode="constant",
            )
            .abs()
            .square()
        )
        freqs = torch.fft.rfftfreq(2048, 1 / 44100).to(a.device)
        bands = [20, 60, 250, 500, 2000, 4000, 6000, 10000, 16000, 20000]
        energy = torch.stack(
            [
                spec[:, (freqs >= lo) & (freqs < hi)].sum((1, 2))
                for lo, hi in zip(bands[:-1], bands[1:])
            ],
            1,
        )
        eq = energy / (energy.sum(1, keepdim=True) + 1e-8)
        rms = mono.unfold(-1, 2048, 1024).square().mean(-1).add(1e-8).sqrt()
        dyn = rms.std(-1, unbiased=False)
        return eq, dyn

    a, ad = attributes(pred)
    b, bd = attributes(target)
    eq = (a - b).abs().mean(1)
    dyn = (ad - bd).abs()
    attr = torch.where(group == 0, eq, dyn).mean()
    ident = (
        (identity_pred - identity_target).abs().mean()
        if identity_pred is not None
        else pred.new_zeros(())
    )
    return {"mrstft": mr, "attribute": attr, "identity": ident}
