"""Finish inherited native-dev profiler; serialize only code/metadata on Mac."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import BASE, pack


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
    return dict(path=str(path), sha256=sha(path))


def main():
    docs = reenter()
    root = BASE.parent
    name = 'f0-dev-io-v23'
    dest = root / 'v23/native-dev-io-preparation-v1'
    assert not (dest / 'receipt.json').exists() and not (BASE / name).exists()
    assert not any(name in r['ref'] for r in read(BASE / 'kaggle-runs.json')['runs'])
    original = read(pin(BASE / 'f0-eval-cpu-check-v22/inputs.json')['path'])
    certificate_pin = pin(BASE / 'f0-eval-cpu-check-v22/collected/cpu-f0-evaluation-bootstrap/result.json')
    certificate = read(certificate_pin['path'])
    assert certificate['status'] == 'PASS_PINNED_CPU_F0_EVALUATION' and certificate['tests'] == 106
    assert certificate['source_hashes'] == original['source_hashes']
    model_profile = read(pin(BASE / 'f0-profile-v22/inputs.json')['path'])
    parent = read(pin(BASE / 'f0-eval-cpu-v22/spec.json')['path'])
    blend = read(pin(BASE / 'blend-dev-source-03-v22/inputs.json')['path'])
    plan_pin = pin(root / 'v22/f0-evaluation-transport-preparation-v1/whole-source-plan.json')
    plan = read(plan_pin['path'])
    manifest_pin = pin(blend['manifest']['path'])
    assert manifest_pin == blend['manifest'] == plan['manifest']
    manifest = read(manifest_pin['path'])
    lfs_pin = pin(root / 'v21/fgd-lfs-v2/expected.json')
    source = root / 'v22/cpu-f0-evaluation-preparation-v1/package'
    dest.mkdir(parents=True, exist_ok=True)
    package = dest / 'package'
    files = {}
    for relative, digest in original['source_hashes'].items():
        old = source / relative
        assert pin(old)['sha256'] == digest
        target = package / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(old, target)
        files[relative] = str(target)
    changed = 'sonic_panel/fgd_f0_assets.py'
    shutil.copyfile('src/' + changed, package / changed)
    for filename in ['f0_dev_io_worker_v22.py', 'test_f0_dev_io_profile_v22.py']:
        target = package / filename
        shutil.copyfile(Path('.qa/v21/scripts') / filename, target)
        files[filename] = str(target)
    hashes = {key: sha(path) for key, path in files.items()}
    assert {k for k, v in original['source_hashes'].items() if hashes[k] != v} == {changed}
    refs = set()
    resolved_refs = {}
    groups = []
    for job in plan['jobs']:
        baseline = read(pin(BASE / job['original_baseline_owner'] / 'inputs.json')['path'])
        assert baseline['manifest_sha256'] == manifest_pin['sha256']
        selected = [r for r in manifest['rows'] if r['id'] in job['sample_ids']]
        assert {r['id'] for r in selected} == set(job['sample_ids'])
        group = dict(index=job['index'], rows=selected)
        for key in ['audio_results', 'generated_results']:
            group[key] = []
            for item in baseline[key]:
                assert pin(item['path']) == item
                parts = Path(item['path']).parts
                owner = BASE / parts[parts.index('v20b') + 1]
                meta = read(pin(owner / 'spec.json')['path'])
                identity = read(pin(owner / 'submission.json')['path'])
                actual_ref = identity['ref'].removeprefix('/code/')
                assert identity['kernel_id'] and identity['version'] == 1
                assert actual_ref.split('/')[0] in {'aajayagh', 'lquangnhtt', 'sirvesta128',
                       'mnhcutephoomaique', 'vientaifjs', 'tietietie', 'cementtttt', 'tnpham1710'}
                refs.add(actual_ref)
                resolved_refs[str(owner)] = dict(submitted_ref=actual_ref, prepared_ref=meta['ref'],
                                                identity=pin(owner / 'submission.json'))
                group[key].append(dict(item, owner_ref=actual_ref))
        groups.append(group)
    metadata_pin = pin(blend['metadata_certification']['path'])
    assert metadata_pin == blend['metadata_certification']
    spec = dict(account=parent['account'], source_hashes=hashes,
                original_source_hashes=original['source_hashes'],
                offline_bootstrap=original['offline_bootstrap'],
                phase_r_audit=model_profile['phase_r_audit'], phase_r_analysis=model_profile['phase_r_analysis'],
                manifest=manifest_pin, lfs_manifest=lfs_pin, dataset_revision=manifest['dataset_revision'],
                whole_source_plan=plan_pin, groups=groups, baseline_owners=blend['baseline_owners'],
                metadata_certification=metadata_pin, model_files=model_profile['model_files'],
                original_cpu_evaluation_certificate=certificate_pin,
                expected_tests=112, test_modules=original['test_modules'] + ['test_f0_dev_io_profile_v22'],
                deadline_seconds=10500, model_calls=0, metric_calls=0, training_steps=0,
                fresh_test=False, selection=False)
    # Original causal/baseline metadata are restored on Kaggle from certified bytes.
    for item in [manifest_pin, lfs_pin, plan_pin, metadata_pin, certificate_pin]:
        files[item['path']] = item['path']
    entry = ('import time,io,unittest\nsession_started=time.monotonic()\n'
             'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\n'
             'spec=bundle["spec"]\n'
             'suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(n) for n in spec["test_modules"])\n'
             'log=io.StringIO()\nchecked=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)\n'
             'Path("native-dev-tests.log").write_text(log.getvalue())\n'
             'assert checked.wasSuccessful() and checked.testsRun==spec["expected_tests"]\n'
             'from f0_dev_io_worker_v22 import main\nmain(spec,session_started)')
    folder = pack(name, spec['account'], files, entry, spec, timeout=10800,
                  datasets=parent['datasets'], kernels=sorted(refs))
    access = dict(jobs=[dict(account=spec['account'], folder=str(folder), source_refs=sorted(refs),
                            datasets=parent['datasets'])], private_only=True, metric_calls=0)
    (dest / 'access-plan.json').write_text(json.dumps(access, indent=2) + '\n')
    record = dict(utc=utc(), status='PREPARED_NATIVE_DEV_IO_ONLY', documents=docs, folder=str(folder),
                  source_hashes=hashes, changed_original_sources=[changed], expected_remote_tests=112,
                  local_tests_executed=False, original_certificate=certificate_pin,
                  whole_source_plan=plan_pin, sources=64, samples=448, groups=len(groups),
                  original_submitted_refs=resolved_refs,
                  scientific_render_guards_preserved=True, audio_downloads=0, model_calls=0,
                  metric_calls=0, gpu_hours=0, new_jobs=0)
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    progress('RESULT v23/native-dev profiler prepared; no local tests/audio/model work; evidence=' + str(dest / 'receipt.json'))
    doc = Path('docs/v23/RECONCILE_v23.md')
    with doc.open('a') as stream:
        stream.write('\n## ' + record['utc'] + ' — native-dev evaluation I/O prepared\n\n'
                     'Inherited profiler is bound to all 64 train-dev sources and 19 original whole-source groups. '
                     'The unchanged scientific entry still checks final weights before mounted audio; the separate '
                     'I/O path has no model/metric interface. Run 112 contracts and original-byte timing on Kaggle '
                     'after private-input verification. No new job submitted here. Evidence: `' + str(dest / 'receipt.json') + '`.\n')
    checkpoint('v23 prepare native-dev I/O certification on Kaggle',
               'Verify original private native-dev input access, then submit unique f0-dev-io-v23 CPU job once. '
               'Collect original sampler/CPU pilots when terminal; no GPU recovery before W.1 pass; F1/F2 gated.',
               [dest, folder, doc, 'src/sonic_panel/fgd_f0_assets.py'])
    print(json.dumps(dict(folder=str(folder), receipt=str(dest / 'receipt.json'))), flush=True)


if __name__ == '__main__':
    main()
