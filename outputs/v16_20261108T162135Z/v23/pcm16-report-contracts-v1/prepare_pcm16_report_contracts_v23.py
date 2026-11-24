"""Prepare Kaggle-only regressions for the diagnosed F0 export identity bug."""
import json
from pathlib import Path
import shutil
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import BASE, pack

docs = reenter()
dest = BASE.parent / 'v23/pcm16-report-contracts-v1'
folder = BASE / 'blend-plan-pcm16-check-v23'
assert not dest.exists() and not folder.exists()
prior = BASE.parent / 'v23/compact-seal-export-contracts-v1/package'
old = read(BASE / 'blend-plan-seal-export-check-v23/inputs.json')
proof_path = BASE / 'blend-plan-resume-audit-v23/collected/resume-report-contracts/result.json'
proof = read(proof_path)
assert proof['status'] == 'PASS_RESUMED_PARETO_REPORT' and proof['tests'] == 11
assert proof['failures'] == proof['errors'] == 0
dest.mkdir(parents=True)
files = {}
for target in ('offline_bootstrap_worker.py', 'kaggle_runtime.py', 'wheels-expected.json'):
    source = prior / target
    assert sha(source) == old['source_hashes'][target]
    output = dest / 'package' / target
    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, output)
    files[target] = str(output)
for module in ('pareto_report_inputs', 'pareto_seal_export', 'pareto_seal_report',
               'blend_request_plan', 'blend_frontier'):
    target = 'sonic_panel/' + module + '.py'
    source = Path('src') / target
    if module in ('pareto_seal_report', 'blend_frontier'):
        assert sha(source) == proof['source_hashes'][target]
    if module == 'blend_request_plan':
        assert sha(source) == old['source_hashes'][target]
    output = dest / 'package' / target
    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, output)
    files[target] = str(output)
for name in ('test_pareto_report_inputs.py', 'test_pareto_seal_export.py'):
    output = dest / 'package' / name
    shutil.copyfile(Path('tests/v23') / name, output)
    files[name] = str(output)
worker = (prior / 'seal_export_check.py').read_text()
worker = worker.replace("loadTestsFromName('test_pareto_seal_export')",
                        "loadTestsFromNames(['test_pareto_report_inputs','test_pareto_seal_export'])")
worker = worker.replace('result.testsRun==7', 'result.testsRun==20')
worker = worker.replace('PASS_COMPACT_SEAL_EXPORT', 'PASS_PCM16_REPORT_CONTRACTS')
worker = worker.replace('FAIL_COMPACT_SEAL_EXPORT', 'FAIL_PCM16_REPORT_CONTRACTS')
worker = worker.replace('seal-export-contracts', 'pcm16-report-contracts')
compile(worker, 'pcm16_report_check.py', 'exec')
path = dest / 'package/pcm16_report_check.py'
path.write_text(worker)
files[path.name] = str(path)
spec = dict(account='mnhcutephoomaique', gpu=False, offline_bootstrap=old['offline_bootstrap'],
            wheel_dataset=old['wheel_dataset'], expected_tests=20,
            source_hashes={name: sha(path) for name, path in files.items()},
            prior_certificate=dict(path=str(proof_path), sha256=sha(proof_path)),
            purpose='PCM16 metadata identity repair; no real audio, scoring or gate execution')
progress('PRE-STEP v23/PCM16 remote regression binding: authority=W.6/5e; duplicate check=new 20-test certificate absent; original scores, plans, gates and numerical modules preserved; account=mnhcutephoomaique/CPU/GPU=0. Tests run on Kaggle only; local syntax compilation is the sole code check.')
prepared = pack(folder.name, spec['account'], files,
    'from pcm16_report_check import main\nmain(bundle["spec"])', spec,
    timeout=1800, datasets=[spec['wheel_dataset']], kernels=[])
meta = read(prepared / 'spec.json')
meta.update(ref=spec['account'] + '/sc203-v23-pcm16-report-check', title='SC203 PCM16 report identity checks')
(prepared / 'spec.json').write_text(json.dumps(meta, indent=2) + '\n')
record = dict(utc=utc(), status='PREPARED_PCM16_REPORT_CONTRACTS', documents=docs,
              folder=str(prepared), source_hashes=spec['source_hashes'], expected_tests=20,
              metric_calls=0, statistical_calls=0, local_tests=0, gpu_hours=0,
              scientific_changes=0, original_scores_preserved=True)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
with Path('docs/v23/PARETO_REPORT_STATUS.md').open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — PCM16 identity repair\n\n'
        'The report adapter used pre-export array hashes, while the original scorers and frozen '
        'request plans use PCM16 file hashes. The metadata guard rejected the mismatch before '
        'statistics. Corrected adapters require the pinned render report, match the complete '
        'partition, checkpoint, provenance, clean reference and pairing, then read waves[label].sha256. '
        'Twenty Kaggle regressions are prepared, including distinct array/file hashes and an '
        'unmocked raw-seal round trip for both arms. Existing clipping counts and scores remain '
        'unchanged. The original eight export templates are retained unsubmitted. '
        'Evidence: `' + str(dest / 'receipt.json') + '`.\n')
progress('RESULT v23/PCM16 binding repair prepared; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 repair F0 report PCM16 identity and bind regressions',
           'Verify and first-submit the unique PCM16 certificate; after PASS, bind corrected metadata and original-seal transport. Preserve active F0 gates and all sealed scores.',
           [dest / 'receipt.json', dest / Path(__file__).name, path, folder,
            'src/sonic_panel/pareto_report_inputs.py', 'src/sonic_panel/pareto_seal_export.py',
            'tests/v23/test_pareto_report_inputs.py', 'tests/v23/test_pareto_seal_export.py',
            'docs/v23/PARETO_REPORT_STATUS.md'])
print(json.dumps(dict(folder=str(folder), receipt=str(dest / 'receipt.json'))), flush=True)
