"""Extract a gated train partition from verified original and newly staged shards.

No network, models, metrics, resampling, or PCM quantization. The caller must
stage new whole shards separately; an absent original mount never becomes a
download. A new output directory preserves partial evidence on any failure.
"""
import io
import json
from pathlib import Path
import re

from sonic_panel.fgd_contracts import (
    decoded_audio_digest, first_seen_receipt, pinned_json, sha256_file,
    verify_stored_shard,
)
from sonic_panel.fgd_train_shards import gated_partition
from sonic_panel.fgd_audio_channels import canonical_audio


def write_new(path, value):
    with Path(path).open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write('\n')


def check_metadata(item, row):
    meta = json.loads(item['meta']) if isinstance(item['meta'], str) else item['meta']
    if (meta['split'] != 'train' or row['official_split'] != 'train'
        or row['role'] != 'fgd-train' or str(item['id']) != row['id']
        or str(meta['source_id']) != row['source_id']
        or meta['prompt'] != row['prompt']
        or meta['degradations_specifics'] != row['specifics']
        or '+'.join(sorted(meta['degradations'])) != row['group']
        or meta.get('genre_group', 'unknown') != row['genre']
        or meta['clip_start'] != row['clip_start'] or meta['clip_end'] != row['clip_end']
        or bool(meta.get('hidden_clipping', [False])[0]) != row['hidden_clipping']
        or item['input_sr'] != row['input_sr'] or item['gt_sr'] != row['gt_sr']
        or item['input_sr'] != 44100 or item['gt_sr'] != 44100):
        raise ValueError('Stored row differs from frozen train metadata')


def verified_shards(spec, mount_roots, new_paths):
    # The branch guard precedes reading mounts, new shards, or any audio.
    if Path('STOP').exists():
        raise RuntimeError('Root STOP')
    resolved = gated_partition(spec, mount_roots)
    expected = pinned_json(spec['expected_lfs'])
    if spec['dataset_revision'] != expected['dataset_revision']:
        raise ValueError('Extraction revision differs from frozen shard identity')
    pins = {pin['path']: pin for pin in expected['files']}
    if set(new_paths) != set(resolved['new_shards']):
        raise ValueError('Staged new shards differ from their unique owners')
    shards = dict(resolved['reused'])
    for name in resolved['new_shards']:
        path = Path(new_paths[name])
        if any(parent.is_symlink() for parent in [path, *path.parents]) or not path.is_file():
            raise ValueError('New stored shard must be a regular file without symlinks')
        checked = verify_stored_shard(path, pins[name])
        shards[name] = dict(path=str(path), **checked,
            method='VERIFIED_SEPARATELY_STAGED_NEW_SHARD', copied=False)
    paths = [Path(item['path']).resolve() for item in shards.values()]
    if len(paths) != len(set(paths)):
        raise ValueError('Different stored-shard owners alias one file')
    if set(shards) != set(resolved['partition']['stored_shards']):
        raise ValueError('Missing stored-shard support')
    rows = resolved['rows']
    if (len({row['id'] for row in rows}) != len(rows)
        or any(not re.fullmatch('[A-Za-z0-9_-]+', row['id']) for row in rows)):
        raise ValueError('Unsafe or duplicated sample identifier')
    return resolved, pins, shards


def extract_partition(spec, mount_roots, new_paths, output):
    resolved, pins, shards = verified_shards(spec, mount_roots, new_paths)
    if Path('STOP').exists():
        raise RuntimeError('Root STOP')
    import numpy as np
    import pyarrow.parquet as pq
    import soundfile as sf

    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    write_new(output/'intent.json', dict(status='TRAIN_PARTITION_EXTRACTION_INTENT',
        partition=resolved['partition']['index'], spec=spec, shards=shards,
        audio_downloads=0, model_calls=0, metric_calls=0))
    completed, receipts, clean_by_source = [], {}, {}
    try:
        for name, staged in sorted(shards.items()):
            if Path('STOP').exists():
                raise RuntimeError('Root STOP')
            # Recheck at use; original files remain in their read-only mount.
            verify_stored_shard(staged['path'], pins[name])
            shard_receipt = output/('shard-'+Path(name).stem+'.json')
            transfer = dict(staged, shard=name, dataset_revision=spec['dataset_revision'],
                expected_manifest_sha256=spec['expected_lfs']['sha256'],
                expected_size=pins[name]['size'], expected_sha256=pins[name]['expected_sha256'])
            write_new(shard_receipt, transfer)
            receipts[name] = dict(path=str(shard_receipt), sha256=sha256_file(shard_receipt))
            table = pq.read_table(staged['path'], columns=[
                'id', 'meta', 'input_sr', 'gt_sr', 'input_flac', 'gt_flac'], use_threads=False)
            metadata = table.select(['id', 'meta']).to_pylist()
            if len(metadata) != pins[name]['stored_shard_official_rows']['train']:
                raise ValueError('Stored shard row count differs from metadata audit')
            for item in metadata:
                meta = json.loads(item['meta']) if isinstance(item['meta'], str) else item['meta']
                if meta['split'] != 'train':
                    raise ValueError('Stored shard contains non-train audio')
            for row in [row for row in resolved['rows'] if row['shard'] == name]:
                if Path('STOP').exists():
                    raise RuntimeError('Root STOP')
                if not isinstance(row['ordinal'], int) or not 0 <= row['ordinal'] < len(metadata):
                    raise ValueError('Stored row ordinal out of range')
                item = table.slice(row['ordinal'], 1).to_pylist()[0]
                check_metadata(item, row)
                folder = output/row['id']
                folder.mkdir(exist_ok=False)
                record = dict(id=row['id'], source_id=row['source_id'], role='fgd-train',
                    official_split='train', prompt=row['prompt'],
                    metadata_row_sha256=row['metadata_row_sha256'],
                    manifest_sha256=spec['manifest']['sha256'],
                    stored_shard_receipt=receipts[name])
                for column, branch in [('input_flac', 'X'), ('gt_flac', 'C')]:
                    cell = item[column]
                    body = cell['bytes'] if isinstance(cell, dict) else cell
                    if not isinstance(body, bytes):
                        raise ValueError('Original FLAC bytes required')
                    wave, rate = sf.read(io.BytesIO(body), dtype='float32', always_2d=True)
                    canonical, native_info = canonical_audio(wave, rate)
                    decoded = decoded_audio_digest(canonical, rate)
                    if branch == 'C':
                        previous = clean_by_source.setdefault(row['source_id'], decoded)
                        if previous != decoded:
                            raise ValueError('Clean target differs across source variants')
                    audio = folder/(branch+'.flac')
                    with audio.open('xb') as stream:
                        stream.write(body)
                    first = folder/('first-seen-'+branch+'.json')
                    first_value = dict(id=row['id'], source_id=row['source_id'],
                        role='fgd-train', official_split='train', branch=branch, decoded=decoded,
                        original_flac_sha256=sha256_file(audio),
                        manifest_sha256=spec['manifest']['sha256'],
                        stored_shard_receipt_sha256=receipts[name]['sha256'])
                    # Existing stereo receipt schema/digest remains unchanged.
                    if wave.shape[1] == 1:
                        first_value['native_audio'] = native_info
                    first_seen_receipt(first, first_value)
                    record[branch] = dict(path=str(audio), sha256=sha256_file(audio))
                    record['first_seen_'+branch] = dict(path=str(first), sha256=sha256_file(first))
                write_new(folder/'receipt.json', record)
                completed.append(record)
            del table
        if {row['id'] for row in completed} != {row['id'] for row in resolved['rows']}:
            raise ValueError('Extraction omitted frozen source support')
        result = dict(status='VERIFIED_TRAIN_PARTITION_AUDIO_PENDING_EC', rows=completed,
            sources=len(clean_by_source), samples=len(completed),
            manifest_sha256=spec['manifest']['sha256'], expected_lfs_sha256=spec['expected_lfs']['sha256'],
            partition=resolved['partition']['index'], transfers=receipts,
            audio_downloads=0, model_calls=0, metric_calls=0, test_or_validation_audio=False)
        write_new(output/'result.json', result)
        return result
    except BaseException as exc:
        write_new(output/'failure.json', dict(status='PARKED_EXTRACTION_PRESERVE_EVIDENCE',
            error_type=type(exc).__name__, samples_completed=len(completed),
            audio_downloads=0, model_calls=0, metric_calls=0))
        raise
