"""Plan complete train-source cache owners from metadata, without any transfer."""
from collections import defaultdict
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc


def committed(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:'+str(path)]) == path.read_bytes(), str(path)
    return dict(path=str(path), sha256=sha(path))


def main():
    docs = reenter()
    base = Path('outputs/v16_20261108T162135Z')
    root = base/'v21'
    dest = root/'fgd-train-cache-layout-v1'
    assert not dest.exists(), 'Preserve the original prospective layout'
    manifest_path = root/'fgd-data-v2/fgd-train.json'
    lfs_path = root/'fgd-lfs-v2/expected.json'
    audit_path = root/'fgd-data-v2/audit.json'
    inputs = {name: committed(path) for name, path in
              [('manifest', manifest_path), ('lfs', lfs_path), ('audit', audit_path)]}
    manifest, lfs, audit = read(manifest_path), read(lfs_path), read(audit_path)
    assert manifest['role'] == 'fgd-train' and manifest['sources'] == 570
    assert audit['status'] == 'PASS_METADATA_ONLY_NOT_AUDIO'
    assert audit['splits']['fgd-train']['sha256'] == inputs['manifest']['sha256']
    assert manifest['dataset_revision'] == lfs['dataset_revision'] == audit['dataset_revision']
    assert lfs['cohort_audit']['sha256'] == inputs['audit']['sha256']
    pins = {row['path']: row for row in lfs['files']}
    assert len(pins) == len(lfs['files'])
    by_source = defaultdict(list)
    by_shard = defaultdict(list)
    for row in manifest['rows']:
        assert row['role'] == 'fgd-train' and row['official_split'] == 'train'
        pin = pins[row['shard']]
        assert pin['whole_shard_download_allowed']
        assert set(pin['stored_shard_official_rows']) == {'train'}
        assert row['id'] in pin['selected_row_ids']
        by_source[row['source_id']].append(row)
        by_shard[row['shard']].append(row)
    assert len(by_source) == 570 and len(manifest['rows']) == 3990
    assert len({row['id'] for row in manifest['rows']}) == 3990
    assert {len(rows) for rows in by_source.values()} == {7}
    progress('PRE-STEP 5e/F0 train-cache layout: authority=AUTHORIZATION.md fix-3 preparation queue and amendment-2; duplicate check=frozen train manifest and absent layout, existing dev shard owners retained; account=none/GPU=0. Plan disjoint source/shard components and original-byte reuse only; no audio, model, training, metric or remote call.')

    # A train source may span adjacent stored shards. Keep its seven variants
    # together and give each connected shard component only one future owner.
    parent = {name: name for name in by_shard}
    def find(name):
        while parent[name] != name:
            name = parent[name]
        return name
    for rows in by_source.values():
        names = sorted({row['shard'] for row in rows})
        for name in names[1:]:
            parent[find(name)] = find(names[0])
    components = defaultdict(list)
    for name in sorted(parent):
        components[find(name)].append(name)

    reuse = {}
    owners = []
    for name in ['fgd-audio-dev-pilot']+['fgd-audio-dev-part-'+str(i) for i in range(1, 5)]:
        folder = base/'v20b'/name
        result_path = folder/'collected/fgd-audio/result.json'
        collection_path = folder/'metadata-collection.json'
        owner = dict(name=name, result=committed(result_path), collection=committed(collection_path),
                     spec=committed(folder/'spec.json'), submission=committed(folder/'submission.json'))
        result, receipt, spec = read(result_path), read(collection_path), read(folder/'spec.json')
        assert receipt['status'] == 'COMPLETE' and result['status'] == 'COMPLETE_VERIFIED_TRAIN_AUDIO'
        assert result['expected_lfs_sha256'] == inputs['lfs']['sha256']
        assert result['test_or_validation_audio'] is False
        assert any(pin['path'] == str(result_path) and pin['sha256'] == sha(result_path) for pin in receipt['files'])
        owner.update(account=spec['account'], ref=spec['ref'])
        owners.append(owner)
        for transfer in result['transfers']:
            name = transfer['shard']
            assert transfer['status'] == 'VERIFIED_LFS_BYTES'
            assert transfer['sha256'] == pins[name]['expected_sha256']
            assert transfer['size'] == pins[name]['size']
            if name in by_shard:
                assert name not in reuse, 'Reconcile duplicate original stored-shard ownership'
                reuse[name] = dict(owner=owner['name'], ref=spec['ref'], account=spec['account'],
                                  original_result=owner['result'], transfer=transfer)

    # This is a prospective storage envelope, not a measured session guarantee.
    # Use the successful dev worker's six-GB stored-shard envelope. Forty MB
    # per selected variant conservatively reserves two FLAC/PCM pairs.
    shard_limit = 6_000_000_000
    workspace_limit = 16_000_000_000
    per_sample_reserve = 40_000_000
    fixed_reserve = 2_000_000_000
    groups = []
    for component in sorted(components.values(), key=lambda names: (-sum(pins[n]['size'] for n in names), names)):
        rows = [row for name in component for row in by_shard[name]]
        size = sum(pins[name]['size'] for name in component)
        assert size <= shard_limit and size+len(rows)*per_sample_reserve+fixed_reserve <= workspace_limit
        choices = [group for group in groups
                   if group['stored_bytes']+size <= shard_limit
                   and group['stored_bytes']+size+(len(group['rows'])+len(rows))*per_sample_reserve+fixed_reserve <= workspace_limit]
        if choices:
            group = min(choices, key=lambda group: (group['stored_bytes'], group['index']))
        else:
            group = dict(index=len(groups)+1, shards=[], rows=[], stored_bytes=0)
            groups.append(group)
        group['shards'].extend(component)
        group['rows'].extend(rows)
        group['stored_bytes'] += size

    source_seen, shard_seen, row_seen = set(), set(), set()
    planned = []
    for group in groups:
        rows = group['rows']
        sources = sorted({row['source_id'] for row in rows})
        shards = sorted(group['shards'])
        ids = sorted(row['id'] for row in rows)
        assert not source_seen.intersection(sources) and not shard_seen.intersection(shards) and not row_seen.intersection(ids)
        assert len(ids) == 7*len(sources)
        assert all(set(row['id'] for row in by_source[source]) <= set(ids) for source in sources)
        source_seen.update(sources); shard_seen.update(shards); row_seen.update(ids)
        reused = [name for name in shards if name in reuse]
        new = [name for name in shards if name not in reuse]
        planned.append(dict(index=group['index'], source_ids=sources, sample_ids=ids,
                            stored_shards=shards, total_stored_bytes=group['stored_bytes'],
                            reuse_shards=reused, expected_new_shards=new,
                            expected_new_download_bytes=sum(pins[name]['size'] for name in new),
                            prospective_workspace_bytes=group['stored_bytes']+len(ids)*per_sample_reserve+fixed_reserve,
                            account=None, remote_job=None, submitted=False))
    assert source_seen == set(by_source) and shard_seen == set(by_shard)
    assert row_seen == {row['id'] for row in manifest['rows']}
    plan = dict(utc=utc(), status='PREPARED_METADATA_ONLY_GATED_NOT_SUBMITTED', inputs=inputs,
                dataset_revision=manifest['dataset_revision'], sources=len(source_seen), samples=len(row_seen),
                partitions=planned, retained_owners=owners, reuse_shards=reuse,
                distinct_stored_shards=len(shard_seen), stored_bytes=sum(pins[n]['size'] for n in shard_seen),
                reuse_bytes=sum(pins[n]['size'] for n in reuse),
                expected_new_download_bytes=sum(job['expected_new_download_bytes'] for job in planned),
                envelope=dict(stored_shards_per_owner_limit=shard_limit, workspace_limit=workspace_limit,
                              per_sample_byte_reserve=per_sample_reserve, fixed_byte_reserve=fixed_reserve,
                              evidence_level='prospective conservative assumptions; verify mounted disk/session feasibility before launch'),
                launch_prerequisites=['Full committed Phase R codec branch with diagnosis/extension resolved',
                    'Original mounted shard size/SHA256 reverified before extracting train rows; never fetch a second copy blindly',
                    'Separate immutable cache worker supporting mounted reuse, source-complete extraction and one clean latent per source',
                    'No SonicMaster restoration latent generation in F0 cache preparation',
                    'Fresh allowed account identity, private assets, passing bootstrap and measured CPU/device/session feasibility',
                    'Original first-seen decoded receipts on every extracted X/C clip; train-only source/split cross-check',
                    'Include all GPU preprocessing/profile usage in the four-T4-hour F0 envelope if a GPU route is used'],
                remote_calls=0, audio_downloads=0, model_calls=0, metric_calls=0, gpu_hours=0,
                scientific_gate_opened=False, selection=False)
    dest.mkdir()
    shutil.copyfile(__file__, dest/Path(__file__).name)
    (dest/'plan.json').write_text(json.dumps(plan, indent=2, allow_nan=False)+'\n')
    (dest/'receipt.json').write_text(json.dumps(dict(utc=utc(), documents=docs,
        plan=dict(path=str(dest/'plan.json'), sha256=sha(dest/'plan.json')),
        source_sha256=sha(__file__), sources=plan['sources'], samples=plan['samples'],
        source_and_shard_ownership='PASS_DISJOINT_COMPLETE', partitions=len(planned),
        remote_calls=0, audio_downloads=0, model_calls=0, metric_calls=0, gpu_hours=0), indent=2)+'\n')
    with Path('docs/v21/FGD_DESIGN.md').open('a') as stream:
        stream.write('\n## '+utc()+' — train-cache storage and reuse layout\n\n'
            'The frozen 570-source / 3990-variant train manifest is partitioned by connected source/shard components into '
            +str(len(planned))+' prospective owners, preserving all seven variants and unique stored-shard ownership. '
            +str(len(reuse))+' needed shards ('+str(plan['reuse_bytes'])+' bytes) already have original dev-audio owner receipts; '
            'their mounted bytes must be reused after SHA256/size verification. Expected still-unfetched stored bytes are '
            +str(plan['expected_new_download_bytes'])+'. This metadata-only layout makes no transfer, inference or training call. '
            'Storage bounds are conservative planning assumptions, not measured session feasibility. The complete Phase R gate, '
            'a mounted-reuse cache worker, one clean latent per source and immutable launch/runtime bindings remain required. '
            'Evidence: `'+str(dest/'plan.json')+'`. No F0 gate opens.\n')
    progress('RESULT 5e/F0 train-cache layout: complete disjoint source/shard support, '+str(len(planned))
        +' prospective owners, '+str(len(reuse))+' original stored-shard owners to reuse; no downloads/model/metric/GPU. Evidence='+str(dest/'receipt.json'))
    checkpoint('v21 plan gated train-cache storage and original shard reuse',
        'Finish terminal Phase R metadata transfers; prepare missing F0 cache/profile implementation only while its scientific gate remains closed.',
        [dest, 'docs/v21/FGD_DESIGN.md'])
    print(json.dumps(dict(status=plan['status'], partitions=len(planned), sources=plan['sources'],
                         reuse_shards=len(reuse), new_bytes=plan['expected_new_download_bytes'])), flush=True)


if __name__ == '__main__':
    main()
