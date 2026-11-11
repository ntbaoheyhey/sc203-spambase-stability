"""Bind one frozen CPU EC owner to the original completed train-audio cache."""
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, reenter, read, sha, utc
from pack_job import BASE, pack


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:'+str(path)]) == path.read_bytes()
    return dict(path=str(path), sha256=sha(path))


def main():
    reenter()
    root = BASE.parent
    dest = root/'v22/train-ec-part21-preparation-v1'
    name = 'train-ec-p21-v22'
    assert not dest.exists() and not (BASE/name).exists()
    audio = BASE/'train-audio-p21-v22'
    collection = pin(audio/'metadata-collection.json')
    assert all(sha(p['path']) == p['sha256'] for p in read(collection['path'])['files'])
    result = read(audio/'collected/train-audio-owner/result.json')
    assert result['status'] == 'COMPLETE_TRAIN_PARTITION_AUDIO'
    assert result['sources'] == 8 and result['samples'] == 56 and result['partition'] == 21
    source = audio/'collected'/result['audio_result']['path']
    assert sha(source) == result['audio_result']['sha256']
    original_cache = read(audio/'inputs.json')['cache']
    data = read(source)
    assert len(data['rows']) == 56 and data['sources'] == 8
    cache = dict(phase_r_analysis=original_cache['phase_r_analysis'],
        phase_r_audit=original_cache['phase_r_audit'], manifest=original_cache['manifest'],
        expected_lfs=original_cache['expected_lfs'], audio_result=pin(source),
        audio_logical_root='.', source_ids=sorted({r['source_id'] for r in data['rows']}))
    prior = BASE/'bootstrap-fgd-train-cache/collected/fgd-train-cache-bootstrap/result.json'
    assert read(prior)['status'] == 'PASS_SYNTHETIC_TRAIN_CACHE_CONTRACTS'
    for module in ('fgd_contracts', 'fgd_clean_cache'):
        assert sha('src/sonic_panel/'+module+'.py') == read(prior)['source_hashes']['sonic_panel/'+module+'.py']
    models_path = root/'v21/baseline-shared-assets-v2/mnhcutephoomaique/asset-mapping.json'
    model_proof = pin(models_path)
    mapping = read(models_path)
    assert mapping['status'] == 'verified_private'
    dataset, = mapping['dataset_sources']
    assert dataset.startswith('lquangnhtt/')
    models = dict(files=mapping['file_pins'], dataset=dataset)
    model_files = {key:dict(models['files'][name],name=name) for key,name in (
        ('vae_config', 'vae__vae__config.json'),
        ('vae_weights', 'vae__vae__diffusion_pytorch_model.safetensors'))}
    timing_path = BASE/'extension-codec-1/collected/codec-generated/result.json'
    timing = read(timing_path)
    assert timing['status'] == 'COMPLETE' and timing['device'] == 'cpu'
    per_source = math.ceil(2*max(r['seconds'] for r in timing['rows']))
    worker_seconds = 900+per_source*data['sources']
    session_seconds = 7200
    assert worker_seconds+600 < session_seconds
    gate = read(root/'v22/binary-evidence-transport-v1/manifest.json')
    archives = {r['name']:r for r in gate['files']}
    account = 'lquangnhtt'
    files = {
        'kaggle_runtime.py':'scripts/v20/kaggle_runtime.py',
        'offline_bootstrap_worker.py':'.qa/v21/scripts/offline_bootstrap_worker.py',
        'wheels-expected.json':str(root/'v21/offline-wheels-v1/expected.json'),
        'stage_original_metadata_v22.py':'.qa/v21/scripts/stage_original_metadata_v22.py',
        'train_ec_owner_v22.py':'.qa/v21/scripts/train_ec_owner_v22.py',
        'test_train_ec_owner_v22.py':'.qa/v21/scripts/test_train_ec_owner_v22.py',
        'tests/v21/test_fgd_clean_cache.py':'tests/v21/test_fgd_clean_cache.py',
        'sonic_panel/__init__.py':'src/sonic_panel/__init__.py',
        'sonic_panel/fgd_contracts.py':'src/sonic_panel/fgd_contracts.py',
        'sonic_panel/fgd_clean_cache.py':'src/sonic_panel/fgd_clean_cache.py',
        str(source):str(source),
    }
    progress('PRE-STEP v22/bind frozen CPU EC partition 21: authority=v22 F0 and section 5e; duplicate check=original COMPLETE audio/collection with unique eight sources, absent EC owner, immutable 570-source manifest preserved; account=lquangnhtt/CPU/GPU=0. Reuse certified clean-cache module and mounted hashes, no new audio or scientific metrics. Conservative session bound from existing CPU encode-plus-decode timing, without rerunning it.')
    dest.mkdir(parents=True)
    prior_failure = Path('.qa/v21/prepare-train-ec-p21.log')
    if prior_failure.exists():
        (dest/'local-pin-repair.redacted.log').write_text(prior_failure.read_text().replace(str(Path.home()),'<HOME>'))
    package = dest/'package'
    for logical, path in files.items():
        target = package/logical
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path,target)
    test_log = Path('.qa/v21/train-ec-wrapper-tests.log').read_text()
    assert 'Ran 11 tests' in test_log and test_log.rstrip().endswith('OK')
    (dest/'tests.redacted.log').write_text(test_log.replace(str(Path.home()),'<HOME>'))
    source_hashes = {logical:sha(path) for logical,path in files.items()}
    spec = dict(account=account, partition=21, cache=cache, model_files=model_files,
        model_evidence=model_proof, original_collection=collection,
        gate_archive=archives['f0-gate-evidence.bin'], gate_members=archives['f0-members.json'],
        source_hashes=source_hashes, test_modules=['test_fgd_clean_cache','test_train_ec_owner_v22'],
        expected_tests=11, per_source_bound_seconds=per_source, max_worker_seconds=worker_seconds,
        original_timing=pin(timing_path), original_cache_runtime=pin(prior),
        offline_bootstrap=read(BASE/'bootstrap-cache-v2-lq/inputs.json')['offline_bootstrap'])
    entry = ('from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\n'
        'sys.path.insert(0,"tests/v21")\nfrom train_ec_owner_v22 import main\nmain(bundle["spec"])')
    refs = [read(audio/'submission.json')['ref'].removeprefix('/code/')]
    datasets = list(dict.fromkeys(read(audio/'spec.json')['datasets']+[models['dataset']]))
    folder = pack(name,account,files,entry,spec,timeout=session_seconds,kernels=refs,datasets=datasets)
    assert len(read(folder/'spec.json')['title']) <= 50
    plan = dict(jobs=[dict(account=account,folder=str(folder),source_refs=refs,datasets=datasets)],
        model_evidence=model_proof, private_only=True, new_audio_downloads=0)
    (dest/'access-plan.json').write_text(json.dumps(plan,indent=2)+'\n')
    record = dict(utc=utc(),status='PREPARED_FROZEN_CPU_EC_OWNER',folder=str(folder),
        account=account, sources=8,samples=56,original_audio=pin(source),original_collection=collection,
        synthetic_tests=11, source_hashes=source_hashes, per_source_bound_seconds=per_source,
        max_worker_seconds=worker_seconds,session_seconds=session_seconds,
        model_calls=0,metric_calls=0,new_jobs=0,gpu_hours=0,
        prerequisites='Original private source verification; every mounted audio/model hash rechecked before model use')
    (dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
    shutil.copyfile(__file__,dest/Path(__file__).name)
    with Path('docs/v22/RECONCILE_v22.md').open('a') as stream:
        stream.write('\n## '+record['utc']+' — original train cache and first clean EC owner\n\n'
            '| Item | State | Evidence |\n|---|---|---|\n'
            '| Partition 21 original train audio | DONE | `'+str(source)+'`; SHA256 `'+sha(source)+'`; eight sources, 56 variants, committed collection verified |\n'
            '| Full 570-source train audio/EC cache | IN PROGRESS | Frozen layout unchanged; first CPU EC owner prepared with eleven passing synthetic tests |\n'
            '| F0 training and scientific gates | NOT STARTED | Full cache and matched measured device feasibility still required |\n')
    progress('RESULT v22/frozen CPU EC owner prepared; original train audio collection verified, eleven tests PASS; evidence='+str(dest/'receipt.json'))
    checkpoint('v22 prepare original train clean latent owner',
        'Verify and submit the sole partition-21 EC CPU owner; monitor original blend; prepare remaining unique train partitions and matched GPU profile.',
        [dest,folder,'docs/v22/RECONCILE_v22.md'])
    print(json.dumps(dict(status=record['status'],folder=str(folder),worker_seconds=worker_seconds)),flush=True)


if __name__ == '__main__':
    main()
