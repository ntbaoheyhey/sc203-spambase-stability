"""Assemble all original train partitions after mounted-byte verification.

This module never encodes, decodes, scores, downloads, or changes a source.
The supplied resolver is the previously tested original-cache resolver.
"""
from collections import Counter
from sonic_panel.fgd_contracts import pinned_json, require_codec_branch


def assemble_train_cache(spec, input_root, resolve_partition):
    require_codec_branch(spec['phase_r_audit'], spec['phase_r_analysis'])
    manifest = pinned_json(spec['manifest'])
    layout = pinned_json(spec['layout'])
    lfs = pinned_json(spec['expected_lfs'])
    rows = manifest['rows']
    expected = {row['id']: row for row in rows}
    counts = Counter(row['source_id'] for row in rows)
    if (manifest['role'] != 'fgd-train' or manifest['sources'] != 570
            or len(rows) != 3990 or len(expected) != 3990
            or len(counts) != 570 or set(counts.values()) != {7}
            or any(row['role'] != 'fgd-train' or row['official_split'] != 'train' for row in rows)
            or manifest['dataset_revision'] != lfs['dataset_revision']):
        raise ValueError('Complete original 570-source train-only manifest required')
    parts = {part['index']: part for part in layout['partitions']}
    actual_parts = {part['index']: part for part in spec['partitions']}
    if (layout['inputs']['manifest'] != spec['manifest']
            or layout['inputs']['lfs'] != spec['expected_lfs']
            or layout['dataset_revision'] != manifest['dataset_revision']
            or layout['sources'] != 570 or layout['samples'] != 3990
            or set(parts) != set(range(1, 22)) or len(layout['partitions']) != 21
            or set(actual_parts) != set(parts) or len(spec['partitions']) != 21):
        raise ValueError('All 21 original unique partitions required')
    owned_sources = set()
    expected_part_samples = {}
    for index, part in sorted(parts.items()):
        sources = part['source_ids']
        if len(sources) != len(set(sources)) or owned_sources.intersection(sources):
            raise ValueError('Duplicate source ownership in original layout')
        owned_sources.update(sources)
        expected_part_samples[index] = {row['id'] for row in rows if row['source_id'] in sources}
        io_spec = actual_parts[index]['io_spec']
        cache = io_spec['cache']
        for key, outer in (('manifest', 'manifest'), ('expected_lfs', 'expected_lfs'),
                           ('phase_r_analysis', 'phase_r_analysis'), ('phase_r_audit', 'phase_r_audit')):
            if cache[key] != spec[outer]:
                raise ValueError('Partition scientific provenance changed: ' + key)
        if (set(cache['source_ids']) != set(sources) or len(cache['source_ids']) != len(sources)
                or io_spec['model_files'] != spec['model_files']):
            raise ValueError('Partition source ownership or frozen model changed')
    if owned_sources != set(counts):
        raise ValueError('Original layout does not cover all train sources')

    combined = {}
    evidence = []
    for index, part in sorted(actual_parts.items()):
        io_spec = part['io_spec']
        # Hash, split, clean consistency, source-level EC ownership and decoded
        # first-seen checks remain in the certified original resolver/loader.
        resolved = resolve_partition(io_spec, input_root)
        if set(resolved) != expected_part_samples[index]:
            raise ValueError('Mounted partition support differs from frozen ownership')
        clean_owners = {}
        for sample_id, row in sorted(resolved.items()):
            meta = expected[sample_id]
            for key in ('id', 'source_id', 'official_split', 'role', 'metadata_row_sha256', 'prompt'):
                if row[key] != meta[key]:
                    raise ValueError('Mounted metadata differs from train manifest: ' + key)
            owner = (row['EC']['sha256'], row['clean_latent_receipt']['sha256'])
            if clean_owners.setdefault(row['source_id'], owner) != owner:
                raise ValueError('More than one clean-latent owner for a source')
            if sample_id in combined:
                raise ValueError('Repeated mounted sample')
            combined[sample_id] = row
        evidence.append(dict(index=index, sources=len(clean_owners), samples=len(resolved),
            audio_result=io_spec['cache']['audio_result'], ec_result=io_spec['ec_result']))
    if set(combined) != set(expected):
        raise ValueError('Full train cache is incomplete')
    return dict(status='VERIFIED_TRAIN_AUDIO_AND_EC', manifest_sha256=spec['manifest']['sha256'],
        dataset_revision=manifest['dataset_revision'], layout=spec['layout'],
        expected_lfs=spec['expected_lfs'], phase_r_analysis=spec['phase_r_analysis'],
        phase_r_audit=spec['phase_r_audit'], model_files=spec['model_files'],
        sources=570, samples=3990, partitions=evidence,
        rows=[combined[key] for key in sorted(combined)], full_train_cache=True,
        official_split='train', role='fgd-train', model_calls=0, metric_calls=0,
        scientific_training_steps=0, audio_downloads=0, scientific_gate_opened=False)
