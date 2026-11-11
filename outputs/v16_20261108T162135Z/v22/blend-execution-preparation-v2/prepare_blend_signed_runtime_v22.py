"""Preserve diagnosed signed-KL compatibility evidence and certify the repair."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc
from pack_job import BASE, pack

reenter()
dest = BASE.parent/'v22/blend-execution-preparation-v2'
name = 'bootstrap-blend-signed-v22'
account = 'mnhcutephoomaique'
assert not dest.exists() and not (BASE/name).exists()
before = read('.qa/v21/blend-feasibility-inspection.json')
after = read('.qa/v21/blend-feasibility-verified-v2.json')
assert before['validation_failures'] and all(x['error'] == 'KL x 1000 cannot be negative' for x in before['validation_failures'])
assert after['endpoint_values_verified'] and not after['validation_failures']
assert sum(owner['sources'] for owner in after['owners']) == 64
assert sum(owner['samples'] for owner in after['owners']) == 448
local_log = Path('.qa/v21/blend-execution-v2-tests.log').read_text()
assert 'Ran 31 tests' in local_log and local_log.rstrip().endswith('OK')
original = BASE/'bootstrap-blend-execution-v22'
prior_result = original/'collected/blend-execution-bootstrap/result.json'
assert read(prior_result)['status'] == 'PASS_SYNTHETIC_BLEND_EXECUTION_CONTRACTS'
assert read(prior_result)['tests'] == 28
assert subprocess.check_output(['git', 'show', 'HEAD:'+str(prior_result)]) == prior_result.read_bytes()
progress('PRE-STEP v22/blend signed-KL compatibility: authority=v22 V change 2 and fix-1 local code repair; duplicate check=original 28-test bootstrap collected, zero scientific blend owners, all ten original train-dev collections verified; account='+account+', CPU/GPU=0. Preserve observed signed upstream values and all original seals. Include all original dev cache owners before new interior requests. Prepare a new immutable software certification for changed code, not a repeat of the original job.')
dest.mkdir(parents=True)
for source, target in [('.qa/v21/blend-feasibility-inspection.json', 'diagnosis-before.json'),
                       ('.qa/v21/blend-feasibility-verified-v2.json', 'verified-original-endpoints.json')]:
    shutil.copyfile(source, dest/target)
(dest/'tests.redacted.log').write_text(local_log.replace(str(Path.home()), '<HOME>'))
old_package = BASE.parent/'v22/blend-execution-preparation-v1/package'
files = {key: str(old_package/key) for key in read(original/'inputs.json')['source_hashes']}
for key in ('sonic_panel/blend_frontier.py', 'sonic_panel/blend_frontier_execution.py'):
    files[key] = 'src/'+key
for key in ('tests/v22/test_blend_frontier.py', 'tests/v22/test_blend_frontier_execution.py'):
    files[key] = key
for key, source in files.items():
    path = dest/'package'/key
    path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, path)
subprocess.run(['python3', '-m', 'py_compile', *[x for x in files.values() if x.endswith('.py')]], check=True)
spec = dict(read(original/'inputs.json'))
spec.update(expected_tests=31, source_hashes={k:sha(p) for k,p in files.items()},
    purpose='Signed original KL preservation and full original baseline cache inheritance; scientific runtime and gates unchanged')
folder = pack(name, account, files,
    'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\nfrom blend_execution_bootstrap_v22 import main\nmain(bundle["spec"])',
    spec, timeout=1800, datasets=read(original/'spec.json')['datasets'])
negative = [row['kl_x1000'] for row in before['validation_failures']]
record = dict(utc=utc(), status='SIGNED_ORIGINAL_KL_PRESERVED_PREPARED_RUNTIME',
    original_runtime=dict(path=str(prior_result),sha256=sha(prior_result)),
    diagnosis='New reporting validator assumed exact nonnegative KL; original pinned finite-precision source has small signed results. No original score or runtime changed.',
    upstream_source=dict(path='vendor/sonicmaster/evaluation/extract_kl_ssim_mass.py',sha256=sha('vendor/sonicmaster/evaluation/extract_kl_ssim_mass.py')),
    signed_endpoint_rows=len(negative), minimum_signed_kl_x1000=min(negative),
    sources_verified=64, samples_verified=448, local_tests=31,
    folder=str(folder), source_hashes=spec['source_hashes'],
    scientific_metric_calls=0, original_values_clamped=False, gpu_hours=0,
    global_cache='Original full-dev owners may be inherited without requiring their unrelated waveforms in a shard')
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
shutil.copyfile('.qa/v21/scripts/inspect_blend_feasibility_v22.py',dest/'inspect_blend_feasibility_v22.py')
for doc in ('docs/v22/PARETO_PROTOCOL.md','docs/v22/RECONCILE_v22.md'):
    with Path(doc).open('a') as stream:
        stream.write('\n## '+record['utc']+' — signed original metric compatibility\n\n'
            'The original Kaggle CPU bootstrap passed 28 tests and was collected once. Full real-evidence binding then found a local reporting-validator assumption: '+str(len(negative))+' sealed endpoint/arm KL values are slightly negative (minimum KL x 1000 '+str(min(negative))+'). The pinned upstream formula is unchanged. Reporting now preserves signed finite values exactly, without clamping, rescoring, or altering any gate. All four X/S/M1/B1-0 branches on all 64 sources / 448 variants now match their original request seals.\n\n'
            'The actual worker will import all original full-dev baseline caches before requesting new interior points, including owners whose waveforms are not used in the current shard. The changed reporting code passes 31 local tests; a separate immutable CPU certification is prepared. Original bootstrap and evidence remain unchanged. Receipt: `'+str(dest/'receipt.json')+'`. Scientific blend scoring remains unstarted.\n')
progress('RESULT v22/blend binding repaired: 31 tests PASS, 64-source original values match seals, scientific calls=0; evidence='+str(dest/'receipt.json'))
checkpoint('v22 preserve signed original KL and full baseline caches',
    'Submit the sole new signed-KL CPU certification, prepare immutable full-dev cache/ownership; monitor original Phase R part-3 scorers.',
    [dest,folder,'src/sonic_panel/blend_frontier.py','src/sonic_panel/blend_frontier_execution.py',
     'tests/v22/test_blend_frontier.py','tests/v22/test_blend_frontier_execution.py',
     'docs/v22/PARETO_PROTOCOL.md','docs/v22/RECONCILE_v22.md'])
print(json.dumps(dict(status=record['status'],folder=str(folder),tests=31)),flush=True)
