"""Pinned torchmetrics SI-SNR functions with explicit paired-support checks."""
import ast
from functools import lru_cache
import hashlib
import json
from pathlib import Path
from .msr import kaggle_only


@lru_cache(maxsize=1)
def pinned_function():
    kaggle_only()
    import torch
    pin = json.loads((Path(__file__).parent/'sisnr_pin.json').read_text())
    names = {'_check_same_shape', 'scale_invariant_signal_distortion_ratio',
             'scale_invariant_signal_noise_ratio'}
    nodes = {}
    for row in pin['source_files']:
        path = Path(row['path'])
        assert hashlib.sha256(path.read_bytes()).hexdigest() == row['sha256']
        if path.suffix != '.py':
            continue
        for node in ast.parse(path.read_text()).body:
            if isinstance(node, ast.FunctionDef) and node.name in names:
                assert node.name not in nodes
                nodes[node.name] = node
    assert set(nodes) == names
    env = dict(torch=torch, Tensor=torch.Tensor)
    exec(compile(ast.Module(body=list(nodes.values()), type_ignores=[]),
                 'torchmetrics-1.8.2-pinned-sisnr', 'exec'), env)
    return env['scale_invariant_signal_noise_ratio']


def evaluate(reference, candidate):
    kaggle_only()
    import torch
    ref = torch.as_tensor(reference, dtype=torch.float32, device='cpu')
    pred = torch.as_tensor(candidate, dtype=torch.float32, device='cpu')
    if ref.shape != pred.shape or ref.ndim != 2 or ref.shape[0] not in (1,2) or ref.shape[-1] < 2:
        raise ValueError('Exact paired channel-first support required')
    if not torch.isfinite(ref).all() or not torch.isfinite(pred).all():
        raise ValueError('Nonfinite SI-SNR input')
    if ((ref-ref.mean(dim=-1, keepdim=True)).square().sum(dim=-1) == 0).any():
        return dict(status='UNDEFINED_CONSTANT_REFERENCE', value=None)
    values = pinned_function()(pred, ref)
    if not torch.isfinite(values).all():
        raise ValueError('Nonfinite SI-SNR output')
    return dict(status='VALID', value=float(values.mean()), channels=values.tolist(),
                metric='torchmetrics_1_8_2_sisnr_zero_mean_stereo_mean',
                historical_library_version='UNSPECIFIED', historical_paper_parity='NOT_VALIDATED')


def controls():
    """Run before benchmark outcomes, on Kaggle only."""
    kaggle_only()
    import torch
    ref = torch.tensor([[3.,-.5,2.,7.]])
    pred = torch.tensor([[2.5,0.,2.,8.]])
    one = evaluate(ref, pred)
    other = evaluate(ref, torch.tensor([[3., 1., -1., 6.]]))
    two = evaluate(ref.repeat(2,1), torch.cat([pred, torch.tensor([[3., 1., -1., 6.]])]))
    shifted = evaluate(ref+4., pred-3.)
    result = dict(author_example=abs(one['value']-15.0918) <= 1e-3,
                  stereo_mean=abs(two['value']-(one['value']+other['value'])/2) <= 1e-6,
                  zero_mean_offset_invariance=abs(shifted['value']-one['value']) <= 1e-6,
                  constant_reference_explicit=evaluate(torch.zeros_like(ref),pred)['value'] is None)
    for name,r,p in [('unequal_support',ref,pred[:,:-1]),
                     ('nonfinite',ref,torch.full_like(pred,float('nan')))]:
        try:
            evaluate(r,p)
        except ValueError:
            result[name+'_rejected'] = True
        else:
            result[name+'_rejected'] = False
    assert all(result.values()), 'SI-SNR controls failed before public outcomes'
    return result
