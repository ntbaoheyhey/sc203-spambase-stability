"""Immutable run directories with honest wall-clock and source provenance."""
from contextlib import contextmanager
from datetime import datetime, timezone
from importlib.metadata import PackageNotFoundError, version
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import time


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def git(*args):
    return subprocess.check_output(['git', *args], text=True).strip()


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + '\n')


@contextmanager
def run_directory(path, command, seed=None, kind='software', packages=()):
    """Never resume/overwrite an experiment; exceptions leave a failed run record."""
    path = Path(path)
    if path.is_absolute() or '..' in path.parts:
        raise ValueError('Run path must be project-relative')
    path.mkdir(parents=True, exist_ok=False)
    start = time.perf_counter()
    versions = {'python': platform.python_version()}
    for package in packages:
        try:
            versions[package] = version(package)
        except PackageNotFoundError:
            versions[package] = None
    record = {'commit': git('rev-parse', 'HEAD'), 'seed': seed,
              'command': command, 'kind': kind, 'status': 'running',
              'started_utc': datetime.now(timezone.utc).isoformat(),
              'hardware': {'platform': platform.platform(), 'machine': platform.machine()},
              'versions': versions, 'working_tree_dirty': bool(git('status', '--porcelain')),
              'paths': [str(path)], 'elapsed_seconds': None}
    write_json(path / 'run.json', record)
    try:
        yield record
    except BaseException as exc:
        record.update(status='failed', error=f'{type(exc).__name__}: {exc}')
        raise
    else:
        record['status'] = 'completed'
    finally:
        record['ended_utc'] = datetime.now(timezone.utc).isoformat()
        record['elapsed_seconds'] = time.perf_counter() - start
        write_json(path / 'run.json', record)
