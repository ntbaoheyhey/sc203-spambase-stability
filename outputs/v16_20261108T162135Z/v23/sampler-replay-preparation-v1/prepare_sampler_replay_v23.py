"""Orchestrate one Kaggle CPU exact replay from immutable original code and pins."""
import ast
import base64
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zlib

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import BASE, pack


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
    return dict(path=str(path), sha256=sha(path))


def bundle(folder):
    meta = read(pin(folder / 'spec.json')['path'])
    assert pin(meta['script'])['sha256'] == meta['script_sha256']
    tree = ast.parse(Path(meta['script']).read_text())
    encoded, = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
                and isinstance(n.func, ast.Attribute) and n.func.attr == 'b64decode']
    value = json.loads(zlib.decompress(base64.b64decode(encoded)))
    assert value['spec'] == read(pin(folder / 'inputs.json')['path'])
    return meta, value


def main():
    docs = reenter()
    name = 'f0-sampler-v23'
    dest = BASE.parent / 'v23/sampler-replay-preparation-v1'
    assert not dest.exists() and not (BASE / name).exists()
    assert not any(name in row['ref'] for row in read(BASE / 'kaggle-runs.json')['runs'])
    progress('PRE-STEP v23/W.1 exact sampler and W.2 prepared-window export: authority=AUTHORIZATION.md v23 W.1/W.2/W.6; '
             'duplicate check=original failed GPU IDs, running CPU IDs and unique new diagnostic name; '
             'account=lquangnhtt CPU/GPU=0. Mac edits/serializes code and JSON only; all replay, tests, '
             'audio/window processing and EC packaging execute on Kaggle. No new encoder, metric or training call.')
    meta, original = bundle(BASE / 'fgd-f0-oracle-v22')
    other_meta, other = bundle(BASE / 'dft-f0-oracle-v22')
    assert original['files'] == other['files']
    assert meta['kernels'] == other_meta['kernels'] and meta['datasets'] == other_meta['datasets']
    originals = {'FGD': original['spec'], 'DFT': other['spec']}
    assert originals['FGD']['oracle']['training'] == originals['DFT']['oracle']['training']
    dest.mkdir(parents=True, exist_ok=False)
    package = dest / 'package'
    files = {}
    for name_in, body in original['files'].items():
        path = package / name_in
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body)
        files[name_in] = str(path)
    manifest = originals['FGD']['oracle']['train_manifest']
    assert pin(manifest['path']) == manifest
    assert manifest['path'] not in files
    files[manifest['path']] = manifest['path']
    for filename in ('f0_sampler_replay_v23.py', 'test_f0_sampler_replay_v23.py'):
        path = package / filename
        shutil.copyfile(Path('.qa/v21/scripts') / filename, path)
        files[filename] = str(path)
    hashes = {key: sha(path) for key, path in files.items()}
    identities = {}
    for n in ('fgd-f0-oracle-v22', 'dft-f0-oracle-v22', 'fgd-f0-cpu-r1-v22', 'dft-f0-cpu-r1-v22'):
        identities[n] = {key: pin(BASE / n / key) for key in ('spec.json', 'inputs.json', 'submission.json')}
    spec = dict(account=meta['account'], originals=originals, original_submission_pins=identities,
                offline_bootstrap=original['spec']['offline_bootstrap'], source_hashes=hashes,
                expected_tests=9, deadline_seconds=7000, purpose='W.1 exact sampler; W.2 same-byte prepared windows and EC only',
                model_calls=0, metric_calls=0, training_steps=0, gpu_hours=0)
    datasets = [d for d in meta['datasets'] if not d.endswith('/sc203-frozen-assets-20261106')]
    assert len(datasets) == len(meta['datasets']) - 1
    entry = ('import time\nsession_started=time.monotonic()\n'
             'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\n'
             'from f0_sampler_replay_v23 import main\nmain(bundle["spec"],session_started)')
    folder = pack(name, meta['account'], files, entry, spec, timeout=7200,
                  datasets=datasets, kernels=meta['kernels'])
    record = dict(utc=utc(), status='PREPARED_EXACT_SAMPLER_CPU_DIAGNOSTIC', documents=docs,
                  folder=str(folder), originals=identities, source_hashes=hashes,
                  original_sampler_and_loader_unchanged=True, new_source_files=['f0_sampler_replay_v23.py', 'test_f0_sampler_replay_v23.py'],
                  native_per_window_hash_checks=True, expected_arm_steps=77, batch_size=4,
                  unique_scheduled_windows=308, total_arm_window_loads=616,
                  expected_tests=9, tests_executed_locally=False, gpu_hours=0, new_jobs=0,
                  byte_transfer_to_mac=0, scientific_gate_result=None)
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    doc = Path('docs/v23/RECONCILE_v23.md')
    with doc.open('a') as stream:
        stream.write('\n## ' + record['utc'] + ' — original-schedule diagnostic prepared\n\n'
                     'W.1 is IN PROGRESS: one model-free CPU bundle reuses the exact original sampler and loader '
                     'for both 77-step arms (308 windows each), with explicit hop-2048 bounds and paired byte traces. '
                     'Existing loader already rejects invalid offset/length and latent/audio shape mismatches; '
                     'no indexing bug or CUDA cause is inferred. Nine new boundary tests run only on Kaggle. '
                     'The same job prepares W.2 windows and copies original full EC/sigma bytes remotely; '
                     'private dataset creation and mounted-hash verification remain pending. Original CPU pilots '
                     'and the active third-Pareto collector are preserved. Evidence: `' + str(dest / 'receipt.json') + '`.\n')
    progress('RESULT v23/W.1 immutable CPU diagnostic prepared; evidence=' + str(dest / 'receipt.json') +
             '; original science unchanged, no local tests/audio/analysis, no new job yet.')
    checkpoint('v23 prepare exact F0 sampler replay on Kaggle',
               'Submit f0-sampler-v23 once after re-entry and serialized account access. Preserve original CPU pilots '
               'and Pareto collector. W.1 must pass before GPU recovery; W.2 dataset and v23 research remain.',
               [dest, folder, doc])
    print(json.dumps(dict(folder=str(folder), receipt=str(dest / 'receipt.json'))), flush=True)


if __name__ == '__main__':
    main()
