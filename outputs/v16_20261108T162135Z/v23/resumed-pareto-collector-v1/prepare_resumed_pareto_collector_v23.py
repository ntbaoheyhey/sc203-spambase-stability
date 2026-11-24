"""Extend bounded metadata collection for already-certified missing-only runs."""
import json
from pathlib import Path
import py_compile
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/resumed-pareto-collector-v1'
assert not dest.exists()
certificate = base / 'v20b/blend-plan-resume-audit-v23/collected/resume-report-contracts/result.json'
collection = base / 'v20b/blend-plan-resume-audit-v23/metadata-collection.json'
for path in (certificate, collection):
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
cert = read(certificate)
assert read(collection)['status'] == 'COMPLETE'
assert cert['status'] == 'PASS_RESUMED_PARETO_REPORT' and cert['tests'] == 11
assert all(cert[k] == 0 for k in ('failures', 'errors', 'metric_calls', 'model_calls', 'gpu_hours'))
assert cert['source_hashes']['sonic_panel/pareto_seal_report.py'] == sha('src/sonic_panel/pareto_seal_report.py')
progress('PRE-STEP v23/resumed Pareto metadata collector: authority=V change2/W.6/5b; duplicate check=original collectors and sealed inputs retained, original 11-test report certificate collected; account=none/GPU=0. Extend only summary validation to imported plus new requests; scientific raw-seal audit remains on Kaggle. No local tests, scores or statistics.')
old = Path('.qa/v21/scripts/collect_exact_pareto_results_v23.py')
body = old.read_text()
start = body.index("            assert audit['pending_intents'] == audit['changed_imported_results'] == audit['imported_requests'] == 0")
end = body.index("        elif args.kind in ('blend-score', 'supplemental-pq'):", start)
replacement = '''            assert audit['pending_intents'] == audit['changed_imported_results'] == 0
            assert lock['request_freeze'] == inputs['request_freeze']
            binding = read(base / 'v23/frozen-pareto-score-binding-v1/receipt.json')
            bound_folder = str(folder)
            route = inputs.get('exact_transport')
            if route:
                parent = Path(route['original_folder'])
                assert parent.parent == base / 'v20b' and parent.name.startswith('blend-score-')
                assert subprocess.check_output(['git', 'show', 'HEAD:' + str(parent / 'inputs.json')]) == (parent / 'inputs.json').read_bytes()
                original = read(parent / 'inputs.json')
                changed = {'exact_mount', 'exact_transport', 'orchestration_sources', 'pq_execution_sources', 'scoring_certificate', 'pq_execution_certificate', 'postmetric_resume'}
                assert {k:v for k,v in inputs.items() if k not in changed} == {k:v for k,v in original.items() if k not in changed}
                cert_pin = route['certificate']
                assert sha(cert_pin['path']) == cert_pin['sha256']
                launch_cert = read(cert_pin['path'])
                assert launch_cert['status'] == 'PASS_EXACT_PARETO_LAUNCH'
                assert launch_cert['tests'] in (34, 40)
                assert all(launch_cert[k] == 0 for k in ('failures', 'errors', 'metric_calls', 'model_calls'))
                for field in ('orchestration_sources', 'pq_execution_sources'):
                    if field in inputs:
                        allowed_added = {'sonic_panel/pareto_resume.py'} if launch_cert['tests'] == 40 else set()
                        assert set(inputs[field]) == set(original[field]) | allowed_added
                        for path, digest in inputs[field].items():
                            if digest != original[field].get(path):
                                assert digest == launch_cert['source_hashes'][path]
                for field in ('scoring_certificate', 'pq_execution_certificate'):
                    if field in inputs:
                        contract_pin = inputs[field]
                        assert sha(contract_pin['path']) == contract_pin['sha256']
                        contract = read(contract_pin['path'])
                        source_key = 'orchestration_sources' if field == 'scoring_certificate' else 'pq_execution_sources'
                        assert contract['source_hashes'] == inputs[source_key]
                        assert contract['original_source_hashes'] == original['source_hashes']
                bound_folder = str(parent)
                record['original_request_owner_folder'] = bound_folder
            else:
                assert 'mount_scope' not in inputs, 'Use original collector for older mount-scope transport'
            bound, = [j for j in binding['jobs'] if j['folder'] == bound_folder]
            imported = {}
            resume = inputs.get('postmetric_resume')
            assert value.get('postmetric_resume') == resume
            if resume:
                assert route and launch_cert['tests'] == 40 and resume['recovery_number'] == 1
                partial_pin = resume['manifest']
                partial_path = Path(partial_pin['path'])
                assert not partial_path.is_absolute() and '..' not in partial_path.parts
                assert sha(partial_path) == partial_pin['sha256']
                partial = read(partial_path)
                assert partial['status'] == 'PASS_PARTIAL_PARETO_SEALS_PRESERVED'
                assert partial['full_metric_inventory_verified'] is True
                assert partial['original_ref'] == resume['original_ref'] and partial['original_version'] == 1
                assert partial['render_owner'] == inputs['render_owner'] and partial['scorer_kind'] == expected_kind
                assert partial['request_freeze'] == inputs['request_freeze']
                assert partial['render_result'] == inputs['render_result']
                failed = Path(route['postmetric_recovery_of'])
                assert failed.parent == base / 'v20b'
                assert read(failed / 'summary-collection.json')['status'] == 'ERROR'
                assert read(failed / 'submission.json')['ref'].removeprefix('/code/') == resume['original_ref']
                for item in partial['records']:
                    assert item['key'] not in imported
                    imported[item['key']] = item['result_sha256']
                assert len(imported) == partial['completed_requests'] == value['resumed_requests'] == 1
                expected_files = {key + '/' + leaf for key in imported for leaf in ('intent.json', 'result.json', 'complete.json')}
                assert len(partial['files']) == len(expected_files)
                assert {item['relative_path'] for item in partial['files']} == expected_files
                for item in partial['files']:
                    path = Path(item['path'])
                    assert not path.is_absolute() and '..' not in path.parts and not path.is_symlink()
                    assert path.stat().st_size == item['bytes'] and sha(path) == item['sha256']
            else:
                assert value.get('resumed_requests', 0) == 0
            fresh = audit['new_request_results']
            assert not set(imported).intersection(fresh), 'An original sealed request was scored again'
            hashes = dict(imported, **fresh)
            keys = [item['key'] for item in value['records']]
            assert len(keys) == len(set(keys)) == audit['sealed_requests'] == bound['requests']
            assert set(keys) == set(lock['expected_keys']) == set(hashes) == set(bound['expected_keys'])
            assert len(lock['expected_keys']) == len(keys)
            assert audit['imported_requests'] == len(imported)
            assert audit['new_requests'] == len(fresh) == len(keys) - len(imported)
            assert all(item['result_sha256'] == hashes[item['key']] for item in value['records'])
            assert value['official_split'] == 'train' and value['role'] == 'fgd-dev'
            assert value['selection'] is value['fresh_test_accessed'] is False
            zero = ['reused_metric_calls', 'model_generation_calls', 'training_steps', 'gpu_hours']
            zero += ['endpoint_metric_calls'] if expected_kind == 'blend' else ['cheap_metric_calls', 'visqol_metric_calls']
            assert all(value[key] == 0 for key in zero)
            record.update(verified_result_status=value['status'], requests=len(keys),
                          imported_requests=len(imported), new_requests=len(fresh),
                          mounted_raw_seal_audit_still_required=True)
'''
body = body[:start] + replacement + body[end:]
body = body.replace("original_ref=spec['ref'], original_version=1,", "original_ref=remote_ref, original_version=1,")
target = Path('.qa/v21/scripts/collect_resumed_pareto_results_v23.py')
assert not target.exists()
target.write_text(body)
py_compile.compile(str(target), doraise=True)
dest.mkdir(parents=True)
for path in (old, target, Path(__file__)):
    shutil.copyfile(path, dest / path.name)
record = dict(utc=utc(), documents=docs, status='PREPARED_RESUMED_METADATA_COLLECTOR',
              certificate=dict(path=str(certificate), sha256=sha(certificate)),
              old_collector_sha256=sha(old), collector_sha256=sha(target),
              metric_calls=0, statistical_calls=0, local_tests=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
report = Path('docs/v23/RECONCILE_v23.md')
with report.open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — original resume certificate and collector\n\n'
        '| Item | State | Evidence / next step |\n|---|---|---|\n'
        '| Resumed Pareto report contracts | DONE | Original Kaggle result: 11/11, zero failures/errors; hash-bound below. |\n'
        '| Two missing-only continuations | IN PROGRESS | Original o01/p01 post-r1 jobs submitted; latest poll RUNNING. Preserve the one imported request each. |\n'
        '| Compatible small-report collector | DONE | Metadata-only validator distinguishes imported and new keys; raw seal audit stays on Kaggle. |\n'
        '| Independent F0 gates | IN PROGRESS | Both original jobs RUNNING; no duplicate analysis or verdict inferred. |\n'
        '| Remaining Pareto owners, full report, G-F1 and F2 | NOT STARTED / GATED | Prepare only unsubmitted unique owners; independent stage gates unchanged. |\n\n'
        'Evidence: `' + str(dest / 'receipt.json') + '`. Original certificate SHA256 `' + sha(certificate) + '`. No authorization repeated.\n')
progress('RESULT v23/resumed collector prepared; original 11/11 report certificate verified; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 certify resumed report collection',
           'Collect terminal o01/p01 continuations with the resumed metadata collector. Prepare never-submitted owners with the already-certified directory fix; preserve original F0 gates and all request seals.',
           [dest, report])
print(json.dumps(record), flush=True)
