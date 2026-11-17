"""Matched K7b paths: frame geometry and projection after each Euler update."""
import ast
import inspect
from pathlib import Path
import textwrap
import types


def kaggle_only():
    assert Path('/kaggle/input').exists(), 'Numerical execution stays on Kaggle'


def frame_plan(samples, hop=2048, window=645, overlap=215):
    kaggle_only()
    assert isinstance(samples, int) and samples > 0
    assert hop > 0 and 0 < overlap < window
    total = max(window, (samples + hop - 1) // hop)
    tail = total - window
    starts = list(range(0, tail + 1, window - overlap))
    if starts[-1] != tail:
        # Shift an almost-covered terminal window instead of adding a tiny one.
        if len(starts) > 1 and tail - starts[-1] <= overlap:
            starts[-1] = tail
        else:
            starts.append(tail)
    assert starts[0] == 0 and starts == sorted(set(starts))
    assert starts[-1] + window == total
    assert all(b <= a + window for a, b in zip(starts, starts[1:]))
    return dict(starts=starts, window=window, total=total, hop=hop,
                samples=samples, padded_samples=total * hop,
                sample_starts=[s * hop for s in starts])


def project_paths(paths, starts, total):
    """Normalize linear overlap weights; time axis is second-last (B,T,C)."""
    kaggle_only()
    import torch
    assert len(paths) == len(starts) > 0
    assert starts[0] == 0 and starts == sorted(set(starts))
    first = paths[0]
    assert first.ndim == 3 and first.shape[0] == 1
    length = first.shape[1]
    assert starts[-1] + length == total
    assert all(b <= a + length for a, b in zip(starts, starts[1:]))
    assert all(p.shape == first.shape and p.device == first.device and
               p.dtype == first.dtype and torch.isfinite(p).all() for p in paths)
    merged = torch.zeros((1, total, first.shape[2]), dtype=first.dtype, device=first.device)
    denominator = torch.zeros((1, total, 1), dtype=first.dtype, device=first.device)
    for i, (path, start) in enumerate(zip(paths, starts)):
        weights = torch.ones(length, dtype=first.dtype, device=first.device)
        if i:
            size = starts[i - 1] + length - start
            if size:
                assert size >= 2, 'One-frame overlap cannot support endpoint fades'
                weights[:size] *= torch.linspace(0., 1., size, dtype=first.dtype, device=first.device)
        if i + 1 < len(paths):
            size = start + length - starts[i + 1]
            if size:
                assert size >= 2, 'One-frame overlap cannot support endpoint fades'
                weights[-size:] *= torch.linspace(1., 0., size, dtype=first.dtype, device=first.device)
        weights = weights[None, :, None]
        merged[:, start:start + length] += path * weights
        denominator[:, start:start + length] += weights
    assert (denominator > 0).all(), 'No unsupported sample may be silently filled'
    merged = merged / denominator
    assert torch.isfinite(merged).all()
    return [merged[:, s:s + length].clone() for s in starts]


def generator_source(model_source):
    """Preserve the pinned method except its single Euler state-update seam."""
    nodes = [n for n in ast.walk(ast.parse(model_source))
             if isinstance(n, ast.FunctionDef) and n.name == 'inference_flow']
    assert len(nodes) == 1
    node = nodes[0]
    source = textwrap.dedent('\n'.join(model_source.splitlines()[node.lineno-1:node.end_lineno]) + '\n')
    update = 'latents = latents + dt * velo_pred # Euler...'
    assert source.count(update) == 1
    source = source.replace(update, 'latents = yield (latents + dt * velo_pred) # K7b state exchange')
    ast.parse(source)
    assert sum(isinstance(n, ast.Yield) for n in ast.walk(ast.parse(source))) == 1
    return source


def bind_generator(model, source):
    kaggle_only()
    namespace = dict(inspect.unwrap(model.inference_flow).__globals__)
    exec(compile(source, '<k7b-pinned-flow>', 'exec'), namespace)
    return types.MethodType(namespace['inference_flow'], model)


def exchange_steps(generators, starts, total, steps, fuse):
    """Each path does one model update per round; projection adds no model call."""
    kaggle_only()
    import torch
    assert isinstance(steps, int) and steps > 0 and isinstance(fuse, bool)
    assert len(generators) == len(starts) > 0
    try:
        with torch.inference_mode():
            proposals = [next(g) for g in generators]
            for step in range(steps):
                assert all(torch.isfinite(p).all() for p in proposals)
                states = project_paths(proposals, starts, total) if fuse else proposals
                if step + 1 < steps:
                    proposals = [g.send(state) for g, state in zip(generators, states)]
                else:
                    returned = []
                    for g, state in zip(generators, states):
                        try:
                            g.send(state)
                        except StopIteration as end:
                            assert torch.equal(end.value, state), 'The method must return its final exchanged state'
                            returned.append(end.value)
                        else:
                            raise AssertionError('Unexpected extra Euler step')
                    return returned
    finally:
        for g in generators:
            g.close()


def run_matched_flow(model, initial_paths, plan, prompt, source, fuse):
    kaggle_only()
    assert model.audio_seq_len == plan['window'] == 645
    assert len(initial_paths) == len(plan['starts'])
    flow = bind_generator(model, source)
    args = dict(audiocond_latents=None, num_inference_steps=10, timesteps=None,
                guidance_scale=1., duration=30, seed=0, disable_progress=True,
                num_samples_per_prompt=1, callback_on_step_end=None, solver='Euler')
    generators = [flow(z.clone(), prompt, **args) for z in initial_paths]
    return exchange_steps(generators, plan['starts'], plan['total'], 10, fuse)
