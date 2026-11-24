"""Resolve a hash-pinned result at its explicit original notebook owner."""
from pathlib import Path, PurePosixPath
import re

def owner_result_pin(input_root, owner_ref, logical_name, pin):
    from sonic_panel.fgd_contracts import sha256_file
    if not re.fullmatch(r'[A-Za-z0-9_-]+/[A-Za-z0-9_-]+', owner_ref):
        raise ValueError('Invalid bound original notebook owner')
    logical = PurePosixPath(logical_name)
    if logical.is_absolute() or '..' in logical.parts or str(logical) != logical_name:
        raise ValueError('Unsafe owner result path')
    root = Path(input_root)
    target = root/'notebooks'/owner_ref/logical_name
    current = root
    for part in target.relative_to(root).parts:
        current = current/part
        if current.is_symlink():
            raise ValueError('Symlink in bound original notebook path')
    if (not target.is_file() or not target.resolve().is_relative_to(root.resolve())
            or ('bytes' in pin and target.stat().st_size != pin['bytes'])
            or sha256_file(target) != pin['sha256']):
        raise ValueError('Missing or changed bound original notebook result: '+logical_name)
    return target
