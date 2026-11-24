"""Lossless float64 metadata transport; no model, metric, or statistical work."""
import base64
import hashlib
import json
from pathlib import Path
import struct
import zlib


def canonical_sha(embeddings):
    raw = json.dumps(embeddings, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
    return hashlib.sha256(raw).hexdigest()


def encode_chunks(embeddings, arms, n_sources):
    assert set(embeddings) == {'raw', 'aligned'}
    chunks = []
    for alignment in ['raw', 'aligned']:
        assert set(embeddings[alignment]) == set(arms)
        rows = [row for arm in arms for row in embeddings[alignment][arm]]
        assert all(len(embeddings[alignment][arm]) == n_sources for arm in arms)
        assert len(rows) == 3*n_sources and all(len(row) == 512 for row in rows)
        values = [v for row in rows for v in row]
        raw = struct.pack('<'+str(len(values))+'d', *values)
        assert list(struct.unpack('<'+str(len(values))+'d', raw)) == values
        chunks.append(dict(alignment=alignment, shape=[3, n_sources, 512],
            path='embedding-transport/whole-'+alignment+'.f64', bytes=len(raw),
            sha256=hashlib.sha256(raw).hexdigest(),
            payload=base64.b64encode(zlib.compress(raw, 9)).decode()))
    return chunks


def decode_embeddings(packed, expected_sha, input_root='/kaggle/input'):
    assert packed['encoding'] == 'float64-le-mounted-shards-lossless'
    shape = packed['shape']; arms = packed['arm_order']
    assert len(shape) == 4 and shape[0:2] == [2, 3] and shape[-1] == 512
    assert packed['alignment_order'] == ['raw', 'aligned'] and len(set(arms)) == 3
    assert [c['alignment'] for c in packed['chunks']] == ['raw', 'aligned']
    embeddings = {}
    for chunk in packed['chunks']:
        assert chunk['shape'] == shape[1:] and chunk['bytes'] == 3*shape[2]*512*8
        rel = Path(chunk['path']); assert not rel.is_absolute() and '..' not in rel.parts
        matches = [p for p in Path(input_root).rglob(rel.name)
                   if p.as_posix().endswith('/'+rel.as_posix())
                   and hashlib.sha256(p.read_bytes()).hexdigest() == chunk['sha256']]
        assert matches, 'Missing or corrupted exact float64 metadata shard'
        raw = matches[0].read_bytes(); assert len(raw) == chunk['bytes']
        values = struct.unpack('<'+str(3*shape[2]*512)+'d', raw)
        embeddings[chunk['alignment']] = {
            arm: [list(values[(j*shape[2]+i)*512:(j*shape[2]+i+1)*512])
                  for i in range(shape[2])] for j, arm in enumerate(arms)}
    assert canonical_sha(embeddings) == expected_sha
    return embeddings
