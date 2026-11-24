"""Verify reused F0 dev assets; never download, infer, train or score."""
from collections import Counter
import hashlib
import io
import json
from pathlib import Path
import re

import numpy as np

from sonic_panel.fgd_contracts import (
    decoded_audio_digest, pinned_json, sha256_file, verify_stored_shard,
)
from sonic_panel.fgd_f0_bindings import verify_f0_evaluation_bindings


FRAMES = 645 * 2048
ORIGINAL_FRAMES = 1323000


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(Path(path).read_text())


def contained(root, relative):
    relative = Path(relative)
    require(not relative.is_absolute() and '..' not in relative.parts, 'Unsafe mounted receipt path')
    path = Path(root) / relative
    require(path.resolve().is_relative_to(Path(root).resolve()), 'Mounted path escapes owner')
    return path


def locate(root, pattern, digest, owner_ref=None):
    if owner_ref is not None:
        require(isinstance(owner_ref, str) and
                re.fullmatch(r'[A-Za-z0-9_-]+/[A-Za-z0-9_-]+', owner_ref),
                'Invalid bound original notebook owner')
        root = Path(root)
        target = contained(root, 'notebooks/'+owner_ref+'/'+pattern)
        current = root
        for part in target.relative_to(root).parts:
            current = current/part
            require(not current.is_symlink(), 'Symlink in bound original notebook path')
        require(target.is_file() and sha256_file(target) == digest,
                'Missing or changed bound original notebook result')
        return target
    matches = [path for path in Path(root).rglob(pattern)
               if path.is_file() and sha256_file(path) == digest]
    require(len(matches) == 1, 'Exactly one original mounted result required')
    return matches[0]


def pin(path):
    return dict(path=str(path), sha256=sha256_file(path))


def owner_rows(result, status, manifest_hash):
    require(result['status'] == status and result['manifest_sha256'] == manifest_hash,
            'Mounted owner manifest/status mismatch')
    rows = {row['id']: row for row in result['rows']}
    counts = Counter(row['source_id'] for row in result['rows'])
    require(len(rows) == len(result['rows']) == result['samples']
            and len(counts) == result['sources'] and set(counts.values()) == {7},
            'Mounted owner lacks complete unique source support')
    require(all(row['role'] == 'fgd-dev' and row['official_split'] == 'train'
                for row in rows.values()), 'Mounted owner is not official train dev')
    return rows


def verify_f0_mounted_assets(spec, input_root, *, arm='FGD'):
    """All scientific/provenance guards precede access to mounted audio."""
    if arm == 'FGD':
        verified = verify_f0_evaluation_bindings(spec)
    elif arm == 'DFT':
        from sonic_panel.dft_f0 import verify_bindings
        verified = verify_bindings(spec)
    else:
        raise ValueError('Unknown F0 arm')
    return _verify_original_dev_assets(spec, input_root, verified)


def _verify_original_dev_assets(spec, input_root, verified):
    """Shared byte checks; callers establish immutable metadata bindings first.

    The independent CPU I/O profiler may use this without a trained model.
    Scientific renderers must enter through verify_f0_mounted_assets above.
    This helper has no model or metric interface.
    """
    require(all(spec.get(key) for key in ('audio_results', 'generated_results', 'lfs_manifest', 'dataset_revision')),
            'Missing original audio/latent bindings')
    lfs = pinned_json(spec['lfs_manifest'])
    manifest = pinned_json(spec['manifest'])
    require(lfs['dataset_revision'] == manifest['dataset_revision'] == spec['dataset_revision']
            and lfs['dataset'] == manifest['dataset'] == 'amaai-lab/SonicMasterDataset',
            'Dataset revision identity differs')
    shards = {row['path']: row for row in lfs['files']}
    require(len(shards) == len(lfs['files']), 'Duplicate LFS file identity')
    selected = {row['id']: row for row in spec['rows']}
    clean_refs = {row['source_id']: row for row in verified['clean_rows']}
    audio, generated, verified_shards = {}, {}, set()
    for owner in spec['audio_results']:
        result_path = locate(input_root, 'fgd-audio/result.json', owner['sha256'], owner.get('owner_ref'))
        result = read(result_path)
        records = owner_rows(result, 'COMPLETE_VERIFIED_TRAIN_AUDIO', spec['manifest']['sha256'])
        require(result['expected_lfs_sha256'] == spec['lfs_manifest']['sha256']
                and result['test_or_validation_audio'] is False, 'Audio provenance binding mismatch')
        subset = set(records) & set(selected)
        require(subset and not subset & set(audio), 'Missing or duplicate original audio owner')
        root = result_path.parent.parent
        for sample in sorted(subset):
            meta, record = selected[sample], records[sample]
            require(record['source_id'] == meta['source_id']
                    and record['metadata_row_sha256'] == meta['metadata_row_sha256']
                    and record['revision'] == spec['dataset_revision'], 'Audio source/metadata mismatch')
            folder = contained(result_path.parent, sample)
            require(read(folder/'receipt.json') == record, 'Audio row receipt differs from original result')
            stored = record['stored_shard_receipt']
            stored_path = contained(root, stored['path'])
            require(sha256_file(stored_path) == stored['sha256'], 'Stored shard receipt changed')
            transfer = read(stored_path)
            require(transfer['status'] == 'VERIFIED_LFS_BYTES' and transfer['shard'] == meta['shard']
                    and transfer['expected_manifest_sha256'] == spec['lfs_manifest']['sha256']
                    and transfer['dataset_revision'] == spec['dataset_revision']
                    and transfer in result['transfers'], 'Stored shard transfer provenance differs')
            expected = shards[meta['shard']]
            require(sample in expected['selected_row_ids'], 'Sample absent from pinned shard selection')
            shard = contained(root, transfer['stored_path'])
            key = (str(shard.resolve()), stored['sha256'])
            if key not in verified_shards:
                verify_stored_shard(shard, expected)
                verified_shards.add(key)
            assets = {}
            for branch in ('X', 'C'):
                digest = record['hashes'][branch]
                flac, wav = folder/(branch+'.flac'), folder/(branch+'-pcm16.wav')
                require(sha256_file(flac) == digest['original_flac_sha256']
                        and sha256_file(wav) == digest['pcm16_wav_sha256'], 'Mounted audio bytes changed')
                first = contained(root, digest['first_seen_receipt']['path'])
                require(sha256_file(first) == digest['first_seen_receipt']['sha256'], 'First-seen receipt changed')
                first_data = read(first)
                require(first_data == dict(id=sample, source_id=meta['source_id'], branch=branch,
                    role='fgd-dev', official_split='train', decoded=digest['decoded'],
                    original_flac_sha256=digest['original_flac_sha256'],
                    manifest_sha256=spec['manifest']['sha256'], stored_shard_receipt_sha256=stored['sha256']),
                    'First-seen receipt belongs to different audio/source')
                assets[branch] = dict(flac=pin(flac), pcm16=pin(wav), first_seen=pin(first), decoded=digest['decoded'])
            audio[sample] = dict(metadata=meta, audio=assets, audio_receipt=pin(folder/'receipt.json'),
                audio_result=pin(result_path), stored_shard_receipt=pin(stored_path),
                clean_reference=clean_refs[meta['source_id']])
    require(set(audio) == set(selected), 'Missing original audio support')
    for owner in spec['generated_results']:
        result_path = locate(input_root, 'fgd-baseline-generated/result.json', owner['sha256'], owner.get('owner_ref'))
        result = read(result_path)
        records = owner_rows(result, 'COMPLETE_FIXED_BASELINE_GENERATION', spec['manifest']['sha256'])
        require(result['metric_calls'] == result['training_steps'] == 0
                and result['fresh_test_accessed'] is False and result['official_split'] == 'train',
                'Generated owner is not original fixed inference')
        subset = set(records) & set(selected)
        require(subset and not subset & set(generated), 'Missing or duplicate original latent owner')
        root = result_path.parent.parent
        for sample in sorted(subset):
            record, meta = records[sample], selected[sample]
            source = audio[sample]
            require(record['source_id'] == meta['source_id']
                    and record['manifest_sha256'] == spec['manifest']['sha256']
                    and record['input_result_sha256'] == result['input_result_sha256'] == source['audio_result']['sha256']
                    and record['metric_calls'] == record['training_steps'] == 0, 'Generation source/audio binding mismatch')
            folder = contained(result_path.parent, sample)
            require(read(folder/'receipt.json') == record, 'Generation row receipt differs')
            for branch in ('X', 'C'):
                require(record[branch+'_pcm16_sha256'] == source['audio'][branch]['pcm16']['sha256'],
                        'Generation used different conditioning/reference bytes')
            clean_path = contained(root, record['clean_receipt']['path'])
            require(sha256_file(clean_path) == record['clean_receipt']['sha256'], 'Clean latent receipt changed')
            clean = read(clean_path)
            require(clean['source_id'] == meta['source_id']
                    and clean['C_pcm16_sha256'] == record['C_pcm16_sha256']
                    and clean['EC_input'] == 'verified PCM16 baseline export of C', 'Clean latent source differs')
            require({'EC-float32.npy', 'EC.npy', 'Cv.wav'} <= set(clean['hashes']), 'Original clean latent missing')
            for name, digest in clean['hashes'].items():
                require(sha256_file(contained(clean_path.parent, name)) == digest, 'Original clean latent/output bytes changed')
            require(clean['hashes']['Cv.wav'] == source['clean_reference']['cv_sha256'], 'Inherited Cv differs from original decoder output')
            generated[sample] = dict(source, clean_latent=pin(clean_path.parent/'EC-float32.npy'),
                clean_latent_receipt=pin(clean_path), generation_receipt=pin(folder/'receipt.json'),
                generation_result=pin(result_path))
    require(set(generated) == set(selected), 'Missing original clean latent support')
    return dict(status='VERIFIED_ORIGINAL_F0_DEV_MOUNTS', samples=generated,
        verified_stored_shards=len(verified_shards), inherited_clean_rows=verified['clean_rows'],
        metric_binding=verified['metric_binding'], metric_calls=0, model_calls=0,
        audio_downloads=0, clean_latents_regenerated=0)


def _load_original_sample(record, branches):
    """Recheck original first-seen audio and EC bytes at each actual use."""
    import soundfile as sf
    require(not Path('STOP').exists(), 'Root STOP')
    for key in ('audio_receipt', 'audio_result', 'stored_shard_receipt', 'clean_latent_receipt',
                'generation_receipt', 'generation_result', 'clean_latent'):
        require(sha256_file(record[key]['path']) == record[key]['sha256'], 'Original evidence changed on reuse')
    waves = {}
    for branch in branches:
        assets = record['audio'][branch]
        for key in ('flac', 'pcm16', 'first_seen'):
            require(sha256_file(assets[key]['path']) == assets[key]['sha256'], 'Audio/first-seen bytes changed on reuse')
        original, rate = sf.read(assets['flac']['path'], dtype='float32', always_2d=True)
        require(original.shape == (ORIGINAL_FRAMES, 2)
                and decoded_audio_digest(original, rate) == assets['decoded'] == pinned_json(assets['first_seen'])['decoded'],
                'Decoded audio differs from first-seen identity')
        info = sf.info(assets['pcm16']['path'])
        require(info.samplerate == 44100 and info.subtype == 'PCM_16' and info.channels == 2
                and info.frames == ORIGINAL_FRAMES, 'Original PCM16 format changed')
        wave, rate = sf.read(assets['pcm16']['path'], dtype='float32', always_2d=True)
        require(np.isfinite(wave).all(), 'Nonfinite PCM audio')
        waves[branch] = np.ascontiguousarray(wave[:FRAMES].T[None])
    # Match the exact cropped PCM16 reference used by the original metric owner.
    reference = io.BytesIO()
    sf.write(reference, waves['C'][0].T, 44100, format='WAV', subtype='PCM_16')
    require(hashlib.sha256(reference.getvalue()).hexdigest() == record['clean_reference']['clean_sha256'],
            'Cropped clean PCM differs from inherited metric reference')
    latent = np.load(record['clean_latent']['path'], allow_pickle=False)
    require(latent.shape == (1, 64, 645) and latent.dtype == np.float32 and np.isfinite(latent).all(),
            'Original EC must be finite float32 with the pinned full length')
    return latent, waves


def load_f0_sample(record):
    latent, waves = _load_original_sample(record, ('X', 'C'))
    return latent, waves['X'], waves['C']


def load_f0_reference(record):
    """DFT evaluation reads the original EC/C only; X is not decoded."""
    latent, waves = _load_original_sample(record, ('C',))
    return latent, waves['C']
