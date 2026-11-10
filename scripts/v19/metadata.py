"""Portable v19 records and commit checks; standard library only."""
import json
from pathlib import Path
import subprocess
from common import artifact, portable_path


def committed(path):
    path = portable_path(path)
    raw = Path(path).read_bytes()
    if raw != subprocess.check_output(['git', 'show', 'HEAD:' + path]):
        raise RuntimeError('Uncommitted HEAD bytes: ' + path)
    if raw != subprocess.check_output(['git', 'show', ':' + path]):
        raise RuntimeError('Uncommitted index bytes: ' + path)
    return dict(**artifact(path), commit=subprocess.check_output(
        ['git', 'log', '-1', '--format=%H', '--', path], text=True).strip())


def fresh(path, value):
    with Path(path).open('x') as stream:
        stream.write(value if isinstance(value, str) else json.dumps(value, indent=2, allow_nan=False) + '\n')


def bare(pin):
    return {k: pin[k] for k in ('path', 'sha256')}
