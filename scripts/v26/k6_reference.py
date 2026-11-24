"""Inject first-chunk pooled reference without editing the pinned base engine."""
import time


def infer_reference(engine, audio, item, config, reference=None, condition='zero'):
    import torch
    assert audio.shape == (2, 1323000) and config.skip_redundant
    assert not config.vae_fp16 and not config.amp and config.vae_mode == 'mode'
    engine.load()
    begin = time.perf_counter()
    latent = None
    with torch.inference_mode():
        if reference is not None:
            assert reference.shape == (2, 441000) and torch.isfinite(reference).all()
            latent = engine.vae32.encode(reference[None].to('cuda', dtype=torch.float32))
            latent = latent.latent_dist.mode().float().transpose(1, 2)
            assert latent.shape[0] == 1 and latent.shape[1] == 215
            assert torch.isfinite(latent).all()
        torch.cuda.synchronize()
        reference_seconds = time.perf_counter() - begin
        original = engine.model.inference_flow
        calls = 0
        def conditioned(*args, **kwargs):
            nonlocal calls
            assert calls == 0 and kwargs['audiocond_latents'] is None
            calls += 1
            if latent is not None:
                kwargs['audiocond_latents'] = latent
            return original(*args, **kwargs)
        engine.model.inference_flow = conditioned
        try:
            wave, record = engine.infer(audio, item, config)
        finally:
            engine.model.inference_flow = original
        assert calls == 1 and record['n_chunks'] == 1
    record['reference'] = dict(condition=condition, input_frames=441000 if reference is not None else 0,
                               latent_shape=list(latent.shape) if latent is not None else None,
                               encode_s=reference_seconds, injected_calls=calls)
    record['pipeline_s_including_reference'] = record['wall_s'] + reference_seconds
    return wave, record

