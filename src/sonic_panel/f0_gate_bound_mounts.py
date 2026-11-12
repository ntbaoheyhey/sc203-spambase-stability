"""Bound original F0 infrastructure reads; no numerical or gate implementation."""
from contextlib import contextmanager
import hashlib
from pathlib import Path
import re


class OriginalGateMounts:
    NAMES = frozenset({'baseline-original-metadata.bin', 'baseline-members.json',
                       'f0-gate-evidence.bin', 'f0-members.json'})

    def __init__(self, input_root, wheel_ref, evidence_ref):
        self.input_root = Path(input_root)
        if not self.input_root.is_absolute() or self.input_root.is_symlink():
            raise ValueError('Absolute real mount root required')
        for ref in (wheel_ref, evidence_ref):
            if not re.fullmatch(r'[A-Za-z0-9_-]+/[A-Za-z0-9_-]+', ref):
                raise ValueError('Invalid original dataset reference')
        self.wheel_ref, self.evidence_ref = wheel_ref, evidence_ref

    def _file(self, ref, name):
        if Path(name).name != name or name in ('', '.', '..'):
            raise ValueError('Unsafe original file name')
        target = self.input_root / 'datasets' / ref / name
        current = self.input_root
        for part in target.relative_to(self.input_root).parts:
            current /= part
            if current.is_symlink():
                raise ValueError('Symlink in original dataset path')
        if not target.is_file() or not target.resolve().is_relative_to(self.input_root.resolve()):
            raise ValueError('Missing original dataset file')
        return target

    def wheel_candidates(self, pattern):
        if pattern != 'offline-wheels.bin':
            raise ValueError('Unexpected bootstrap lookup')
        # The unchanged bootstrap verifies archive size, SHA256 and every member.
        return iter([self._file(self.wheel_ref, pattern)])

    def unique_pin(self, root, name, pin):
        if Path(root) != self.input_root or name not in self.NAMES:
            raise ValueError('Unbound original metadata lookup')
        path = self._file(self.evidence_ref, name)
        if 'bytes' in pin and path.stat().st_size != pin['bytes']:
            raise ValueError('Changed original metadata size')
        if hashlib.sha256(path.read_bytes()).hexdigest() != pin['sha256']:
            raise ValueError('Changed original metadata hash')
        return path

    @contextmanager
    def installed(self, bootstrap, train_owner):
        """Keep original source bytes; restore delegated APIs even on failure."""
        old_path, old_pin = bootstrap.Path, train_owner.unique_pin
        owner = self

        class WheelRoot:
            def rglob(self, pattern):
                return owner.wheel_candidates(pattern)

        bootstrap.Path = lambda value: WheelRoot() if Path(value) == self.input_root else old_path(value)
        train_owner.unique_pin = self.unique_pin
        try:
            yield
        finally:
            bootstrap.Path, train_owner.unique_pin = old_path, old_pin
