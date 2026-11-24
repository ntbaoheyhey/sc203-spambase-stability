"""Kaggle GPU wrapper for the preregistered matched K7b intervention."""
import hashlib
import time
from pathlib import Path
from k7_latent_adapter import frame_plan, project_paths, run_matched_flow


def tensor_hash(value):
    return hashlib.sha256(value.detach().float().cpu().contiguous().numpy().tobytes()).hexdigest()


def initialize(engine, audio):
    import torch
    assert Path('/kaggle/input').exists() and torch.cuda.is_available()
    assert audio.shape == (2, 3969000) and torch.isfinite(audio).all()
    engine.load()
    begin = time.perf_counter(); plan = frame_plan(audio.shape[-1])
    assert plan['starts'] == [0, 430, 860, 1293]
    padded = torch.nn.functional.pad(audio, (0, plan['padded_samples']-audio.shape[-1]))
    local = []
    with torch.inference_mode():
        for start in plan['sample_starts']:
            window = padded[:, start:start+plan['window']*plan['hop']]
            z = engine.vae32.encode(window[None].to('cuda', dtype=torch.float32)).latent_dist.mode()
            z = z.float().transpose(1, 2).contiguous()
            assert z.shape == (1, 645, 64) and torch.isfinite(z).all()
            local.append(z)
        initial = project_paths(local, plan['starts'], plan['total'])
    torch.cuda.synchronize(); seconds = time.perf_counter()-begin
    trace = dict(plan=plan, local_hashes=[tensor_hash(z) for z in local],
                 initial_hashes=[tensor_hash(z) for z in initial],
                 initialization_s=seconds, source='local VAE mode encodes, normalized latent consensus',
                 runtime_scope='One shared initialization measured once; charged equally to each arm pipeline')
    return initial, plan, trace


def counted_flow(model, initial, plan, prompt, source, fuse=None):
    """fuse=None is the pristine full method, used only for GPU identity."""
    import torch
    original = model.transformer.forward; calls = []
    def counted(*args, **kwargs):
        calls.append(float(kwargs['timestep'].item()))
        return original(*args, **kwargs)
    model.transformer.forward = counted
    try:
        with torch.inference_mode():
            if fuse is None:
                result = [model.inference_flow(z.clone(), prompt, audiocond_latents=None,
                    num_inference_steps=10, timesteps=None, guidance_scale=1., duration=30,
                    seed=0, disable_progress=True, num_samples_per_prompt=1,
                    callback_on_step_end=None, solver='Euler') for z in initial]
            else:
                result = run_matched_flow(model, initial, plan, prompt, source, fuse)
    finally:
        model.transformer.forward = original
    expected = torch.linspace(1., 0., 11)[:-1].tolist()
    assert calls == (expected*len(initial) if fuse is None else
                     [t for t in expected for _ in initial])
    assert model.transformer.forward == original
    return result, dict(nfe=len(calls), timesteps=calls, counter_restored=True)


def identity(engine, initial, plan, prompt, source):
    import torch
    begin = time.perf_counter()
    direct, direct_trace = counted_flow(engine.model, initial, plan, prompt, source)
    adapted, adapted_trace = counted_flow(engine.model, initial, plan, prompt, source, False)
    equal = [bool(torch.equal(a, b)) for a, b in zip(direct, adapted)]
    result = dict(all_pass=all(equal), per_window_equal=equal,
                  max_abs_differences=[float((a-b).abs().max()) for a, b in zip(direct, adapted)],
                  direct=direct_trace, adapted=adapted_trace,
                  wall_s=time.perf_counter()-begin, scope='Pristine method versus no-fusion generator on identical canonical inputs')
    assert result['all_pass'], 'No scoring after a failed GPU identity'
    return result


def infer_arm(engine, initial, plan, prompt, source, arm, initialization_s):
    import torch
    from core import stitch_chunks, tensor_stats
    assert arm in ('W_grid', 'L_grid')
    begin = time.perf_counter()
    predicted, trace = counted_flow(engine.model, initial, plan, prompt, source, arm == 'L_grid')
    torch.cuda.synchronize(); flow_s = time.perf_counter()-begin
    decode_start = time.perf_counter(); decoded = []; preclamp = []
    with torch.inference_mode():
        for z in predicted:
            wave = engine.vae32.decode(z.transpose(2, 1)).sample.float().cpu()
            assert wave.shape == (1, 2, 1320960) and torch.isfinite(wave).all()
            preclamp.append(tensor_stats(wave)); decoded.append(wave.clamp(-1., 1.))
        final = stitch_chunks(decoded, plan['sample_starts'], plan['padded_samples'], 'fix')
        final = final[..., :plan['samples']]
    torch.cuda.synchronize(); decode_stitch_s = time.perf_counter()-decode_start
    assert final.shape == (1, 2, 3969000) and torch.isfinite(final).all()
    return final, dict(arm=arm, flow=trace, flow_s=flow_s, decode_stitch_s=decode_stitch_s,
        shared_initialization_s=initialization_s, initial_hashes=[tensor_hash(z) for z in initial],
        starts=plan['sample_starts'], decoded_frames=[1320960]*len(decoded),
        valid_support=[0, plan['samples']], common_scoring_support=[0, 3966960],
        preclamp=preclamp, output_stats=tensor_stats(final),
        measured_arm_s=flow_s+decode_stitch_s,
        pipeline_s_before_export=initialization_s+flow_s+decode_stitch_s,
        runtime_scope='Shared initialization charged once per arm plus measured flow/decode/stitch; final export added separately',
        audio_reference='zero at all windows', duration_token=30, initialization='shared canonical latent')
