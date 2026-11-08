"""Exact float32 representation of dyadic PCM16 comparators, never quantization.

Only arrays whose float64 bits survive float32 and back are accepted. This
does not change the waveform used for export or scoring. The original NumPy
float64 serialization and every original bit are verified on decompression.
"""
import gzip
import hashlib
import io
import math
import os
import shutil
from pathlib import Path
import numpy as np
from common import artifact, now, read, stop
from b1_frozen_test import atomic_json
from lossless_float_archive import raw_array_bytes

DYADIC_BRANCHES=frozenset(('blend_0p5','vrg_residual_0p25','vrg_residual_1'))


def decode_dyadic(path,receipt):
    path=Path(path)
    if artifact(path)!=receipt['archive']:
        raise RuntimeError('Dyadic archive hash changed')
    with gzip.open(path,'rb') as stream:
        packed=stream.read(receipt['encoded_bytes']+1)
        if len(packed)!=receipt['encoded_bytes'] or stream.read(1):
            raise RuntimeError('Unexpected dyadic payload length')
    if hashlib.sha256(packed).hexdigest()!=receipt['encoded_sha256']:
        raise RuntimeError('Dyadic encoded bytes changed')
    encoded=np.load(io.BytesIO(packed),allow_pickle=False)
    if encoded.dtype!=np.dtype('float32') or list(encoded.shape)!=receipt['shape']:
        raise RuntimeError('Dyadic storage schema changed')
    wave=encoded.astype(np.float64)
    raw=raw_array_bytes(wave)
    if len(raw)!=receipt['uncompressed_bytes'] or hashlib.sha256(raw).hexdigest()!=receipt['uncompressed_sha256']:
        raise RuntimeError('Original float64 serialization not recovered exactly')
    if artifact(path)!=receipt['archive']:
        raise RuntimeError('Archive changed during verification')
    return wave


def write_dyadic(directory,wave,*,branch,headroom_bytes=15*2**30):
    stop()
    if branch not in DYADIC_BRANCHES:
        raise ValueError('Only the three fixed dyadic comparators are eligible')
    if isinstance(headroom_bytes,bool) or not isinstance(headroom_bytes,int) or headroom_bytes<0:
        raise ValueError('Nonnegative integer headroom required')
    raw=raw_array_bytes(wave)
    with np.errstate(over='ignore',under='ignore'):
        encoded=wave.astype(np.float32)
    if encoded.astype(np.float64).tobytes()!=np.asarray(wave).tobytes():
        raise ValueError('Not bit-exact in float32; no lossy conversion permitted')
    buffer=io.BytesIO();np.save(buffer,encoded,allow_pickle=False);packed=buffer.getvalue()
    spec=dict(branch=branch,uncompressed_sha256=hashlib.sha256(raw).hexdigest(),
        uncompressed_bytes=len(raw),shape=list(wave.shape),dtype=wave.dtype.str,
        encoded_sha256=hashlib.sha256(packed).hexdigest(),encoded_bytes=len(packed),
        encoded_dtype=encoded.dtype.str,codec='gzip_float32_exact',compression_level=6,
        gzip_mtime=0,numpy=np.__version__,implementation=artifact(__file__))
    directory=Path(directory);result=directory/'result.json';archive=directory/'float.npy.gz'
    if result.exists():
        saved=read(result)
        if saved['specification']!=spec:raise RuntimeError('Dyadic archive identity changed')
        decode_dyadic(archive,saved)
        return saved,False
    if not directory.parent.is_dir():raise ValueError('Parent required')
    bound=len(packed)+math.ceil(len(packed)/16383)*5+65536
    if shutil.disk_usage(directory.parent).free<headroom_bytes+bound:
        raise RuntimeError('Insufficient storage; no dyadic transaction created')
    directory.mkdir()
    atomic_json(directory/'intent.json',dict(utc=now(),specification=spec,
        reserved_upper_bytes=bound,retained_headroom_bytes=headroom_bytes))
    pending=directory/'.float.npy.gz.pending'
    with pending.open('xb') as file:
        with gzip.GzipFile(fileobj=file,filename='',mode='wb',compresslevel=6,mtime=0) as stream:
            stream.write(packed)
        file.flush();os.fsync(file.fileno())
    if pending.stat().st_size>bound:raise RuntimeError('Dyadic bound exceeded')
    with gzip.open(pending,'rb') as stream:
        if stream.read(len(packed)+1)!=packed:raise RuntimeError('Dyadic lossless verification failed')
    stop();os.link(pending,archive)
    fd=os.open(directory,os.O_RDONLY)
    try:os.fsync(fd)
    finally:os.close(fd)
    saved=dict(utc=now(),specification=spec,archive=artifact(archive),
        **{k:spec[k] for k in ('uncompressed_sha256','uncompressed_bytes','encoded_sha256','encoded_bytes','shape','dtype')},
        compressed_bytes=archive.stat().st_size,codec=spec['codec'],
        no_precision_loss=True,preclamp_values_retained=True)
    decode_dyadic(archive,saved)
    atomic_json(result,saved);pending.unlink()
    return saved,True
