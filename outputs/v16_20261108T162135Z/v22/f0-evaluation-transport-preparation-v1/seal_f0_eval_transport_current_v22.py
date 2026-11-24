"""Finish inherited F0 transport preparation without scientific execution."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', '.qa/v21/scripts']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from f0_eval_transport_v22 import partition_sources


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
    return dict(path=str(path), sha256=sha(path))


def main():
    documents = reenter()
    root = Path('outputs/v16_20261108T162135Z')
    base = root / 'v20b'
    dest = root / 'v22/f0-evaluation-transport-preparation-v1'
    assert not dest.exists()
    profile_pin = pin(base / 'f0-eval-cpu-v22/collected/f0-eval-cpu-profile/result.json')
    profile_collection = pin(base / 'f0-eval-cpu-v22/metadata-collection.json')
    profile = read(profile_pin['path'])
    assert any(p['path'] == profile_pin['path'] and p['sha256'] == profile_pin['sha256']
               for p in read(profile_collection['path'])['files'])
    ownership_pin = pin(root / 'v21/baseline-score-parts-v1/ownership.json')
    ownership = read(ownership_pin['path'])
    manifest_pin = ownership['manifest']
    assert pin(manifest_pin['path']) == manifest_pin
    original_owners = [dict(name=job['name'], account=job['account'], sources=job['source_ids'])
                       for job in ownership['jobs']]
    pilot_folder = base / 'baseline-score-dev-pilot'
    pilot_spec = read(pin(pilot_folder / 'spec.json')['path'])
    original_owners.append(dict(name=pilot_folder.name, account=pilot_spec['account'],
                               sources=ownership['pilot']['source_ids']))
    progress('PRE-STEP v22/seal inherited final-checkpoint transport: authority=v22 sections 2/5b/5e; '
             'duplicate check=original CPU profile collection and complete source ownership, '
             'no F0 render/scoring submission; account=none/GPU=0. Finish the inherited 17:16 '
             'preparation using exact numerical renderers and sealed Cv. Only synthetic tests '
             'and metadata partitioning; final checkpoints and actual mounted setup remain required.')
    dest.mkdir(parents=True, exist_ok=False)
    package = dest / 'package'
    original_package = root / 'v22/f0-eval-cpu-profile-preparation-v2/package'
    original_hashes = profile['source_hashes']
    for name, digest in original_hashes.items():
        source = original_package / name
        assert pin(source)['sha256'] == digest
        target = package / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    # The only shared-module change is an optional explicit native owner path.
    # Legacy callers still reject multiple matching mounts; numerical code is unchanged.
    shutil.copyfile('src/sonic_panel/fgd_f0_assets.py', package / 'sonic_panel/fgd_f0_assets.py')
    for name in ('f0_eval_transport_v22.py', 'test_f0_eval_transport_v22.py'):
        shutil.copyfile(Path('.qa/v21/scripts') / name, package / name)
    sources = {str(p.relative_to(package)): sha(p) for p in package.rglob('*') if p.is_file()}
    assert {name for name, digest in original_hashes.items() if sources[name] != digest} == {
        'sonic_panel/fgd_f0_assets.py'}
    modules = ['tests.v21.test_fgd_f0_assets', 'tests.v21.test_fgd_f0_render',
               'tests.v21.test_fgd_f0_scoring', 'tests.v21.test_fgd_f0_bindings',
               'tests.v22.test_dft_f0_execution', 'tests.v22.test_dft_f0',
               'tests.v22.test_paired_decoder_training', 'test_f0_eval_transport_v22']
    subprocess.run(['python3', '-m', 'py_compile', *[str(package / n) for n in sources if n.endswith('.py')]], check=True)
    env = dict(os.environ, PYTHONPATH=str(package.absolute()))
    command = [str(Path('.qa/v14-device/bin/python').absolute()), '-m', 'unittest', *modules, '-v']
    checked = subprocess.run(command, cwd=package, env=env, text=True,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (dest / 'tests.redacted.log').write_text(checked.stdout.replace(str(Path.home()), '<HOME>'))
    assert checked.returncode == 0, checked.stdout[-4000:]
    plan = partition_sources(read(manifest_pin['path']), original_owners, profile)
    plan.update(manifest=manifest_pin, original_ownership=ownership_pin, original_profile=profile_pin)
    (dest / 'whole-source-plan.json').write_text(json.dumps(plan, indent=2) + '\n')
    record = dict(utc=utc(), status='PREPARED_F0_FINAL_TRANSPORT_AND_COMPLETE_SOURCE_PLAN',
                  documents=documents, profile=profile_pin, profile_collection=profile_collection,
                  sources=64, samples=448, partitions=len(plan['jobs']), arms=plan['arms'],
                  source_hashes=sources, test_modules=modules, local_tests='PASS',
                  pinned_remote_certification='PENDING_BEFORE_SCIENTIFIC_EXECUTION',
                  whole_source_plan=dict(path=str(dest / 'whole-source-plan.json'),
                                         sha256=sha(dest / 'whole-source-plan.json')),
                  actual_mounted_setup='UNMEASURED; MUST FIT BEFORE LAUNCH',
                  numerical_modules_changed=False, native_owner_lookup_only=True,
                  model_calls=0, metric_calls=0, training_steps=0, new_jobs=0, gpu_hours=0)
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    doc = Path('docs/v22/DFT_DESIGN.md')
    with doc.open('a') as stream:
        stream.write('\n## ' + record['utc'] + ' — final-only evaluation transport and whole-source plan\n\n'
                     'The original full-length CPU profile is COMPLETE and collected. Its synthetic timings '
                     'are reused to partition all 64 train-dev sources into ' + str(len(plan['jobs'])) +
                     ' whole-source groups per arm, preserving original baseline ownership. The inherited '
                     'checkpoint transport rejects partial/wrong-arm/wrong-step checkpoints, changed hashes, '
                     'foreign owners and unsafe paths. Existing Cv scores stay at their original sealed owners. '
                     'Original numerical renderers and gates are unchanged. Local packaged integration tests PASS; '
                     'remote contracts, real mounted setup, final pilot receipts and private asset access still '
                     'precede scientific evaluation. No quality result is inferred. Evidence: `' +
                     str(dest / 'receipt.json') + '`.\n')
    reconcile = Path('docs/v22/RECONCILE_v22.md')
    text = reconcile.read_text()
    table = '\n'.join(line for line in text.rsplit('## ', 1)[1].splitlines() if line.startswith('|'))
    table = table.replace('| v22 CPU evaluation timing and full-source partition binding | IN PROGRESS |',
                          '| v22 CPU timing and whole-source plan | DONE (PREPARATION; FINAL BINDINGS PENDING) |')
    table = table.replace('`' + str(base / 'f0-eval-cpu-v22/submission.json') + '`',
                          '`' + str(dest / 'receipt.json') + '`')
    table = table.replace('IN PROGRESS (ORIGINAL SECOND OWNER)', 'IN PROGRESS (SECOND OWNER COLLECTED)')
    with reconcile.open('a') as stream:
        stream.write('\n## ' + record['utc'] + ' — inherited evaluation preparation completed\n\n' + table +
                     '\n\nOriginal paired pilots remain in progress. Original CPU timing and second Pareto '
                     'collection are reused; no scientific or authorization replay. Next: bind final-checkpoint '
                     'evaluation after its independent prerequisites and continue the registered serial Pareto owners.\n')
    progress('RESULT v22/F0 evaluation transport preparation: packaged tests PASS; ' + str(len(plan['jobs'])) +
             ' complete-source groups per arm; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 finish inherited F0 evaluation transport preparation',
               'Observe original FGD/DFT pilots; prepare final-checkpoint evaluation runtime and native-owner '
               'bindings. Continue the next registered serial Pareto owner from the second collected result.',
               [dest, doc, reconcile, 'src/sonic_panel/fgd_f0_assets.py'])
    print(json.dumps(dict(status=record['status'], receipt=str(dest / 'receipt.json'),
                          partitions=len(plan['jobs']))), flush=True)


if __name__ == '__main__':
    main()
