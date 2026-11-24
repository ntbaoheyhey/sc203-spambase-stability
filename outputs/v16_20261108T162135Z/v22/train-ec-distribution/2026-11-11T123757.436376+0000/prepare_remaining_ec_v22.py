"""Bind unchanged certified EC worker to complete, original train partitions."""
import copy
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc
from pack_job import BASE, pack


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), str(path)
    return dict(path=str(path), sha256=sha(path))


def main():
    reenter()
    root = BASE.parent
    prior = BASE / 'train-ec-p21-r1-v22'
    template = read(pin(prior / 'inputs.json')['path'])
    successful = read(pin(prior / 'collected/train-ec-owner/result.json')['path'])
    assert successful['status'] == 'COMPLETE_FROZEN_TRAIN_EC_PARTITION'
    assert successful['tests'] == 11 and successful['source_hashes'] == template['source_hashes']
    per_source = math.ceil(2 * max(successful['source_seconds']))
    package = root / 'v22/train-ec-packaging-recovery-v1/package'
    files = {name: str(package / name) for name in template['source_hashes']
             if name != template['cache']['audio_result']['path']}
    assert all(sha(path) == template['source_hashes'][name] for name, path in files.items())
    candidates = []
    for audio in sorted(BASE.glob('train-audio-p*-v22')):
        if not (audio / 'metadata-collection.json').exists():
            continue
        # A collector writes the receipt before its serialized Git checkpoint.
        # Defer that owner until the original collector commits it; never copy
        # or race the pending checkpoint.
        committed_collection = subprocess.run(
            ['git', 'show', 'HEAD:' + str(audio / 'metadata-collection.json')],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        if (committed_collection.returncode or committed_collection.stdout !=
                (audio / 'metadata-collection.json').read_bytes()):
            print(json.dumps(dict(job=audio.name, status='WAIT_ORIGINAL_COLLECTOR_CHECKPOINT')), flush=True)
            continue
        collection = read(audio / 'metadata-collection.json')
        if collection['status'] != 'COMPLETE':
            continue
        result_path = audio / 'collected/train-audio-owner/result.json'
        if not result_path.exists():
            continue
        result = read(result_path)
        part = result['partition']
        if list(BASE.glob('train-ec-p%02d*-v22' % part)):
            continue
        pin(audio / 'metadata-collection.json')
        assert all(sha(p['path']) == p['sha256'] for p in collection['files'])
        assert result['status'] == 'COMPLETE_TRAIN_PARTITION_AUDIO'
        source = audio / 'collected' / result['audio_result']['path']
        assert sha(source) == result['audio_result']['sha256']
        data = read(pin(source)['path'])
        assert data['sources'] == result['sources'] and len(data['rows']) == 7 * data['sources']
        candidates.append((audio, result, source, data))
    assert candidates, 'No unbound complete original partition'
    dest = root / 'v22/train-ec-distribution' / utc().replace(':', '')
    dest.mkdir(parents=True, exist_ok=False)
    progress('PRE-STEP v22/remaining clean EC owners: authority=v22 F0 and section 5e; duplicate check=original COMPLETE collections, no existing EC folder for each partition, p21 preserved; accounts=original audio owners/CPU/GPU=0. Reuse the byte-identical successful eleven-test EC package and pinned models; no download or metric, each source encoded once. Bounds use twice the observed original per-source maximum plus setup/finalization headroom.')
    jobs, paths = [], [dest]
    for audio, result, source, data in candidates:
        part = result['partition']
        account = read(audio / 'spec.json')['account']
        spec = copy.deepcopy(template)
        spec.update(account=account, partition=part,
                    original_collection=pin(audio / 'metadata-collection.json'),
                    original_timing=pin(prior / 'collected/train-ec-owner/result.json'),
                    per_source_bound_seconds=per_source,
                    max_worker_seconds=900 + per_source * data['sources'])
        spec['cache'] = dict(read(audio / 'inputs.json')['cache'])
        spec['cache'] = {k: spec['cache'][k] for k in ('phase_r_analysis', 'phase_r_audit', 'manifest', 'expected_lfs')}
        spec['cache'].update(audio_result=pin(source), audio_logical_root='.',
                             source_ids=sorted({r['source_id'] for r in data['rows']}))
        spec['offline_bootstrap'] = read(audio / 'inputs.json')['offline_bootstrap']
        assert spec['offline_bootstrap']['account'] == account
        mapping_path = root / ('v21/baseline-shared-assets-v2/' + account + '/asset-mapping.json')
        if account == 'lquangnhtt':
            mapping_path = Path(template['model_evidence']['path'])
        mapping = read(pin(mapping_path)['path'])
        assert mapping['status'] == 'verified_private'
        for key, asset in spec['model_files'].items():
            assert mapping['file_pins'][asset['name']] == {k: v for k, v in asset.items() if k != 'name'}
        spec['model_evidence'] = pin(mapping_path)
        owned_files = dict(files, **{str(source): str(source)})
        spec['source_hashes'] = {name: sha(path) for name, path in owned_files.items()}
        timeout = math.ceil((spec['max_worker_seconds'] + 600) / 60) * 60
        assert timeout <= 43200
        refs = [read(audio / 'submission.json')['ref'].removeprefix('/code/')]
        datasets = list(dict.fromkeys(read(audio / 'spec.json')['datasets'] + mapping['dataset_sources']))
        entry = 'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\nsys.path.insert(0,"tests/v21")\nfrom train_ec_owner_v22 import main\nmain(bundle["spec"])'
        folder = pack('train-ec-p%02d-v22' % part, account, owned_files, entry, spec,
                      timeout=timeout, kernels=refs, datasets=datasets)
        jobs.append(dict(account=account, folder=str(folder), source_refs=refs, datasets=datasets,
                         sources=data['sources'], samples=len(data['rows']), partition=part,
                         original_collection=spec['original_collection'], session_seconds=timeout,
                         model_evidence=spec['model_evidence']))
        paths.append(folder)
    plans = []
    for account in sorted({j['account'] for j in jobs}):
        owned = [j for j in jobs if j['account'] == account]
        path = dest / (account + '-access.json')
        path.write_text(json.dumps(dict(jobs=[dict(account=account, folder='VERIFICATION_ONLY_NO_JOB',
            source_refs=sorted({r for j in owned for r in j['source_refs']}),
            datasets=sorted({r for j in owned for r in j['datasets']}))], prospective_jobs=owned,
            private_only=True), indent=2) + '\n')
        plans.append(dict(account=account, path=str(path), sha256=sha(path)))
    receipt = dict(utc=utc(), status='PREPARED_UNIQUE_ORIGINAL_TRAIN_EC_OWNERS', jobs=jobs,
                   plans=plans, certified_worker=pin(prior / 'collected/train-ec-owner/result.json'),
                   per_source_bound_seconds=per_source, new_jobs=0, model_calls=0, metric_calls=0,
                   gpu_hours=0, scientific_source_changes=0)
    (dest / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    progress('RESULT v22/remaining original EC owners prepared: ' + str(len(jobs)) + '; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 prepare remaining original train EC owners',
        'Verify owner-local inputs for each account, submit each unique EC owner once within CPU capacity; finish original audio diagnosis and matched F0 cache binding.', paths)
    print(json.dumps(dict(receipt=str(dest / 'receipt.json'), jobs=len(jobs), plans=plans)), flush=True)


if __name__ == '__main__':
    main()
