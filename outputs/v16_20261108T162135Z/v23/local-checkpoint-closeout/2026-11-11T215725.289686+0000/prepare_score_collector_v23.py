"""Extend existing selected-report transport without collecting metric/audio trees."""
from pathlib import Path
import py_compile

source = Path('.qa/v21/scripts/collect_final_render_bounded_v23.py').read_text()
source = source.replace("choices=['render']", "choices=['render', 'score', 'certificate', 'audit']")
marker = "elif args.kind == 'training':\n    oracle = inputs['cpu_oracle']"
branch = '''elif args.kind == 'score':
    arm = inputs['arm'].lower()
    score_root = arm + '-f0-scored'
    wanted = {'offline-bootstrap/result.json', 'final-score-launch/intent.json',
              'final-score-launch/result.json', 'final-score-launch/failure.json',
              score_root + '/result.json', score_root + '/run-lock.json',
              score_root + '/metric-audit.json', score_root + '/failure.json'}
    wanted |= {score_root + '/' + row['id'] + '/result.json' for row in inputs['rows']}
    required_complete = {p for p in wanted if not p.endswith('/failure.json')}
elif args.kind == 'certificate':
    wanted = {'f0-score-audit-contracts/result.json', 'f0-score-audit-contracts/tests.log'}
    required_complete = wanted
elif args.kind == 'audit':
    wanted = {'f0-score-receipt-audit/result.json', 'f0-score-receipt-audit/failure.json',
              'f0-score-receipt-audit/extra-sealed-values.json'}
    required_complete = wanted - {'f0-score-receipt-audit/failure.json'}
'''
assert source.count(marker) == 1
source = source.replace(marker, branch + marker)
marker = "        elif args.kind == 'training' and status == 'COMPLETE':"
branch = '''        elif args.kind == 'score' and status == 'COMPLETE':
            launch = read(output / 'final-score-launch/result.json')
            value = read(output / score_root / 'result.json')
            audit = read(output / score_root / 'metric-audit.json')
            lock = read(output / score_root / 'run-lock.json')
            assert required_complete <= set(urls)
            assert launch['status'] == 'COMPLETE_ORIGINAL_FINAL_F0_SCORE'
            assert launch['arm'] == inputs['arm'] and launch['partition_index'] == inputs['partition_index']
            assert value['samples'] == launch['samples'] == len(inputs['rows'])
            assert {r['sample_id'] for r in value['rows']} == {r['id'] for r in inputs['rows']}
            assert value['checkpoint_sha256'] == lock['checkpoint_sha256'] == inputs['checkpoint']['sha256']
            assert value['evaluation_spec_sha256'] == lock['evaluation_spec_sha256'] == inputs['evaluation_spec']['sha256']
            assert value['metric_audit_sha256'] == sha(output / score_root / 'metric-audit.json')
            assert audit['status'] == 'PASS' and audit['pending_intents'] == audit['changed_imported_results'] == 0
            assert value['clean_metric_calls'] == value['new_inference_calls'] == value['training_steps'] == 0
            assert value['selection'] is value['fresh_test_accessed'] is False
            assert value['official_split'] == 'train' and value['role'] == 'fgd-dev'
            for row in value['rows']:
                assert row == read(output / score_root / row['sample_id'] / 'result.json')
            record.update(verified_result_status=value['status'], samples=value['samples'], sources=value['sources'],
                          remote_seal_audit_still_required=True, gate_verdict=None)
        elif args.kind == 'score':
            failure = output / 'final-score-launch/failure.json'
            if failure.exists():
                value = read(failure)
                record.update(verified_result_status=value['status'], stage=value['stage'], guard=value['guard'])
        elif args.kind == 'certificate' and status == 'COMPLETE':
            assert required_complete <= set(urls)
            value = read(output / 'f0-score-audit-contracts/result.json')
            assert value['status'] == 'PASS_F0_SCORE_RECEIPT_AUDIT_CONTRACTS'
            assert value['tests'] == 7 and value['failures'] == value['errors'] == 0
            assert value['source_hashes'] == inputs['source_hashes']
            record['verified_result_status'] = value['status']
        elif args.kind == 'audit' and status == 'COMPLETE':
            assert required_complete <= set(urls)
            value = read(output / 'f0-score-receipt-audit/result.json')
            assert value['status'] == 'PASS_ORIGINAL_F0_SCORE_RECEIPTS'
            assert value['source_hash'] == inputs['source_hashes']['f0_score_receipt_audit_v23.py']
            assert value['metric_calls'] == value['model_calls'] == value['statistical_calls'] == 0
            record['verified_result_status'] = value['status']
'''
assert source.count(marker) == 1
source = source.replace(marker, branch + marker)
source = source.replace("if (status == 'COMPLETE' and required_complete <= set(urls)) or not result.next_page_token:",
                        "if (status == 'COMPLETE' and required_complete <= set(urls)) or (status == 'ERROR' and any(p.endswith('/failure.json') for p in urls)) or not result.next_page_token:")
target = Path('.qa/v21/scripts/collect_f0_reports_v23.py')
assert not target.exists()
target.write_text(source)
py_compile.compile(str(target), doraise=True)
print(str(target))
