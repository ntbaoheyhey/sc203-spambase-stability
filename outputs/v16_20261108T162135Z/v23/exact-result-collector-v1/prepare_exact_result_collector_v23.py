"""Bind collection to returned kernel identities and frozen exact-route owners."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, reenter, sha, utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/exact-result-collector-v1'
assert not dest.exists()
progress('PRE-STEP v23/exact scorer collection binding: authority=W.6/5b/fix-1; duplicate check=original immutable submissions and frozen request owners; account=none/GPU=0. Prepare metadata-only collection for certified path recovery and Kaggle-returned slug; preserve every original spec, output and numerical source.')
dest.mkdir(parents=True)
original = Path('.qa/v21/scripts/collect_pareto_recovery_results_v23.py')
target = Path('.qa/v21/scripts/collect_exact_pareto_results_v23.py')
assert not target.exists()
shutil.copyfile(original, dest / original.name)
source = original.read_text()
old = "assert identity['ref'].removeprefix('/code/') == spec['ref']"
new = """remote_ref = identity['ref'].removeprefix('/code/')
assert remote_ref.split('/')[0] == spec['account']
assert remote_ref.split('/')[1].startswith('sc203-')
submitted = read(folder / 'submission-result.json')
assert submitted['status'] == 'SUBMITTED_VERIFIED_PRIVATE_CPU' and submitted['ref'] == remote_ref
assert subprocess.check_output(['git', 'show', 'HEAD:' + str(folder / 'submission-result.json')]) == (folder / 'submission-result.json').read_bytes()"""
assert source.count(old) == 1
source = source.replace(old, new)
source = source.replace("session.api.kernels_status(spec['ref'])", "session.api.kernels_status(remote_ref)")
source = source.replace("ref=spec['ref'], status=status", "ref=remote_ref, status=status")
source = source.replace("spec['ref'].split('/')", "remote_ref.split('/')")
needle = "            bound, = [j for j in binding['jobs'] if j['folder'] == bound_folder]"
addition = """            if 'exact_transport' in inputs:
                route = inputs['exact_transport']
                parent = Path(route['original_folder'])
                assert parent.parent == base / 'v20b' and parent.name.startswith('blend-score-')
                assert subprocess.check_output(['git', 'show', 'HEAD:' + str(parent / 'inputs.json')]) == (parent / 'inputs.json').read_bytes()
                original = read(parent / 'inputs.json')
                changed = {'exact_mount', 'exact_transport', 'orchestration_sources', 'pq_execution_sources', 'scoring_certificate', 'pq_execution_certificate'}
                assert {k:v for k,v in inputs.items() if k not in changed} == {k:v for k,v in original.items() if k not in changed}
                cert = route['certificate']
                assert sha(cert['path']) == cert['sha256']
                proof = read(cert['path'])
                assert proof['status'] == 'PASS_EXACT_PARETO_LAUNCH'
                assert proof['tests'] == 34 and proof['failures'] == proof['errors'] == 0
                for field in ('orchestration_sources', 'pq_execution_sources'):
                    if field in inputs:
                        assert set(inputs[field]) == set(original[field])
                        for path, digest in inputs[field].items():
                            if digest != original[field][path]:
                                assert digest == proof['source_hashes'][path]
                for field in ('scoring_certificate', 'pq_execution_certificate'):
                    if field in inputs:
                        certificate = inputs[field]
                        assert sha(certificate['path']) == certificate['sha256']
                        value = read(certificate['path'])
                        key = 'orchestration_sources' if field == 'scoring_certificate' else 'pq_execution_sources'
                        assert value['source_hashes'] == inputs[key]
                        assert value['original_source_hashes'] == original['source_hashes']
                if (parent / 'submission.json').exists():
                    assert read(parent / 'summary-collection.json')['status'] == 'ERROR'
                    failure = read(parent / 'collected-summary/pareto-launch-failure.json')
                    assert (failure['stage'], failure['error_type']) in {('certified-scoring', 'ValueError'), ('offline-bootstrap', 'PermissionError')}
                else:
                    assert not (parent / 'submission-intent.json').exists()
                assert inputs['render_owner'] == original['render_owner']
                bound_folder = str(parent)
                record['original_request_owner_folder'] = bound_folder
"""
assert source.count(needle) == 1
target.write_text(source.replace(needle, addition + needle))
subprocess.run(['python3', '-m', 'py_compile', str(target)], check=True)
shutil.copyfile(target, dest / target.name)
shutil.copyfile(__file__, dest / Path(__file__).name)
(dest / 'receipt.json').write_text(json.dumps(dict(utc=utc(), documents=docs,
    original=dict(path=str(original), sha256=sha(original)),
    collector=dict(path=str(target), sha256=sha(target)),
    remote_calls=0, metric_calls=0, local_audio_bytes=0, gpu_hours=0), indent=2) + '\n')
progress('RESULT v23/exact scorer collection binding prepared; no remote result or metric repeated; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 prepare exact recovery metadata collection',
    'Poll original F0 gates and exact Pareto owners. Collect terminal reports with collect_exact_pareto_results_v23.py; validate complete frozen request coverage before reporting.', [dest])
print(json.dumps(dict(status='PREPARED_EXACT_RESULT_COLLECTOR', path=str(target))), flush=True)
