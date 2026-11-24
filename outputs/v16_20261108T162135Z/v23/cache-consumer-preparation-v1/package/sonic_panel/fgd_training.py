"""Pure loss/augmentation primitives for the gated F0 bundle; no launch side effects."""
import torch
from torch import nn
from torch.nn import functional as F


class RestorationLoss(nn.Module):
    """MR-STFT + log-mel L1 + waveform L1; target is always clean C."""
    def __init__(self, sample_rate=44100, fft_sizes=(512, 1024, 2048), mel_bins=80, epsilon=1e-7):
        super().__init__()
        import librosa
        self.fft_sizes = tuple(fft_sizes)
        self.epsilon = epsilon
        for n_fft in self.fft_sizes:
            self.register_buffer('window_'+str(n_fft), torch.hann_window(n_fft))
        mel = librosa.filters.mel(sr=sample_rate, n_fft=2048, n_mels=mel_bins,
                                 fmin=0.0, fmax=sample_rate/2, htk=False, norm='slaney')
        self.register_buffer('mel_filter', torch.from_numpy(mel))

    def magnitude(self, value, n_fft):
        return torch.stft(value.flatten(0, 1), n_fft=n_fft, hop_length=n_fft//4,
            win_length=n_fft, window=getattr(self, 'window_'+str(n_fft)), center=True,
            pad_mode='reflect', normalized=False, return_complex=True).abs()

    def forward(self, prediction, clean):
        if prediction.shape != clean.shape or prediction.ndim != 3 or prediction.shape[-1] <= 2048:
            raise ValueError('Expected equal B,C,T waveforms longer than 2048 samples')
        total = prediction.new_zeros(())
        last = None
        for n_fft in self.fft_sizes:
            pred_mag, clean_mag = self.magnitude(prediction, n_fft), self.magnitude(clean, n_fft)
            diff = torch.linalg.vector_norm(pred_mag-clean_mag, dim=(-2, -1))
            ref = torch.linalg.vector_norm(clean_mag, dim=(-2, -1)).clamp_min(self.epsilon)
            convergence = (diff/ref).mean()
            log_error = F.l1_loss(torch.log(pred_mag.clamp_min(self.epsilon)),
                                 torch.log(clean_mag.clamp_min(self.epsilon)))
            total = total + convergence + log_error
            if n_fft == 2048:
                last = (pred_mag, clean_mag)
        if last is None:
            raise ValueError('The locked mel recipe requires a 2048-point STFT')
        pred_mel = torch.matmul(self.mel_filter, last[0]).clamp_min(self.epsilon).log()
        clean_mel = torch.matmul(self.mel_filter, last[1]).clamp_min(self.epsilon).log()
        losses = dict(mr_stft=total/len(self.fft_sizes), mel_l1=F.l1_loss(pred_mel, clean_mel),
                      waveform_l1=F.l1_loss(prediction, clean))
        return sum(losses.values()), losses


def condition_augmentation(degraded, clean, modes, generator):
    """Modes 0=X, 1=C, 2=white noise with X RMS, sampled on train only."""
    if degraded.shape != clean.shape or modes.shape != (degraded.shape[0],):
        raise ValueError('Batch/augmentation shape mismatch')
    if not torch.all((modes >= 0) & (modes <= 2)):
        raise ValueError('Unknown condition augmentation')
    noise = torch.randn(degraded.shape, generator=generator, dtype=degraded.dtype, device=degraded.device)
    rms_x = degraded.square().mean(dim=(1, 2), keepdim=True).sqrt()
    rms_noise = noise.square().mean(dim=(1, 2), keepdim=True).sqrt().clamp_min(1e-12)
    noise = noise * (rms_x/rms_noise)
    result = torch.where((modes == 1)[:, None, None], clean, degraded)
    return torch.where((modes == 2)[:, None, None], noise, result)


def perturbed_clean_latents(clean_latents, sigma, generator):
    if not isinstance(sigma, (float, int)) or not 0 <= sigma < float('inf'):
        raise ValueError('A finite nonnegative measured sigma is required')
    return clean_latents + sigma * torch.randn(clean_latents.shape,
        dtype=clean_latents.dtype, device=clean_latents.device, generator=generator)
