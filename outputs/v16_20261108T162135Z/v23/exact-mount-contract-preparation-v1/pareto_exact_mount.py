"""Exact original notebook metadata binding, without directory traversal."""
import hashlib
from pathlib import Path
import re
import stat


def exact_report(input_root, owner_ref, report_directory, expected_sha256, *, max_bytes=25_000_000):
    if not isinstance(owner_ref, str) or not re.fullmatch(r'[A-Za-z0-9_-]+/[A-Za-z0-9_-]+', owner_ref):
        raise ValueError('Invalid original notebook identity')
    if report_directory not in ('blend-parallel-render', 'fgd-f0-rendered', 'dft-f0-rendered'):
        raise ValueError('Unexpected original report directory')
    if not isinstance(expected_sha256, str) or not re.fullmatch(r'[a-f0-9]{64}', expected_sha256):
        raise ValueError('Invalid original report SHA256')
    if not isinstance(max_bytes, int) or isinstance(max_bytes, bool) or max_bytes <= 0:
        raise ValueError('Invalid metadata size bound')
    base = Path(input_root)
    result = base/'notebooks'/owner_ref/report_directory/'result.json'
    current = base
    if current.is_symlink():
        raise ValueError('Symlink in mounted input root')
    for part in result.relative_to(base).parts:
        current /= part
        if current.is_symlink():
            raise ValueError('Symlink in original notebook path')
    try:
        metadata = result.stat()
        if not stat.S_ISREG(metadata.st_mode) or not 0 < metadata.st_size <= max_bytes:
            raise ValueError('Original report size or file type differs')
        with result.open('rb') as stream:
            raw = stream.read(max_bytes + 1)
    except OSError as exc:
        raise ValueError('Original report unavailable') from exc
    if len(raw) != metadata.st_size or hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise ValueError('Original report hash or size differs')
    return result
