"""Exact pre-clamp float64 storage; no transform, score, or gate override."""
import gzip
import hashlib
import io
import math
import os
import shutil
from pathlib import Path

import numpy as np

from common import artifact, now, read, sha, stop
from b1_frozen_test import atomic_json


def raw_array_bytes(wave):
    array = np.asarray(wave)
    if array.dtype != np.dtype('float64') or array.ndim != 2 or array.shape[1] != 2:
        raise ValueError('Native float64 stereo array required; no precision conversion')
    if not np.isfinite(array).all():
        raise ValueError('Nonfinite float input')
    buffer = io.BytesIO()
    np.save(buffer, array, allow_pickle=False)
    return buffer.getvalue()


def decode_verified(path, receipt):
    path = Path(path)
    if artifact(path) != receipt['archive']:
        raise RuntimeError('Compressed archive hash changed')
    with gzip.open(path, 'rb') as stream:
        raw = stream.read(receipt['uncompressed_bytes'] + 1)
        if len(raw) != receipt['uncompressed_bytes'] or stream.read(1):
            raise RuntimeError('Unexpected decompressed length')
    if hashlib.sha256(raw).hexdigest() != receipt['uncompressed_sha256']:
        raise RuntimeError('Decompressed float bytes changed')
    array = np.load(io.BytesIO(raw), allow_pickle=False)
    if list(array.shape) != receipt['shape'] or array.dtype.str != receipt['dtype']:
        raise RuntimeError('Decompressed array schema changed')
    if not np.isfinite(array).all() or artifact(path) != receipt['archive']:
        raise RuntimeError('Nonfinite array or archive changed during read')
    return array


def write_archive(directory, wave, *, headroom_bytes=15*2**30):
    """Exclusive creation. No output eviction and no ambiguous-intent retry.

    Compression is lossless gzip over the exact NumPy serialization. A bounded
    in-memory copy costs ~21 MB for a registered clip and avoids raw disk staging.
    The check reserves the deflate worst-case bound, not an assumed saving.
    """
    stop()
    directory = Path(directory)
    if isinstance(headroom_bytes, bool) or not isinstance(headroom_bytes, int) or headroom_bytes < 0:
        raise ValueError('Nonnegative integer headroom required')
    raw = raw_array_bytes(wave)
    raw_sha = hashlib.sha256(raw).hexdigest()
    spec = dict(uncompressed_sha256=raw_sha, uncompressed_bytes=len(raw),
        shape=list(wave.shape), dtype=wave.dtype.str, codec='gzip', compression_level=6,
        gzip_mtime=0, numpy=np.__version__, implementation=artifact(__file__))
    result_path = directory/'result.json'; archive = directory/'float.npy.gz'
    if result_path.exists():
        saved = read(result_path)
        if saved['specification'] != spec:
            raise RuntimeError('Requested float archive identity changed')
        decode_verified(archive, saved)
        return saved, False
    # Reserve enough for a valid incompressible gzip member, JSON and header.
    # Existing callers own their run mutex; mkdir is the exclusive writer claim.
    parent = directory.parent
    if not parent.is_dir(): raise ValueError('Create the parent outside the archive transaction')
    bound = len(raw) + math.ceil(len(raw)/16383)*5 + 65536
    if shutil.disk_usage(parent).free < bound + headroom_bytes:
        raise RuntimeError('Insufficient disk space; no archive transaction created')
    directory.mkdir()
    atomic_json(directory/'intent.json',dict(utc=now(),specification=spec,
        reserved_upper_bytes=bound,retained_headroom_bytes=headroom_bytes))
    pending = directory/'.float.npy.gz.pending'
    with pending.open('xb') as file:
        with gzip.GzipFile(fileobj=file,filename='',mode='wb',compresslevel=6,mtime=0) as stream:
            stream.write(raw)
        file.flush();os.fsync(file.fileno())
    if pending.stat().st_size > bound:
        raise RuntimeError('Compressed file exceeded conservative allocation bound')
    with gzip.open(pending,'rb') as stream:
        restored = stream.read(len(raw)+1)
    if restored != raw:
        raise RuntimeError('Lossless verification failed; retain pending bytes')
    stop()
    os.link(pending,archive)
    fd=os.open(directory,os.O_RDONLY)
    try: os.fsync(fd)
    finally: os.close(fd)
    receipt=dict(utc=now(),specification=spec,archive=artifact(archive),
        uncompressed_sha256=raw_sha,uncompressed_bytes=len(raw),
        compressed_bytes=archive.stat().st_size,shape=spec['shape'],dtype=spec['dtype'],
        no_precision_loss=True,preclamp_values_retained=True)
    atomic_json(result_path,receipt)
    # This is only the transaction's redundant hardlink, never an input file.
    pending.unlink()
    return receipt, True
