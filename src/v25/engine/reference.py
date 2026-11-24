"""Independent FP32 control paths, transcribed from the pinned team/upstream code.

No import from core: the candidate cannot define its own expected outputs.
Model loading alone is shared; all input, carry and stitch operations are separate.
"""
import torch


@torch.inference_mode()
def single(audio, item, model, vae):
    z = vae.encode(audio[None].to('cuda')).latent_dist.mode()
    pred = model.inference_flow(z.transpose(1, 2), item['prompt'],
        audiocond_latents=None, num_inference_steps=10, timesteps=None,
        guidance_scale=1., duration=30, seed=0, disable_progress=True,
        num_samples_per_prompt=1, callback_on_step_end=None, solver='Euler')
    return vae.decode(pred.transpose(2, 1)).sample.cpu().clamp(-1, 1)


@torch.inference_mode()
def official(audio, item, model, vae):
    # infer_single.py @ ab32b2d lines 107-183, including the final unused carry.
    chunks, start, length = [], 0, audio.shape[-1]
    while start < length:
        ch = audio[:, start:min(start + 1323000, length)]
        if ch.shape[1] < 1323000:
            ch = torch.nn.functional.pad(ch, (0, 1323000-ch.shape[1]))
        chunks.append(ch)
        start += 882000
    stack = torch.stack(chunks).to('cuda')
    zs = []
    for b in range(0, len(chunks), 10):
        zs.append(vae.encode(stack[b:b+10]).latent_dist.mode())
    degraded = torch.cat(zs)
    decoded, prev_cond = [], None
    for i in range(degraded.shape[0]):
        pred = model.inference_flow(degraded[i][None].transpose(1, 2), item['prompt'],
            audiocond_latents=prev_cond, num_inference_steps=10, timesteps=None,
            guidance_scale=1., duration=30, seed=0, disable_progress=True,
            num_samples_per_prompt=1, callback_on_step_end=None, solver='Euler')
        wave = vae.decode(pred.transpose(2, 1)).sample.cpu().clamp(-1, 1)
        decoded.append(wave)
        prev_cond = vae.encode(wave[:, :, -441000:].to('cuda')).latent_dist.mode().transpose(1, 2)
    final = decoded[0]
    for wave in decoded[1:]:
        alpha = torch.linspace(1., 0., 441000).view(1, 1, -1)
        blend = final[:, :, -441000:]*alpha + wave[:, :, :441000]*(1-alpha)
        final = torch.cat([final[:, :, :-441000], blend, wave[:, :, 441000:]], dim=2)
    return final[:, :, :length]
