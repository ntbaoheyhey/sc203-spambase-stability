"""Bind every remaining frozen train partition once, retaining original shard owners."""
import ast
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'src']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc
from pack_job import BASE, pack
from sonic_panel.fgd_train_shards import validate_partition


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
    return dict(path=str(path), sha256=sha(path))


def main():
    reenter()
    root = BASE.parent
    dest = root / 'v22/train-audio-reuse-preparation-v1'
    assert not dest.exists()
    original = BASE / 'train-audio-p21-v22'
    spec0 = read(original / 'inputs.json')
    layout = read(spec0['cache']['layout']['path'])
    manifest = read(spec0['cache']['manifest']['path'])
    expected = read(spec0['cache']['expected_lfs']['path'])
    parts = [part for part in layout['partitions'] if part['reuse_shards']]
    assert len(parts) == 18
    tests = Path('.qa/v21/train-reuse-tests.log').read_text()
    assert 'Ran 29 tests' in tests and tests.rstrip().endswith('OK')
    code = [ast.parse(Path('.qa/v21/scripts/' + name).read_text()) for name in
            ('train_partition_audio_v22.py', 'train_partition_audio_reuse_v22.py')]
    functions = [{n.name: ast.dump(n, include_attributes=False) for n in tree.body if isinstance(n, ast.FunctionDef)} for tree in code]
    assert all(functions[0][name] == functions[1][name] for name in ('write_new', 'download_new_shard'))
    progress('PRE-STEP v22/bind remaining original-reuse train partitions: authority=v22 section 2/amendment-2/section 5e; duplicate check=all frozen partitions and original shard owners, existing p03/p04/p21 preserved, no prepared or submitted owner for the remaining eighteen; accounts=five previously bootstrapped SC203 profiles, CPU/GPU=0. Original mounts cannot become downloads; private recipient verification remains required before submission.')
    dest.mkdir(parents=True, exist_ok=False)
    package = dest / 'package'
    original_package = root / 'v22/train-audio-part21-preparation-v2/package'
    files = {name: str(original_package / name) for name in spec0['source_hashes']}
    files.update({name: '.qa/v21/scripts/' + name for name in
                  ('train_partition_audio_reuse_v22.py', 'test_train_partition_reuse_v22.py')})
    assert all(sha(files[name]) == digest for name, digest in spec0['source_hashes'].items())
    for name, source in files.items():
        target = package / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    subprocess.run(['python3', '-m', 'py_compile', *[str(package / name) for name in files if name.endswith('.py')]], check=True)
    (dest / 'tests.redacted.log').write_text(tests.replace(str(Path.home()), '<HOME>'))
    accounts = {'mnhcutephoomaique': 'mnh', 'vientaifjs': 'vien', 'tietietie': 'tiet', 'aajayagh': 'aaj', 'lquangnhtt': 'lq'}
    counts = {name: 0 for name in accounts}
    owners = {owner['name']: owner for owner in layout['retained_owners']}
    jobs = []
    for part in parts:
        validate_partition(layout, manifest, expected, part['index'])
        retained = [owners[name] for name in sorted({layout['reuse_shards'][s]['owner'] for s in part['reuse_shards']})]
        account = min(accounts, key=lambda name: (counts[name], sum(o['account'] != name for o in retained), name))
        counts[account] += 1
        bootstrap = BASE / ('bootstrap-cache-v2-' + accounts[account])
        runtime = bootstrap / 'collected/offline-bootstrap/result.json'
        assert read(runtime)['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP'
        assert read(runtime)['target_account'] == account
        name = 'train-audio-p%02d-v22' % part['index']
        assert not (BASE / name).exists()
        spec = copy.deepcopy(spec0)
        spec.update(account=account, expected_download_bytes=part['expected_new_download_bytes'],
                    max_download_bytes=part['expected_new_download_bytes'], expected_tests=29,
                    offline_bootstrap=read(bootstrap / 'inputs.json')['offline_bootstrap'])
        spec['cache']['partition'] = part['index']
        spec['test_modules'].append('test_train_partition_reuse_v22')
        spec['source_hashes'] = {name: sha(path) for name, path in files.items()}
        refs = [owner['ref'] for owner in retained]
        datasets = list(dict.fromkeys([read(root / 'v22/binary-evidence-transport-v1/manifest.json')['dataset'],
                                       *read(bootstrap / 'spec.json')['datasets']]))
        entry = 'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\nsys.path.insert(0,"tests/v21")\nfrom train_partition_audio_reuse_v22 import main\nmain(bundle["spec"])'
        folder = pack(name, account, files, entry, spec, timeout=7200, datasets=datasets, kernels=refs)
        assert len(read(folder / 'spec.json')['title']) <= 50
        job = dict(account=account, folder=str(folder), partition=part['index'], source_refs=refs,
                   datasets=datasets, sources=len(part['source_ids']), samples=len(part['sample_ids']),
                   expected_download_bytes=part['expected_new_download_bytes'], reused_shards=len(part['reuse_shards']),
                   private_input_verification_required=True, runtime=pin(runtime))
        plan = dest / ('part-%02d.json' % part['index'])
        plan.write_text(json.dumps(dict(jobs=[job], private_only=True, layout=spec['cache']['layout']), indent=2) + '\n')
        job['access_plan'] = str(plan)
        jobs.append(job)
    record = dict(utc=utc(), status='PREPARED_ALL_REMAINING_UNIQUE_TRAIN_PARTITIONS', jobs=jobs,
                  accounts=counts, tests=29, source_hashes=spec['source_hashes'],
                  measured_original=pin(original / 'collected/train-audio-owner/result.json'),
                  source_and_shard_ownership='Unchanged frozen 21-part layout; p03/p04/p21 remain original owners',
                  new_jobs=0, metric_calls=0, gpu_hours=0, mac_audio_download_bytes=0,
                  max_worker_seconds=5400, session_seconds=7200)
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    shutil.copyfile('.qa/v21/scripts/build_train_reuse_v22.py', dest / 'build_train_reuse_v22.py')
    progress('RESULT v22/all remaining eighteen unique train-audio partitions prepared; 29 synthetic tests PASS, original download function unchanged, whole-source/shard ownership retained; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 prepare original-reuse train cache owners',
               'Verify binary dataset recipient access and each original source plan; dispatch unique train-cache owners only after PASS; monitor original blend/EC; prepare matched GPU profile.',
               [dest, *[job['folder'] for job in jobs]])
    print(json.dumps({'status': record['status'], 'jobs': len(jobs), 'accounts': counts}), flush=True)


if __name__ == '__main__':
    main()
