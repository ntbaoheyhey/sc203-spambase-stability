"""Current upstream raw distance, explicitly distinct from challenge-era scores."""
import math
from .msr import at_48khz, kaggle_only


def distance(reference, candidate, sample_rate):
    kaggle_only()
    import torch
    import pyohrli
    reference, candidate = torch.as_tensor(reference), torch.as_tensor(candidate)
    if reference.shape != candidate.shape:
        raise ValueError('Paired support must match')
    ref = at_48khz(reference, sample_rate).mean(dim=0)
    pred = at_48khz(candidate, sample_rate).mean(dim=0)
    if len(ref) < 48000:
        raise ValueError('C4 current-Zimtohrli profile requires at least one second')
    row = dict(metric='zimtohrli_bca3c9cd_raw_mono',channel_policy='arithmetic_mean',
               metric_sample_rate=48000,challenge_era_parity='NOT_VALIDATED')
    if ref.abs().max().item() > 1 or pred.abs().max().item() > 1:
        return dict(row,status='OUT_OF_RANGE_NO_CLIPPING',value=None)
    if ref.square().sum().item() == 0:
        return dict(row,status='UNDEFINED_SILENT_REFERENCE',value=None)
    metric = pyohrli.Pyohrli()
    assert metric.sample_rate == 48000
    value = metric.distance(ref.numpy(),pred.numpy())
    if not math.isfinite(value):
        raise ValueError('Nonfinite current Zimtohrli distance')
    return dict(row,status='VALID',value=value,mos_mapping_applied=False,
                num_rotators=metric.num_rotators,
                configuration_policy='Unmodified default C++ constructor at the pinned source commit',
                legacy_parameter_getters='UNAVAILABLE_IN_PINNED_CPP_BINDING')
