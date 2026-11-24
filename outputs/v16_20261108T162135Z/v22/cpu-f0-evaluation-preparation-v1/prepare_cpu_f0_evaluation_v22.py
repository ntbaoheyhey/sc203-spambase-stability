"""Certify CPU final-plan compatibility before either scientific evaluator runs."""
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
    documents = reenter()
    root = BASE.parent
    prior = BASE / 'f0-eval-check-r1-v22'
    source = root / 'v22/f0-evaluation-runtime-recovery-v1/package'
    original = read(pin(prior / 'inputs.json')['path'])
    parent = read(pin(prior / 'spec.json')['path'])
    certificate = read(pin(prior / 'collected/f0-eval-transport-bootstrap/result.json')['path'])
    assert certificate['status'] == 'PASS_PINNED_F0_FINAL_TRANSPORT' and certificate['tests'] == 98
    assert certificate['source_hashes'] == original['source_hashes']
    dest = root / 'v22/cpu-f0-evaluation-preparation-v1'
    name = 'f0-eval-cpu-check-v22'
    assert not dest.exists() and not (BASE / name).exists()
    assert not any(name in row['ref'] for row in read(BASE / 'kaggle-runs.json')['runs'])
    progress('PRE-STEP v22/CPU F0 evaluation certification: authority=v22 2/5b/5e; '
             'duplicate check=original 98-test certificate retained, new CPU plan validation only; '
             'account=lquangnhtt/CPU/GPU=0. Preserve all numerical renderers, metrics and gates; '
             'certify both original GPU and complete CPU recovery bindings with original seal fault tests.')
    dest.mkdir(parents=True, exist_ok=False)
    package = dest / 'package'
    files = {}
    for relative, digest in original['source_hashes'].items():
        old = source / relative
        assert pin(old)['sha256'] == digest
        target = package / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(old, target)
        files[relative] = str(target)
    changed = 'sonic_panel/dft_f0.py'
    shutil.copyfile('src/' + changed, package / changed)
    additions = {
        'sonic_panel/cpu_f0_budget.py': 'src/sonic_panel/cpu_f0_budget.py',
        'sonic_panel/f0_plan_validation.py': 'src/sonic_panel/f0_plan_validation.py',
        'cpu_f0_budget_v22.py': '.qa/v21/scripts/cpu_f0_budget_v22.py',
        'test_cpu_f0_budget_v22.py': '.qa/v21/scripts/test_cpu_f0_budget_v22.py',
        'test_cpu_f0_evaluation_v22.py': '.qa/v21/scripts/test_cpu_f0_evaluation_v22.py',
    }
    for relative, path in additions.items():
        assert relative not in files
        target = package / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
        files[relative] = str(target)
    assert sha(package / 'sonic_panel/cpu_f0_budget.py') == sha(package / 'cpu_f0_budget_v22.py')
    hashes = {relative: sha(path) for relative, path in files.items()}
    assert {relative for relative, digest in original['source_hashes'].items() if hashes[relative] != digest} == {changed}
    old_text = (source / changed).read_text()
    expected = old_text.replace('from sonic_panel.paired_decoder_training import validate_matched_plans\n    validate_matched_plans(plans)',
                               'from sonic_panel.f0_plan_validation import validate_evaluation_training_plans\n    validate_evaluation_training_plans(plans)')
    assert expected != old_text and (package / changed).read_text() == expected
    modules = original['test_modules'] + ['test_cpu_f0_evaluation_v22.CPUFinalEvaluationTests']
    runner = package / 'verify_cpu_evaluation_tests.py'
    runner.write_text('import sys,unittest,json\nfrom pathlib import Path\n'
        'sys.path.insert(0,str(Path.cwd()))\n'
        'suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(n) for n in ' + repr(modules) + ')\n'
        'result=unittest.TextTestRunner(verbosity=2).run(suite)\n'
        'assert result.wasSuccessful() and result.testsRun==106\n'
        'from sonic_panel.f0_plan_validation import validate_evaluation_training_plans\n'
        'plans=json.loads(Path(sys.argv[1]).read_text())\n'
        'budgets=validate_evaluation_training_plans(plans)\n'
        'assert all(b["full_session_t4_seconds"]==0 for b in budgets.values())\n'
        'print("ORIGINAL_COMMITTED_CPU_PLANS_PASS")\n')
    subprocess.run(['python3', '-m', 'py_compile', str(runner), *files.values()], check=True)
    plans_pin = pin(root / 'v22/cpu-f0-launch-binding-v1/matched-plans.json')
    tested = subprocess.run([str(Path('.qa/v14-device/bin/python').absolute()), '-I', str(runner.absolute()),
                             str(Path(plans_pin['path']).absolute())], cwd=package,
                            text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (dest / 'tests.redacted.log').write_text(tested.stdout.replace(str(Path.home()), '<HOME>'))
    assert tested.returncode == 0, tested.stdout[-5000:]
    spec = dict(original, source_hashes=hashes, original_source_hashes=original['source_hashes'],
                expected_tests=106, test_modules=modules, cpu_plans=plans_pin,
                change='CPU training-plan provenance dispatch only; all numerical code unchanged')
    files[plans_pin['path']] = plans_pin['path']
    entry = ('import io,time,unittest,hashlib\nstarted=time.monotonic()\n'
             'spec=bundle["spec"]\nassert not Path("STOP").exists()\n'
             'for name,digest in spec["source_hashes"].items():\n'
             ' assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest\n'
             'from offline_bootstrap_worker import main as bootstrap\nbootstrap(spec["offline_bootstrap"])\n'
             'suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(n) for n in spec["test_modules"])\n'
             'log=io.StringIO()\nchecked=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)\n'
             'out=Path("cpu-f0-evaluation-bootstrap");out.mkdir(exist_ok=False)\n'
             '(out/"tests.log").write_text(log.getvalue())\n'
             'assert checked.wasSuccessful() and checked.testsRun==spec["expected_tests"]\n'
             'from sonic_panel.fgd_contracts import pinned_json\n'
             'from sonic_panel.f0_plan_validation import validate_evaluation_training_plans\n'
             'budgets=validate_evaluation_training_plans(pinned_json(spec["cpu_plans"]))\n'
             'record=dict(status="PASS_PINNED_CPU_F0_EVALUATION",tests=checked.testsRun,'
             'source_hashes=spec["source_hashes"],cpu_plans=spec["cpu_plans"],budgets=budgets,'
             'runtime=json.loads(Path("offline-bootstrap/result.json").read_text())["runtime"],'
             'wall_seconds=time.monotonic()-started,model_calls=0,metric_calls=0,real_audio=False,gpu_hours=0)\n'
             '(out/"result.json").write_text(json.dumps(record,indent=2)+"\\n")\n'
             'print(json.dumps(dict(status=record["status"],tests=record["tests"])),flush=True)')
    folder = pack(name, parent['account'], files, entry, spec,
                  timeout=parent['timeout_s'], datasets=parent['datasets'])
    record = dict(utc=utc(), status='PREPARED_CPU_F0_EVALUATION_COMPATIBILITY', documents=documents,
                  folder=str(folder), original_certificate=pin(prior / 'collected/f0-eval-transport-bootstrap/result.json'),
                  source_hashes=hashes, changed_original_sources=[changed], local_tests=106,
                  cpu_plans=plans_pin, numerical_modules_changed=False, metric_calls=0, model_calls=0, new_jobs=0, gpu_hours=0)
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    doc = Path('docs/v22/DFT_DESIGN.md')
    with doc.open('a') as stream:
        stream.write('\n## ' + record['utc'] + ' — CPU final-plan evaluation compatibility\n\n'
            'The original DFT binding validator accepted GPU plans only. A new dispatch first validates '
            'the original GPU ancestry, then the already-certified matched CPU recovery contract. Partial '
            'training, altered recipes, mixed devices, changed seals and runtime mismatches still reject. '
            'The original 98 regression tests plus eight CPU boundary cases pass locally. Numerical '
            'rendering, scoring and gate functions are unchanged. Pinned remote certification and '
            'complete final checkpoints remain required. Evidence: `' + str(dest / 'receipt.json') + '`.\n')
    progress('RESULT v22/CPU F0 evaluation compatibility: 106 packaged tests and original committed CPU plans PASS; '
             'evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 prepare CPU final-checkpoint evaluation compatibility',
               'Submit unique f0-eval-cpu-check-v22 CPU certification, then collect once. Monitor original '
               'FGD/DFT CPU recovery and Pareto owners; measure evaluation native inputs before scientific launch.',
               [dest, folder, doc, 'src/sonic_panel/dft_f0.py', 'src/sonic_panel/cpu_f0_budget.py',
                'src/sonic_panel/f0_plan_validation.py'])
    print(json.dumps(dict(status=record['status'], folder=str(folder), receipt=str(dest / 'receipt.json'))), flush=True)


if __name__ == '__main__':
    main()
