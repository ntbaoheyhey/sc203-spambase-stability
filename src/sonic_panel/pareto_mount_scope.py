"""Bind metadata lookup to its original private notebook, without audio I/O."""
import hashlib
from pathlib import Path
import re


def scoped_render_root(input_root, owner_ref, report_directory, expected_sha256):
    """Return the original notebook root for the unchanged scorer's input_root.

    A planner may echo the same report bytes. Echoes do not own waveforms.
    Missing or changed original reports cannot fall back to such an echo.
    """
    if not isinstance(owner_ref, str) or not re.fullmatch(r'[A-Za-z0-9_-]+/[A-Za-z0-9_-]+', owner_ref):
        raise ValueError('Invalid original notebook identity')
    if report_directory not in ('blend-parallel-render', 'fgd-f0-rendered', 'dft-f0-rendered'):
        raise ValueError('Unexpected original report directory')
    if not isinstance(expected_sha256, str) or not re.fullmatch(r'[a-f0-9]{64}', expected_sha256):
        raise ValueError('Invalid original report SHA256')
    base = Path(input_root)
    root = base / 'notebooks' / owner_ref
    result = root / report_directory / 'result.json'
    current = base
    if current.is_symlink():
        raise ValueError('Symlink in mounted input root')
    for part in result.relative_to(base).parts:
        current /= part
        if current.is_symlink():
            raise ValueError('Symlink in original notebook path')
    if not result.is_file() or hashlib.sha256(result.read_bytes()).hexdigest() != expected_sha256:
        raise ValueError('Missing or changed original notebook report')
    matches = [p for p in root.rglob(report_directory + '/result.json')
               if p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest() == expected_sha256]
    if matches != [result]:
        raise ValueError('Ambiguous report inside the original notebook')
    return root
