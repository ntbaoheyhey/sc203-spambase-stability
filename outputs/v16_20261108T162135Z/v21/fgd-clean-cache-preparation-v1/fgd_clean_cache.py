"""Build one frozen clean latent per source from original verified train audio.

The injected encoder is the only model entry: an immutable remote launcher must
bind its frozen Oobleck mode implementation, device/runtime and quota separately.
No downloader, training, metric, or implicit resume exists in this module.
"""
from collections import Counter, defaultdict
import json
from pathlib import Path
import re

import numpy as np
from sonic_panel.fgd_contracts import (
    decoded_audio_digest, pinned_json, require_codec_branch, sha256_file,
)


def write_new(path, value):
    with Path(path).open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write('\n')


def mounted_pin(pin, logical_root, mount):
    path = Path(pin['path'])
    relative = path.relative_to(logical_root)
    if '..' in relative.parts:
        raise ValueError('Unsafe original audio receipt path')
    target = Path(mount)
    for component in relative.parts:
        target = target/component
        if target.is_symlink():
            raise ValueError('Symlink in original audio path')
    if not target.resolve().is_relative_to(Path(mount).resolve()):
        raise ValueError('Original audio path escapes its mount')
    if sha256_file(target) != pin['sha256']:
        raise ValueError('Original train audio or receipt changed')
    return dict(path=str(target), sha256=pin['sha256'])


def verify_inputs(spec):
    if Path('STOP').exists():
        raise RuntimeError('Root STOP')
    require_codec_branch(spec['phase_r_audit'], spec['phase_r_analysis'])
    manifest, audio, lfs = [pinned_json(spec[key]) for key in ('manifest','audio_result','expected_lfs')]
    if (manifest['role'] != 'fgd-train' or manifest['sources'] != 570
        or audio['status'] != 'VERIFIED_TRAIN_PARTITION_AUDIO_PENDING_EC'
        or audio['manifest_sha256'] != spec['manifest']['sha256']
        or audio['expected_lfs_sha256'] != spec['expected_lfs']['sha256']
        or audio['test_or_validation_audio'] is not False
        or manifest['dataset_revision'] != lfs['dataset_revision']):
        raise ValueError('Frozen train partition provenance differs')
    all_counts = Counter(row['source_id'] for row in manifest['rows'])
    if (len(all_counts) != 570 or set(all_counts.values()) != {7}
        or len({row['id'] for row in manifest['rows']}) != 3990
        or any(row['official_split'] != 'train' or row['role'] != 'fgd-train' for row in manifest['rows'])):
        raise ValueError('Full frozen train manifest must retain 570 seven-variant sources')
    expected = {row['id']:row for row in manifest['rows'] if row['source_id'] in spec['source_ids']}
    rows = {row['id']:row for row in audio['rows']}
    counts = Counter(row['source_id'] for row in audio['rows'])
    if (not counts or set(counts.values()) != {7} or set(counts) != set(spec['source_ids'])
        or len(spec['source_ids']) != len(counts) or set(rows) != set(expected)
        or len(rows) != len(audio['rows']) or len(rows) != audio['samples']
        or len(counts) != audio['sources']):
        raise ValueError('Whole source support and unique clean-latent ownership required')
    # Model identity is checked before even an injected encoder is called.
    for key in ('vae_config','vae_weights'):
        if sha256_file(spec[key]['path']) != spec[key]['sha256']:
            raise ValueError('Frozen Oobleck asset changed')
    mounted, clean = [], {}
    shards = {item['path']:item for item in lfs['files']}
    for sample, row in sorted(rows.items()):
        meta = expected[sample]
        if (row['source_id'] != meta['source_id'] or row['official_split'] != 'train'
            or row['role'] != 'fgd-train' or row['metadata_row_sha256'] != meta['metadata_row_sha256']
            or row['prompt'] != meta['prompt'] or not re.fullmatch('[A-Za-z0-9_-]+',row['source_id'])):
            raise ValueError('Train cache source or metadata changed')
        new = dict(row)
        for key in ('X','C','first_seen_X','first_seen_C','stored_shard_receipt'):
            new[key] = mounted_pin(row[key],spec['audio_logical_root'],spec['audio_mount'])
        shard = pinned_json(new['stored_shard_receipt'])
        expected_shard = shards[meta['shard']]
        if (shard['status'] != 'VERIFIED_LFS_BYTES' or shard['shard'] != meta['shard']
            or shard['expected_manifest_sha256'] != spec['expected_lfs']['sha256']
            or shard['dataset_revision'] != manifest['dataset_revision']
            or shard['sha256'] != expected_shard['expected_sha256']
            or shard['size'] != expected_shard['size']
            or not expected_shard['whole_shard_download_allowed']
            or set(expected_shard['stored_shard_official_rows']) != {'train'}):
            raise ValueError('Train stored-shard receipt changed')
        for branch in ('X','C'):
            first = pinned_json(new['first_seen_'+branch])
            if (first['id'] != sample or first['source_id'] != row['source_id']
                or first['role'] != 'fgd-train' or first['official_split'] != 'train'
                or first['branch'] != branch or first['original_flac_sha256'] != new[branch]['sha256']
                or first['manifest_sha256'] != spec['manifest']['sha256']
                or first['stored_shard_receipt_sha256'] != new['stored_shard_receipt']['sha256']):
                raise ValueError('First-seen receipt belongs to different train audio')
            if branch == 'C':
                prior = clean.setdefault(row['source_id'],first['decoded'])
                if prior != first['decoded']:
                    raise ValueError('Clean target identity differs across source variants')
        mounted.append(new)
    return mounted


def build_clean_cache(spec, encode_mode, output):
    """The callback consumes float32 (1,2,1323000), returns (1,64,645)."""
    rows = verify_inputs(spec)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    write_new(output/'intent.json',dict(spec=spec,status='FROZEN_EC_PARTITION_INTENT',
        metric_calls=0,training_steps=0,audio_downloads=0,source_count=len(spec['source_ids'])))
    completed, ec_by_source = [], {}
    try:
        import soundfile as sf
        groups = defaultdict(list)
        for row in rows:
            groups[row['source_id']].append(row)
        for source, group in sorted(groups.items()):
            if Path('STOP').exists():
                raise RuntimeError('Root STOP')
            row = group[0]
            if sha256_file(row['C']['path']) != row['C']['sha256']:
                raise ValueError('Clean target changed before encoding')
            wave, rate = sf.read(row['C']['path'],dtype='float32',always_2d=True)
            first = pinned_json(row['first_seen_C'])
            if wave.shape != (1323000,2) or decoded_audio_digest(wave,rate) != first['decoded']:
                raise ValueError('Clean decoded audio differs from first-seen identity')
            latent = np.asarray(encode_mode(np.ascontiguousarray(wave.T[None])))
            if latent.shape != (1,64,645) or latent.dtype != np.float32 or not np.isfinite(latent).all():
                raise ValueError('Frozen encode.mode must return finite float32 (1,64,645)')
            folder = output/source
            folder.mkdir(exist_ok=False)
            path = folder/'EC.npy'
            with path.open('xb') as stream:
                np.save(stream,latent,allow_pickle=False)
            receipt = dict(source_id=source,EC=dict(path=str(path),sha256=sha256_file(path)),
                C=row['C'],first_seen_C=row['first_seen_C'],vae_weights=spec['vae_weights'],
                vae_config=spec['vae_config'],dtype='float32',shape=[1,64,645],
                encoding='frozen Oobleck encode.mode on original decoded C',
                model_calls=1,metric_calls=0,training_steps=0)
            write_new(folder/'receipt.json',receipt)
            ec_by_source[source] = receipt
            for original in group:
                completed.append(dict(original,EC=receipt['EC'],
                    clean_latent_receipt=dict(path=str(folder/'receipt.json'),sha256=sha256_file(folder/'receipt.json'))))
        result = dict(status='VERIFIED_TRAIN_PARTITION_AUDIO_AND_EC',rows=completed,
            sources=len(ec_by_source),samples=len(completed),manifest_sha256=spec['manifest']['sha256'],
            audio_result=spec['audio_result'],model_calls=len(ec_by_source),metric_calls=0,
            training_steps=0,audio_downloads=0,official_split='train',role='fgd-train',
            scientific_gate_opened=False,full_train_cache=False)
        write_new(output/'result.json',result)
        return result
    except BaseException as exc:
        write_new(output/'failure.json',dict(status='PARKED_CLEAN_CACHE_PRESERVE_EVIDENCE',
            error_type=type(exc).__name__,completed_sources=len(ec_by_source),
            metric_calls=0,training_steps=0,audio_downloads=0))
        raise
