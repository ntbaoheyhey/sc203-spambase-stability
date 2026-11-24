"""Prepare a separately versioned F0 worker that budgets allocated devices."""
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'src']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc

reenter()
root = Path('outputs/v16_20261108T162135Z/v21')
original = root/'fgd-f0-preparation-v1'
dest = root/'fgd-f0-preparation-v2'
assert not dest.exists()
source = Path('src/sonic_panel/fgd_budget.py')
test = Path('tests/v21/test_fgd_budget.py')
assert not source.exists() and not test.exists()
shutil.copyfile('.qa/v21/scripts/fgd_budget.py', source)
test.write_text(Path('.qa/v21/scripts/test_fgd_budget.py').read_text().replace(
    'from fgd_budget import ', 'from sonic_panel.fgd_budget import '))
old_worker = original/'fgd_oracle_worker.py'
assert subprocess.check_output(['git','show','HEAD:'+str(old_worker)]) == old_worker.read_bytes()
worker = old_worker.read_text()

def replace(old, new, expected=1):
    global worker
    assert worker.count(old) == expected, old
    worker = worker.replace(old,new)

replace('def main(spec):', 'def main(spec, session_started_monotonic=None):')
replace("    if (feasibility['status'] != 'PASS' or feasibility['t4_count'] != 1\n"
        "        or feasibility['required_t4_hours'] > 4\n"
        "        or feasibility['available_t4_hours'] < feasibility['required_t4_hours']\n"
        "        or feasibility['projected_session_seconds'] > feasibility['session_limit_seconds']):\n"
        "        raise RuntimeError('Quota/session/memory feasibility remains unverified')",
        "    from sonic_panel.fgd_budget import validate_f0_budget, validate_f0_devices, training_step_fits\n"
        "    budget = validate_f0_budget(feasibility, spec['execution'], spec['training'])\n"
        "    if (not isinstance(session_started_monotonic, (int, float))\n"
        "        or isinstance(session_started_monotonic, bool)\n"
        "        or not math.isfinite(session_started_monotonic)\n"
        "        or not 0 <= time.monotonic()-session_started_monotonic <= budget['setup_seconds_bound']):\n"
        "        raise RuntimeError('Bind a pre-bootstrap session clock and a measured setup envelope')")
replace("    if config['max_training_seconds'] > 12600 or config['max_steps'] <= 0:\n"
        "        raise ValueError('F0 budget envelope changed')\n"
        "    if not torch.cuda.is_available() or torch.cuda.device_count() != 1 or 'T4' not in torch.cuda.get_device_name(0):\n"
        "        raise RuntimeError('Prepared F0 recipe requires one profiled T4')",
        "    if not torch.cuda.is_available():\n"
        "        raise RuntimeError('Profiled T4 allocation absent')\n"
        "    allocation = validate_f0_devices(budget, [torch.cuda.get_device_name(i)\n"
        "        for i in range(torch.cuda.device_count())])")
replace("    start = last_checkpoint = time.monotonic()",
        "    start = last_checkpoint = time.monotonic()\n"
        "    if start-session_started_monotonic > budget['setup_seconds_bound']:\n"
        "        raise RuntimeError('Actual setup exceeded the profiled full-session envelope')")
replace("phase_r_analysis_sha256=spec['phase_r_analysis']['sha256'], t4_count=1))",
        "phase_r_analysis_sha256=spec['phase_r_analysis']['sha256'], t4_count=allocation,\n"
        "                conservative_budget=budget, setup_seconds=start-session_started_monotonic))")
replace("            if time.monotonic()-start >= config['max_training_seconds'] or Path('STOP').exists():",
        "            if (not training_step_fits(budget, time.monotonic()-session_started_monotonic,\n"
        "                    time.monotonic()-start) or Path('STOP').exists()):")
replace("checkpoint=str(latest), fresh_test_scored=False, metric_calls=0, t4_count=1,",
        "checkpoint=str(latest), fresh_test_scored=False, metric_calls=0, t4_count=allocation,\n"
        "            session_wall_seconds=time.monotonic()-session_started_monotonic,\n"
        "            conservative_budget=budget, accounting_basis='allocated devices; reconcile final remote session log',")
worker_path = Path('.qa/v21/scripts/fgd_oracle_worker_v2.py')
assert not worker_path.exists()
worker_path.write_text(worker)
subprocess.run(['python3','-m','py_compile',str(source),str(test),str(worker_path)],check=True)
dest.mkdir()
with (dest/'budget-tests.log').open('x') as stream:
    run=subprocess.run(['.qa/v14-device/bin/python','-m','unittest','discover','-s','tests/v21',
        '-p','test_fgd_budget.py','-v'],env=dict(os.environ,PYTHONPATH='src:scripts/v20'),
        stdout=stream,stderr=subprocess.STDOUT)
assert run.returncode == 0,'Inspect preserved synthetic test log before repair'
spec=read(original/'spec.json')
spec.update(schema='sc203-fgd-f0-preparation-v2',created_utc=utc(),
    original_preparation=dict(path=str(original/'spec.json'),sha256=sha(original/'spec.json')),
    runtime_bootstrap=None)
spec['training']['max_training_seconds']=None
spec['execution'].update(t4_count=None,remote_timeout_seconds=None,
    session_clock='entry captures time.monotonic before any dependency bootstrap; passes it explicitly to worker',
    budget_accounting='all allocated devices times the hard remote timeout, plus prior F0 usage and other F0 reservations')
spec['required_before_new_immutable_launch_bundle'] += [
    'Fresh full-session quota and complete prior F0 accounting, including failed attempts and outstanding F0 reservations',
    'Measured setup/step/finalization envelope and actual T4 allocation; bind a remote hard timeout keeping total F0 allocated time <=14400 T4-seconds',
    'No fixed training wall duration until the full F0 generation/evaluation reserve and actual allocation are bound']
spec_path=dest/'spec.json'
spec_path.write_text(json.dumps(spec,indent=2)+'\n')
for path in (source,test,worker_path,Path(__file__)):
    shutil.copyfile(path,dest/path.name)
for module in (original/'sonic_panel').glob('*.py'):
    target=dest/'sonic_panel'/module.name;target.parent.mkdir(exist_ok=True)
    shutil.copyfile(module,target)
shutil.copyfile(source,dest/'sonic_panel/fgd_budget.py')
shutil.copyfile(original/'kaggle_runtime.py',dest/'kaggle_runtime.py')
module_spec=importlib.util.spec_from_file_location('prepared_f0_worker_v2',worker_path)
module=importlib.util.module_from_spec(module_spec);module_spec.loader.exec_module(module)
try:
    module.main(spec)
except RuntimeError as exc:
    assert 'F0 remains gated' in str(exc)
else:
    raise AssertionError('Unbound preparation unexpectedly entered worker')
allocation_evidence=Path('outputs/v16_20261108T162135Z/v20b/baseline-gen-dev1-assets/collected/fgd-baseline-generated/run-lock.json')
assert read(allocation_evidence)['allocated_t4_count'] == 2
receipt=dict(utc=utc(),status='PREPARED_ALLOCATED_T4_BUDGET_V2_NOT_SUBMITTED',tests=10,
    allocation_evidence=dict(path=str(allocation_evidence),sha256=sha(allocation_evidence)),
    original_spec_sha256=sha(original/'spec.json'),original_worker_sha256=sha(old_worker),
    source_sha256=sha(source),test_sha256=sha(test),worker_sha256=sha(worker_path),
    tests_log_sha256=sha(dest/'budget-tests.log'),spec_sha256=sha(spec_path),
    missing_binding_smoke='REFUSED_BEFORE_MODEL_OR_GPU',real_quota_checked=False,
    new_jobs=0,gpu_hours=0,metric_calls=0,training_steps=0)
(dest/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
with Path('docs/v21/FGD_DESIGN.md').open('a') as stream:
    stream.write('\n## '+utc()+' — allocated GPU budget correction in preparation v2\n\n'
        'The original baseline dev1 run-lock records two allocated T4 devices. The unused v1 F0 template '
        'assumed one; its one-device guard would refuse this allocation and its 12,600-second training '
        'duration cannot be carried into a two-device four-T4-hour envelope. No F0 job was submitted. '
        'The separately versioned v2 preparation counts every allocated device, even if only cuda:0 is used, '
        'and bounds this job by its remote hard timeout plus all prior F0 usage and other F0 reservations. '
        'Setup, the final training step and checkpoint finalization must fit; the bundle must capture the '
        'session clock before dependency bootstrap. Training duration/device count/timeout remain unbound '
        'until profiling and fresh real quota verification. Ten synthetic boundary/accounting tests pass, '
        'and the unbound worker refuses before model/GPU use. The original v1 evidence is unchanged. '
        'Evidence: `'+str(dest/'receipt.json')+'`. This is an operational preparation correction, not a new '
        'budget or scientific permission.\n')
progress('RESULT 5e/F0 allocation preparation: actual baseline evidence shows two T4s; new v2 counts all allocated time and retains four-T4-hour cap. Ten synthetic tests PASS; no real quota reservation, training or launch. Evidence='+str(dest/'receipt.json'))
checkpoint('v21 bind F0 budget to all allocated T4 devices',
    'Poll original Phase R and baseline owners; collect terminal results once, prioritize original baseline dev4 metadata after the aajayagh collector releases, and prepare gated F0 execution integration.',
    [dest,source,test,'docs/v21/FGD_DESIGN.md'])
print(json.dumps(dict(status=receipt['status'],tests=10,evidence=str(dest/'receipt.json'))),flush=True)
