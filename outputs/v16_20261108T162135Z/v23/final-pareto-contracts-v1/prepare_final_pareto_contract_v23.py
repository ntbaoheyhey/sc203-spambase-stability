"""Prepare only the missing final assembly contracts for Kaggle CPU."""
import json
from pathlib import Path
import shutil
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import BASE, pack

docs = reenter()
dest = BASE.parent / 'v23/final-pareto-contracts-v1'
folder = BASE / 'blend-plan-final-assembly-check-v23'
assert not dest.exists() and not folder.exists()
prior = BASE.parent / 'v23/pcm16-report-contracts-v1/package'
proof_path = BASE / 'blend-plan-pcm16-check-v23/collected/pcm16-report-contracts/result.json'
proof = read(proof_path)
assert proof['status'] == 'PASS_PCM16_REPORT_CONTRACTS' and proof['tests'] == 20
assert proof['failures'] == proof['errors'] == 0
template = read(BASE / 'blend-plan-pareto-seals-cementtttt-v23/inputs.json')
progress('PRE-STEP v23/final Pareto assembly runtime binding: authority=V change2/W.6/5b; duplicate check=absent unique final assembly certificate and original 20-test proof preserved; account=cementtttt/CPU/GPU=0. Seven targeted synthetic tests run on Kaggle only; original numerical modules unchanged.')
dest.mkdir(parents=True)
files = {}
for target in ('offline_bootstrap_worker.py', 'kaggle_runtime.py', 'wheels-expected.json',
               'sonic_panel/pareto_report_inputs.py', 'sonic_panel/pareto_seal_export.py',
               'sonic_panel/pareto_seal_report.py', 'sonic_panel/blend_request_plan.py',
               'sonic_panel/blend_frontier.py'):
    source = prior / target
    assert sha(source) == proof['source_hashes'][target]
    output = dest / 'package' / target
    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, output)
    files[target] = str(output)
for target, source in (
    ('sonic_panel/pareto_final_report.py', 'src/sonic_panel/pareto_final_report.py'),
    ('test_pareto_final_report.py', 'tests/v23/test_pareto_final_report.py'),
):
    output = dest / 'package' / target
    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, output)
    files[target] = str(output)
worker = (prior / 'pcm16_report_check.py').read_text()
worker = worker.replace("loadTestsFromNames(['test_pareto_report_inputs','test_pareto_seal_export'])",
                        "loadTestsFromName('test_pareto_final_report')")
worker = worker.replace('result.testsRun==20', 'result.testsRun==7')
worker = worker.replace('PCM16_REPORT_CONTRACTS', 'FINAL_PARETO_ASSEMBLY_CONTRACTS')
worker = worker.replace('pcm16-report-contracts', 'final-pareto-contracts')
worker = worker.replace('SEAL_EXPORT_PREFLIGHT', 'FINAL_ASSEMBLY_PREFLIGHT')
compile(worker, 'final_pareto_check.py', 'exec')
worker_path = dest / 'package/final_pareto_check.py'
worker_path.write_text(worker)
files[worker_path.name] = str(worker_path)
spec = dict(account='cementtttt', gpu=False, offline_bootstrap=template['offline_bootstrap'],
            wheel_dataset=template['wheel_dataset'], expected_tests=7,
            source_hashes={name: sha(path) for name, path in files.items()},
            prior_certificate=dict(path=str(proof_path), sha256=sha(proof_path)),
            purpose='Final original-seal assembly contracts; no real statistics, audio or scoring')
prepared = pack(folder.name, spec['account'], files,
    'from final_pareto_check import main\nmain(bundle["spec"])', spec,
    timeout=1800, datasets=[spec['wheel_dataset']], kernels=[])
meta = read(prepared / 'spec.json')
meta.update(ref=spec['account'] + '/sc203-v23-final-assembly-check', title='SC203 final Pareto assembly checks')
(prepared / 'spec.json').write_text(json.dumps(meta, indent=2) + '\n')
record = dict(utc=utc(), status='PREPARED_FINAL_PARETO_ASSEMBLY_CONTRACTS', documents=docs,
              folder=str(prepared), source_hashes=spec['source_hashes'], expected_tests=7,
              prior_certificate=spec['prior_certificate'], metric_calls=0, statistical_calls=0,
              local_tests=0, gpu_hours=0, scientific_changes=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
with Path('docs/v23/PARETO_REPORT_STATUS.md').open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — complete metadata and final assembly preparation\n\n'
        'Original PCM16 metadata audit PASS: 64 sources, 448 variants, 6,720 cells. '
        'All eight original F0 seal exports are collected; the first complete-account Pareto '
        'export is also collected. The final assembly now checks exact partition/owner coverage, '
        'raw seals, runtime and full source support before delegating once to the unchanged '
        'registered bootstrap. Seven targeted contracts are prepared for Kaggle; no local test '
        'or statistical result is claimed. Original F0 gates and active scorers remain intact. '
        'Evidence: `' + str(dest / 'receipt.json') + '`.\n')
progress('RESULT v23/final assembly contracts prepared; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 prepare final Pareto assembly contracts',
    'Verify private inputs and first-submit the unique seven-test CPU certificate. Preserve original F0 gates; collect remaining metric owners and bind final report only after complete original seal exports.',
    [dest / 'receipt.json', dest / Path(__file__).name, worker_path, prepared,
     'src/sonic_panel/pareto_final_report.py', 'tests/v23/test_pareto_final_report.py',
     'docs/v23/PARETO_REPORT_STATUS.md'])
print(json.dumps(dict(folder=str(folder), receipt=str(dest / 'receipt.json'))), flush=True)
