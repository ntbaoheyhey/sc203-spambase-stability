"""Extend the existing bounded collector for new original Pareto outputs."""
from pathlib import Path
import json
import shutil
import sys
import py_compile

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/pareto-result-collector-preparation-v1'
assert not dest.exists()
progress('PRE-STEP v23/terminal Pareto report collection preparation: authority=V change 2/W.6/5b; duplicate check=original bounded collector retained and no new collector version; account=none/GPU=0. Extend metadata-only allowlist and original-owner checks; no download, scientific analysis or local test.')
old = Path('.qa/v21/scripts/collect_pq_launch_contract_v23.py')
text = old.read_text()
text = text.replace("choices=['blend-certificate', 'blend-render', 'score-certificate', 'pq-certificate', 'pq-launch-certificate']", "choices=['report-certificate', 'blend-score', 'supplemental-pq']", 1)
before = "if args.kind in ('score-certificate', 'pq-certificate', 'pq-launch-certificate'):"
new = '''if args.kind == 'report-certificate':
    assert folder.name == 'blend-plan-report-check-v2-v23'
    cert_root = 'pareto-report-contracts'
    wanted = {'offline-bootstrap/result.json', cert_root + '/result.json', cert_root + '/tests.log'}
    required_complete = wanted
elif args.kind in ('blend-score', 'supplemental-pq'):
    expected_kind = 'blend' if args.kind == 'blend-score' else 'pq'
    assert inputs['scorer_kind'] == expected_kind
    score_root = 'blend-parallel-scored' if expected_kind == 'blend' else 'f0-supplemental-pq'
    wanted = {'offline-bootstrap/result.json', 'pareto-launch-failure.json'}
    wanted |= {score_root + '/' + name for name in ('result.json', 'run-lock.json', 'metric-audit.json', 'failure.json')}
    required_complete = {name for name in wanted if not name.endswith('failure.json')}
elif args.kind in ('score-certificate', 'pq-certificate', 'pq-launch-certificate'):'''
assert text.count(before) == 1
text = text.replace(before, new, 1)
before = "        if args.kind in ('score-certificate', 'pq-certificate', 'pq-launch-certificate') and status == 'COMPLETE':"
new = '''        if args.kind == 'report-certificate' and status == 'COMPLETE':
            assert required_complete <= set(urls)
            value = read(output / cert_root / 'result.json')
            assert value['status'] == 'PASS_PARETO_REPORT_CONTRACTS'
            assert value['tests'] == 9 and value['failures'] == value['errors'] == 0
            assert value['source_hashes'] == inputs['report_sources']
            assert value['original_source_hashes'] == inputs['source_hashes']
            assert value['account'] == inputs['account']
            assert all(value[key] == 0 for key in ('metric_calls', 'model_calls', 'statistical_calls', 'gpu_hours'))
            record['verified_result_status'] = value['status']
        elif args.kind in ('blend-score', 'supplemental-pq') and status == 'COMPLETE':
            assert required_complete <= set(urls)
            value, lock, audit = (read(output / score_root / name) for name in ('result.json', 'run-lock.json', 'metric-audit.json'))
            field = 'request_plan' if expected_kind == 'blend' else 'pq_plan'
            expected_status = 'COMPLETE_DISJOINT_BLEND_REQUESTS' if expected_kind == 'blend' else 'COMPLETE_F0_SUPPLEMENTAL_PQ'
            assert value['status'] == expected_status
            assert value['owner'] == lock['owner'] == inputs['render_owner']
            assert value[field] == lock[field] == inputs[field]
            assert value['render_result'] == lock['render_result'] == inputs['render_result']
            assert value['metric_audit_sha256'] == sha(output / score_root / 'metric-audit.json')
            assert audit['status'] == 'PASS'
            assert audit['pending_intents'] == audit['changed_imported_results'] == audit['imported_requests'] == 0
            binding = read(base / 'v23/frozen-pareto-score-binding-v1/receipt.json')
            bound, = [j for j in binding['jobs'] if j['folder'] == str(folder)]
            keys = [r['key'] for r in value['records']]
            assert len(keys) == len(set(keys)) == audit['new_requests'] == audit['sealed_requests'] == bound['requests']
            assert set(keys) == set(lock['expected_keys']) == set(audit['new_request_results']) == set(bound['expected_keys'])
            assert all(r['result_sha256'] == audit['new_request_results'][r['key']] for r in value['records'])
            assert value['official_split'] == 'train' and value['role'] == 'fgd-dev'
            assert value['selection'] is value['fresh_test_accessed'] is False
            zero = ['reused_metric_calls', 'model_generation_calls', 'training_steps', 'gpu_hours']
            zero += ['endpoint_metric_calls'] if expected_kind == 'blend' else ['cheap_metric_calls', 'visqol_metric_calls']
            assert all(value[key] == 0 for key in zero)
            record.update(verified_result_status=value['status'], requests=len(keys),
                          mounted_raw_seal_audit_still_required=True)
        elif args.kind in ('blend-score', 'supplemental-pq'):
            failures = [p for p in [output / 'pareto-launch-failure.json', output / score_root / 'failure.json'] if p.exists()]
            record['preserved_failures'] = [dict(path=str(p), sha256=sha(p), report=read(p)) for p in failures]
        elif args.kind in ('score-certificate', 'pq-certificate', 'pq-launch-certificate') and status == 'COMPLETE':'''
assert text.count(before) == 1
text = text.replace(before, new, 1)
text = text.replace('Collect original F0 gate results without resubmission. Joint request ownership is frozen; after the PQ launcher certificate passes, bind and distribute unique new blend/PQ owners. Preserve all sealed results and keep F1/F2 gated.',
                    'Collect terminal original gate/Pareto results; audit original raw seals on Kaggle before the full Pareto report. Preserve unique ownership and keep F1/F2 gated.')
target = Path('.qa/v21/scripts/collect_pareto_results_v23.py')
assert not target.exists()
target.write_text(text)
py_compile.compile(str(target), doraise=True)
dest.mkdir(parents=True)
shutil.copyfile(old, dest / 'original-collector.py')
shutil.copyfile(target, dest / target.name)
shutil.copyfile(__file__, dest / Path(__file__).name)
record = dict(utc=utc(), documents=documents, status='PREPARED_BOUNDED_PARETO_RESULT_COLLECTOR',
              original_sha256=sha(old), collector_sha256=sha(target), downloads=0,
              local_tests=0, metric_calls=0, statistical_calls=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
progress('RESULT v23/Pareto selected collector prepared; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 prepare original Pareto result collection',
           'Preserve active dispatcher; first-submit corrected report contract when capacity allows. Collect completed original scorers with the prepared metadata-only collector; do not rescore or analyze partial support.', [dest])
