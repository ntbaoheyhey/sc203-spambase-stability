"""Derive DFT0 from C2's explicit training arguments without changing its budget."""
from pathlib import PurePosixPath

# Reviewed draft parser. Science additionally requires the immutable C2 delivery.
VALUE_OPTIONS = {
    '--manifest', '--manifest-sha256', '--split-lock-sha256', '--data-root', '--vae-dir', '--output', '--code-commit',
    '--latent-source', '--steps', '--frames', '--halo-frames', '--width', '--accumulation', '--lr',
    '--seed', '--precision', '--save-every', '--session-seconds', '--run-gpu-hours',
    '--resume', '--resume-sha256', '--require-sources', '--probe-sources',
    '--latent-contract-sha256',
}
FLAG_OPTIONS = {'--no-x', '--gradient-checkpointing', '--disable-cudnn'}
REQUIRED = VALUE_OPTIONS - {'--resume', '--resume-sha256', '--require-sources', '--latent-contract-sha256'}


def parse_options(tokens):
    result = {}; index = 0
    while index < len(tokens):
        option = tokens[index]
        if option in result or option not in VALUE_OPTIONS | FLAG_OPTIONS:
            raise ValueError('Duplicate or unreviewed C2 option: '+option)
        if option in FLAG_OPTIONS:
            result[option] = True
            index += 1
        else:
            if index+1 == len(tokens) or tokens[index+1].startswith('--'):
                raise ValueError('Missing option value: '+option)
            result[option] = tokens[index+1]
            index += 2
    if not REQUIRED <= result.keys():
        raise ValueError('Require explicit C2 values, not implicit defaults')
    if ('--resume' in result) != ('--resume-sha256' in result):
        raise ValueError('Resume must include its hash')
    return result


def derive_dft0(iad_tokens, *, output):
    original = parse_options(iad_tokens)
    if original.get('--no-x') or '--resume' in original:
        raise ValueError('Start from a fresh IAD recipe; never resume an IAD checkpoint as DFT0')
    path = PurePosixPath(output)
    if path.is_absolute() or '..' in path.parts or not str(path).startswith('c4-'):
        raise ValueError('Use a C4-relative Kaggle output path')
    result = list(iad_tokens)
    result[result.index('--output')+1] = str(path)
    result.append('--no-x')
    changed = parse_options(result)
    semantic = lambda options: {k:v for k,v in options.items() if k not in {'--output','--no-x'}}
    if semantic(original) != semantic(changed):
        raise ValueError('DFT0 scientific recipe changed')
    return result
