"""Resolve prospective train-shard ownership without downloading or copying bytes."""
from collections import Counter
from pathlib import Path, PurePosixPath

from sonic_panel.fgd_contracts import pinned_json, require_codec_branch, sha256_file, verify_stored_shard


def validate_partition(plan, manifest, expected, index):
    """Require a source-complete, shard-disjoint partition of the frozen cohort."""
    if (plan['status'] != 'PREPARED_METADATA_ONLY_GATED_NOT_SUBMITTED'
        or manifest['role'] != 'fgd-train'
        or plan['dataset_revision'] != manifest['dataset_revision']
        or plan['dataset_revision'] != expected['dataset_revision']):
        raise ValueError('Changed prospective cohort or dataset revision')
    rows = {row['id']: row for row in manifest['rows']}
    if len(rows) != len(manifest['rows']):
        raise ValueError('Duplicate manifest sample')
    counts = Counter(row['source_id'] for row in rows.values())
    if (not counts or set(counts.values()) != {7}
        or len(counts) != manifest['sources'] or len(counts) != plan['sources']
        or len(rows) != plan['samples']
        or any(row['role'] != 'fgd-train' or row['official_split'] != 'train' for row in rows.values())):
        raise ValueError('Training source clusters or split changed')
    pins = {pin['path']: pin for pin in expected['files']}
    if len(pins) != len(expected['files']):
        raise ValueError('Duplicate expected shard identity')
    seen_sources, seen_shards, seen_rows, seen_indices = set(), set(), set(), set()
    selected = None
    for part in plan['partitions']:
        sources, samples, shards = set(part['source_ids']), set(part['sample_ids']), set(part['stored_shards'])
        if (part['index'] in seen_indices or not sources or not shards
            or len(sources) != len(part['source_ids']) or len(samples) != len(part['sample_ids'])
            or len(shards) != len(part['stored_shards']) or sources & seen_sources
            or samples & seen_rows or shards & seen_shards):
            raise ValueError('Duplicate source, sample, shard, or partition owner')
        wanted = {key for key, row in rows.items() if row['source_id'] in sources}
        if wanted != samples or len(wanted) != 7*len(sources):
            raise ValueError('Partition does not own all seven variants')
        if {rows[key]['shard'] for key in samples} != shards:
            raise ValueError('Partition shard support differs from metadata')
        for key in samples:
            row, pin = rows[key], pins[rows[key]['shard']]
            if (not pin['whole_shard_download_allowed'] or set(pin['stored_shard_official_rows']) != {'train'}
                or key not in pin['selected_row_ids']):
                raise ValueError('Mixed-split shard or unselected metadata row')
        reused, new = set(part['reuse_shards']), set(part['expected_new_shards'])
        if (len(reused) != len(part['reuse_shards']) or len(new) != len(part['expected_new_shards'])
            or reused & new or reused | new != shards
            or reused != shards.intersection(plan['reuse_shards'])):
            raise ValueError('Original stored-shard ownership was reassigned')
        if (sum(pins[name]['size'] for name in shards) != part['total_stored_bytes']
            or sum(pins[name]['size'] for name in new) != part['expected_new_download_bytes']):
            raise ValueError('Stored-byte envelope differs from pinned sizes')
        seen_indices.add(part['index']); seen_sources.update(sources)
        seen_shards.update(shards); seen_rows.update(samples)
        if part['index'] == index:
            selected = part
    if seen_sources != set(counts) or seen_rows != set(rows) or set(plan['reuse_shards']) - seen_shards:
        raise ValueError('Layout omits or adds frozen source support')
    if selected is None:
        raise ValueError('Unknown cache partition')
    return selected, [row for row in manifest['rows'] if row['id'] in selected['sample_ids']]


def within(root, relative):
    root = Path(root)
    rel = PurePosixPath(relative)
    if not relative or rel.is_absolute() or '..' in rel.parts or '\\' in relative:
        raise ValueError('Unsafe original stored-shard path')
    path = root
    for component in rel.parts:
        path = path/component
        if path.is_symlink():
            raise ValueError('Symlink in original stored-shard path')
    if not path.resolve().is_relative_to(root.resolve()):
        raise ValueError('Stored shard escapes original mount')
    return path


def verify_mounted_reuse(plan, part, expected, mount_roots):
    """Verify each original owner and its bytes; missing reuse never becomes a download."""
    pins = {pin['path']: pin for pin in expected['files']}
    owners = {owner['name']: owner for owner in plan['retained_owners']}
    if len(owners) != len(plan['retained_owners']):
        raise ValueError('Duplicate retained owner')
    results, resolved = {}, {}
    for name in part['reuse_shards']:
        prior = plan['reuse_shards'][name]
        owner = owners[prior['owner']]
        if (owner['ref'] != prior['ref'] or owner['account'] != prior['account']
            or owner['result'] != prior['original_result'] or owner['name'] not in mount_roots):
            raise ValueError('Original owner identity or mount missing')
        root = Path(mount_roots[owner['name']])
        if owner['name'] not in results:
            path = within(root, 'fgd-audio/result.json')
            original = pinned_json(dict(path=str(path), sha256=owner['result']['sha256']))
            if (original['status'] != 'COMPLETE_VERIFIED_TRAIN_AUDIO'
                or original['test_or_validation_audio'] is not False
                or original['expected_lfs_sha256'] != plan['inputs']['lfs']['sha256']):
                raise ValueError('Original train-shard result has different provenance')
            transfers = {item['shard']: item for item in original['transfers']}
            if len(transfers) != len(original['transfers']):
                raise ValueError('Original result contains ambiguous shard attempts')
            results[owner['name']] = transfers
        transfer = results[owner['name']].get(name)
        if (transfer != prior['transfer'] or transfer['status'] != 'VERIFIED_LFS_BYTES'
            or transfer['dataset_revision'] != plan['dataset_revision']
            or transfer['expected_manifest_sha256'] != plan['inputs']['lfs']['sha256']
            or transfer['sha256'] != pins[name]['expected_sha256']
            or transfer['size'] != pins[name]['size']):
            raise ValueError('Original stored-shard receipt changed')
        path = within(root, transfer['stored_path'])
        checked = verify_stored_shard(path, pins[name])
        resolved[name] = dict(path=str(path), **checked, original_owner=owner['name'],
                              original_ref=owner['ref'], original_result_sha256=owner['result']['sha256'],
                              method='REUSE_VERIFIED_ORIGINAL_MOUNT', downloaded=False, copied=False)
    return resolved


def gated_partition(spec, mount_roots):
    """Resolve only after the committed full Phase R branch; no network/model callback."""
    require_codec_branch(spec['phase_r_audit'], spec['phase_r_analysis'])
    plan = pinned_json(spec['layout'])
    manifest = pinned_json(spec['manifest'])
    expected = pinned_json(spec['expected_lfs'])
    audit = pinned_json(spec['metadata_audit'])
    for key, binding in [('manifest', 'manifest'), ('lfs', 'expected_lfs'), ('audit', 'metadata_audit')]:
        if plan['inputs'][key]['sha256'] != spec[binding]['sha256']:
            raise ValueError('Launch differs from the committed layout')
    if (audit['status'] != 'PASS_METADATA_ONLY_NOT_AUDIO'
        or audit['splits']['fgd-train']['sha256'] != spec['manifest']['sha256']
        or expected['cohort_audit']['sha256'] != spec['metadata_audit']['sha256']
        or any(audit[key] != 0 for key in ['cross_split_sources', 'overlap_prior_cohorts', 'validation_or_test_sources_used'])
        or manifest['sources'] != 570):
        raise ValueError('Frozen metadata audit does not permit cache preparation')
    part, rows = validate_partition(plan, manifest, expected, spec['partition'])
    return dict(partition=part, rows=rows, reused=verify_mounted_reuse(plan, part, expected, mount_roots),
                new_shards=list(part['expected_new_shards']), model_calls=0, metric_calls=0, audio_downloads=0)
