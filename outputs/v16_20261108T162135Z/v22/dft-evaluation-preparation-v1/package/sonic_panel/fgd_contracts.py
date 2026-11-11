"""Fail-closed provenance and branch checks for prospective FGD execution."""
from pathlib import Path
import hashlib
import json

import numpy as np


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def pinned_json(pin):
    if not pin or sha256_file(pin['path']) != pin['sha256']:
        raise ValueError('Missing or changed prerequisite receipt')
    return json.loads(Path(pin['path']).read_text())


def require_codec_branch(audit_pin, analysis_pin):
    audit, analysis = pinned_json(audit_pin), pinned_json(analysis_pin)
    if (audit['status'] != 'PASS' or audit['sources'] < 40
        or audit['duplicate_source_shards'] or audit['duplicate_record_keys']
        or audit['missing_records'] or audit['fresh_test_samples']
        or audit['r7_hash_mismatches'] or audit['duplicate_new_metric_requests']
        or audit['pending_metric_intents']):
        raise ValueError('Phase R completeness/integrity audit does not permit training')
    if (analysis['status'] != 'COMPLETE'
        or analysis['scientific_label'] != 'TRAIN_ONLY_EXPLORATORY_CAUSAL_ABLATION'
        or analysis['decision_branch'] != 'CODEC_G2_ALLOWED'
        or analysis['g2_allowed'] is not True or analysis['extension_required'] is not False
        or analysis['measurement_check']['requires_diagnosis'] is not False):
        raise ValueError('Phase R scientific branch remains closed')
    sources = analysis['sources']
    if len(sources) != audit['sources'] or len(set(sources)) != len(sources):
        raise ValueError('Phase R support mismatch')
    if audit['manifest_sha256'] != analysis['manifest_sha256']:
        raise ValueError('Phase R manifest mismatch')
    expected = {(p['path'], p['sha256']) for p in audit['evidence']}
    observed = {(p['path'], p['sha256']) for p in analysis['evidence']}
    if not expected or expected != observed:
        raise ValueError('Analysis did not use exactly the audited evidence')
    for path, digest in expected:
        if sha256_file(path) != digest:
            raise ValueError('Phase R sealed evidence changed')
    return analysis['decision_branch']


def verify_stored_shard(path, pin):
    if not pin.get('whole_shard_download_allowed') or set(pin['stored_shard_official_rows']) != {'train'}:
        raise ValueError('Stored shard is not verified train-only metadata')
    if Path(path).stat().st_size != pin['size'] or sha256_file(path) != pin['expected_sha256']:
        raise ValueError('Stored shard size/SHA256 differs from committed HF LFS identity')
    return dict(size=pin['size'], sha256=pin['expected_sha256'], status='VERIFIED_LFS_BYTES')


def decoded_audio_digest(audio, sample_rate):
    audio = np.asarray(audio)
    if sample_rate != 44100 or audio.ndim != 2 or audio.shape[1] != 2 or not np.isfinite(audio).all():
        raise ValueError('Expected finite stereo 44.1kHz decoded audio')
    canonical = np.ascontiguousarray(audio, dtype='<f4')
    header = json.dumps(dict(dtype='float32-little-endian', shape=list(canonical.shape),
                             sample_rate=sample_rate), sort_keys=True, separators=(',', ':')).encode()
    digest = hashlib.sha256(header + b'\n' + canonical.tobytes()).hexdigest()
    return dict(sha256=digest, sample_rate=sample_rate, frames=canonical.shape[0],
                channels=2, dtype='float32-little-endian', includes_shape_and_rate=True)


def first_seen_receipt(path, receipt):
    """Never overwrite the first decoded identity; reuse must compare exactly."""
    path = Path(path)
    data = json.dumps(receipt, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n'
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open('x') as stream:
            stream.write(data)
    except FileExistsError:
        if path.read_text() != data:
            raise ValueError('Decoded audio reuse differs from first-seen receipt')
    return sha256_file(path)
