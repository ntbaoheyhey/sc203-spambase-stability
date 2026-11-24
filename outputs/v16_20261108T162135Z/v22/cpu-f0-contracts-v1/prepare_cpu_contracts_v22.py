"""Prepare explicit CPU execution adapters while retaining the GPU originals."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, reenter, sha, utc


def main():
    docs = reenter()
    root = Path('outputs/v16_20261108T162135Z')
    dest = root / 'v22/cpu-f0-contracts-v1'
    assert not dest.exists()
    progress('PRE-STEP v22/CPU execution adapter: authority=v22 2/5b/5e; duplicate check=original '
             'GPU attempts terminal, CPU timing original running, no CPU training recovery identity; '
             'account=none/GPU=0. New local contracts only; retain original numerical modules and recipe.')
    original_path = root / 'v22/paired-f0-launch-binding-v2/package/paired_oracle_worker_v22.py'
    original = original_path.read_text()
    spec = read(root / 'v20b/fgd-f0-oracle-v22/inputs.json')['oracle']
    assert sha(original_path) == spec['source_hashes']['paired_oracle_worker_v22.py']
    source = original
    replacements = [
        ("bootstrap['status'] != 'PASS_SYNTHETIC_PAIRED_F0_CONTRACTS'", "bootstrap['status'] != 'PASS_SYNTHETIC_PAIRED_CPU_F0_CONTRACTS'"),
        ('from sonic_panel.fgd_budget import validate_f0_devices, training_step_fits',
         'from sonic_panel.fgd_budget import training_step_fits\n    from cpu_f0_budget_v22 import validate_cpu_devices'),
        ('from sonic_panel.paired_decoder_training import validate_matched_plans',
         'from cpu_f0_budget_v22 import validate_cpu_matched_plans'),
        ('budget = validate_matched_plans(plans)[arm]', 'budget = validate_cpu_matched_plans(plans)[arm]'),
        ("    if not torch.cuda.is_available():\n        raise RuntimeError('Profiled T4 allocation absent')\n    allocation = validate_f0_devices(budget, [torch.cuda.get_device_name(i)\n        for i in range(torch.cuda.device_count())])",
         "    torch.set_num_threads(2)\n    allocation = validate_cpu_devices(budget, torch.cuda.is_available(), torch.get_num_threads())"),
        ("    torch.cuda.manual_seed_all(config['seed'])\n", ''),
        (".to('cuda')", ".to('cpu')"),
        ('cuda_rng=torch.cuda.get_rng_state_all()', 'cuda_rng=[]'),
        ('# Every guard above precedes any GPU allocation.', '# Every guard above precedes CPU model loading; no GPU is allocated.'),
        ("accounting_basis='allocated devices; reconcile final remote session log'", "accounting_basis='CPU recovery; prior GPU attempts retained separately'")]
    for before, after in replacements:
        assert before in source, before
        source = source.replace(before, after)
    assert source.count('torch.cuda.') == 1 and ".to('cuda')" not in source
    worker = Path('.qa/v21/scripts/paired_cpu_oracle_worker_v22.py')
    worker.write_text(source)
    names = ['cpu_f0_budget_v22.py', 'test_cpu_f0_budget_v22.py',
             'paired_cpu_f0_entry_v22.py', 'test_paired_cpu_f0_entry_v22.py', worker.name]
    subprocess.run(['python3', '-m', 'py_compile', *[str(worker.parent / name) for name in names]], check=True)
    dest.mkdir(parents=True)
    package = dest / 'package'
    package.mkdir()
    for name in names:
        shutil.copyfile(worker.parent / name, package / name)
    shutil.copyfile(original_path, dest / 'original_paired_oracle_worker_v22.py')
    (dest / 'device-only-replacements.json').write_text(json.dumps(replacements, indent=2) + '\n')
    env = dict(os.environ, PYTHONPATH=str(package.resolve()))
    tested = subprocess.run(['python3', '-m', 'unittest', '-v', 'test_cpu_f0_budget_v22',
                             'test_paired_cpu_f0_entry_v22'], cwd=package, env=env,
                             text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (dest / 'tests.log').write_text(tested.stdout.replace(str(Path.home()), '<HOME>'))
    assert tested.returncode == 0 and 'Ran 16 tests' in tested.stdout, tested.stdout[-3000:]
    record = dict(utc=utc(), status='PASS_LOCAL_CPU_RECOVERY_CONTRACTS', documents=docs, tests=16,
                  original_worker_sha256=sha(original_path), source_hashes={name: sha(package / name) for name in names},
                  numerical_modules_changed=False, fixed_scientific_recipe_changed=False,
                  permitted_operational_fields=['max_training_seconds', 'checkpoint_seconds'],
                  model_calls=0, metric_calls=0, training_steps=0, gpu_hours=0,
                  remote_certification_pending=True, actual_cpu_timing_pending=True,
                  rng_note='CPU and CUDA random kernels may produce different Gaussian draws. Both CPU arms use identical CPU domain/step seeds; no claim of bitwise identity to failed GPU attempts.')
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    design = Path('docs/v22/DFT_DESIGN.md')
    with design.open('a') as stream:
        stream.write('\n## ' + record['utc'] + ' — explicit CPU recovery guards\n\n'
                     'Sixteen local boundary contracts pass; evidence `' + str(dest / 'receipt.json') + '`. '
                     'Every original numerical module and scientific recipe field is retained. Only execution '
                     'device, full-session timing and checkpoint interval can change. The complete original '
                     'step count, zero initialization, source/window schedule and paired seed domains remain fixed. '
                     'CPU Gaussian draws may differ from CUDA; both recovery arms share CPU draws. No incomplete '
                     'or diagnostic weights may be reused. Actual CPU timing, immutable matched binding and '
                     'remote runtime certification still precede scientific recovery.\n')
    progress('RESULT v22/CPU execution adapter: 16 local contracts PASS, numerical sources unchanged; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 prepare matched CPU recovery device and session guards',
               'Monitor f0-train-cpu-v22 and blend-dev-source-03-v22; bind CPU recovery only after complete timing '
               'and preserved 77-step session feasibility, then certify the exact new execution contracts remotely.', [dest, design])
    print(json.dumps(dict(receipt=str(dest / 'receipt.json'), tests=16)), flush=True)


if __name__ == '__main__':
    main()
