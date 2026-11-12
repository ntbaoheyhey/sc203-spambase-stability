"""Collect selected original reports, never inherited metric trees or audio."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from urllib.parse import urlsplit

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

parser = argparse.ArgumentParser()
parser.add_argument('folder', type=Path)
parser.add_argument('--kind', choices=['report-input-certificate'], required=True)
args = parser.parse_args()
folder = args.folder
base = Path('outputs/v16_20261108T162135Z')
assert folder.parent == base / 'v20b'
docs = reenter()
assert not (folder / 'summary-collection.json').exists()
for name in ('spec.json', 'inputs.json', 'submission.json'):
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(folder / name)]) == (folder / name).read_bytes()
spec, inputs, identity = (read(folder / n) for n in ('spec.json', 'inputs.json', 'submission.json'))
assert spec['account'] in {'aajayagh', 'lquangnhtt', 'mnhcutephoomaique', 'sirvesta128',
                           'vientaifjs', 'tietietie', 'cementtttt', 'tnpham1710'}
assert not spec['gpu'] and identity['version'] == 1
remote_ref = identity['ref'].removeprefix('/code/')
assert remote_ref.split('/')[0] == spec['account']
assert remote_ref.split('/')[1].startswith('sc203-')
submitted = read(folder / 'submission-result.json')
assert submitted['status'] == 'SUBMITTED_VERIFIED_PRIVATE_CPU' and submitted['ref'] == remote_ref
assert subprocess.check_output(['git', 'show', 'HEAD:' + str(folder / 'submission-result.json')]) == (folder / 'submission-result.json').read_bytes()
for line in subprocess.check_output(['ps', '-axo', 'pid,command'], text=True).splitlines()[1:]:
    pid, command = line.strip().split(None, 1)
    if int(pid) not in (os.getpid(), os.getppid()) and ' -lc ' not in command:
        assert not ('collect' in command and str(folder) in command), 'Preserve original active collector'
if args.kind == 'report-input-certificate':
    assert folder.name == 'blend-plan-report-inputs-v23'
    cert_root = 'report-input-contracts'
    wanted = {'offline-bootstrap/result.json', cert_root + '/result.json', cert_root + '/tests.log'}
    required_complete = wanted
elif args.kind == 'mount-probe':
    assert folder.name == 'blend-plan-mount-check-v23'
    cert_root = 'pareto-mount-probe'
    wanted = {cert_root + '/result.json', cert_root + '/tests.log'}
    required_complete = wanted
elif args.kind == 'report-certificate':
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
elif args.kind in ('score-certificate', 'pq-certificate', 'pq-launch-certificate'):
    cert_root = {'score-certificate': 'blend-score-contracts', 'pq-certificate': 'f0-pq-contracts', 'pq-launch-certificate': 'f0-pq-launch-contracts'}[args.kind]
    wanted = {'offline-bootstrap/result.json', cert_root + '/result.json', cert_root + '/tests.log'}
    required_complete = wanted
elif args.kind == 'blend-certificate':
    wanted = {'offline-bootstrap/result.json', 'blend-parallel-contracts/result.json', 'blend-parallel-contracts/tests.log'}
    required_complete = wanted
elif args.kind == 'blend-render':
    wanted = {'offline-bootstrap/result.json', 'blend-parallel-render/result.json',
              'blend-parallel-render/run-lock.json', 'blend-parallel-render/failure.json'}
    wanted |= {'blend-parallel-render/' + row['id'] + '/' + name for row in inputs['rows']
               for name in ('result.json', 'render-intent.json')}
    required_complete = wanted - {'blend-parallel-render/failure.json'}
elif args.kind == 'render':
    arm = inputs['arm'].lower()
    render_root = arm + '-f0-rendered'
    assert arm in ('dft', 'fgd') and inputs['execution']['device'] == 'cpu'
    wanted = {'offline-bootstrap/result.json', 'final-render-launch/intent.json',
              'final-render-launch/result.json', 'final-render-launch/failure.json',
              render_root + '/result.json', render_root + '/run-lock.json', render_root + '/failure.json'}
    wanted |= {render_root + '/' + row['id'] + '/' + name for row in inputs['rows']
               for name in ('result.json', 'render-intent.json')}
    required_complete = wanted - {'final-render-launch/failure.json', render_root + '/failure.json'}
elif args.kind == 'score':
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
elif args.kind == 'training':
    oracle = inputs['cpu_oracle']
    arm = oracle['arm'].lower()
    steps = oracle['training']['max_steps']
    wanted = {'offline-bootstrap/result.json', 'paired-cpu-f0-launch/result.json',
              'paired-cpu-f0-launch/failure.json', 'paired-cpu-f0-launch/cpu-bootstrap.json',
              'paired-cpu-f0-launch/tests.log', arm + '-f0/result.json', arm + '-f0/config.json',
              arm + '-f0/runs.jsonl', arm + '-f0/checkpoint-' + format(steps, '06d') + '/receipt.json'}
elif args.kind == 'mount':
    wanted = {'offline-bootstrap/result.json', 'prepared-mount-verification/result.json',
              'prepared-mount-verification/failure.json'}
elif args.kind == 'io':
    wanted = {'native-dev-tests.log', 'offline-bootstrap/result.json', 'f0-dev-io-profile/result.json',
              'f0-dev-io-profile/intent.json'}
else:
    wanted = {'prepared-dataset-contracts.log'} | {'prepared-dataset-v23/' + n for n in (
        'result.json', 'failure.json', 'source-receipt.json', 'package-manifest.json', 'creation-intent.json', 'created.json')}
free = shutil.disk_usage('.').free
cap = 25_000_000
assert free >= 60_000_000_000 and free - cap * len(wanted) >= 50_000_000_000
dest = base / 'v23/selected-collections' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v23/selected original reports ' + folder.name + ': authority=W.2/W.4/W.6 and 5b; duplicate check=original immutable identity, no summary receipt/live collector; account=' + spec['account'] + '/quota=0 GPU. Only selected JSON/logs, maximum bytes=' + str(cap * len(wanted)) + ', projected free=' + str(free - cap * len(wanted)) + '. No imported metric tree, audio, latent, model or archive download.')
os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home() / '.config/sc203')
from common import redact
from remote_v20c import Session
from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest, ApiListKernelSessionOutputRequest
import requests
send = requests.adapters.HTTPAdapter.send
def bounded(adapter, request, **kwargs):
    kwargs['timeout'] = (20, 45)
    return send(adapter, request, **kwargs)
requests.adapters.HTTPAdapter.send = bounded
session = None
record = dict(utc=utc(), documents=docs, kind=args.kind, original=identity,
              requested=sorted(wanted), local_mac_audio_bytes=0, model_calls=0, metric_calls=0, new_jobs=0,
              disk_free_before=free, maximum_transfer_bytes=cap * len(wanted), files=[])
paths = [dest]
try:
    session = Session(spec['account'], dest / 'transport',
                      {'GetKernelSessionStatus', 'GetKernel', 'ListKernelSessionOutput'}, read_only_account_lock=True)
    status = session.api.kernels_status(remote_ref).status.name
    saved = dict(utc=utc(), ref=remote_ref, status=status)
    (folder / 'latest-status.json').write_text(json.dumps(saved) + '\n')
    paths.append(folder / 'latest-status.json')
    record['remote_status'] = status
    if status not in ('COMPLETE', 'ERROR', 'CANCELLED'):
        record['status'] = 'PRESERVE_ORIGINAL_ACTIVE_OWNER'
    else:
        req = ApiGetKernelRequest()
        req.user_name, req.kernel_slug = remote_ref.split('/')
        with session.api.build_kaggle_client() as client:
            kernel = client.kernels.kernels_api_client.get_kernel(req)
        assert kernel.metadata.is_private and not kernel.metadata.enable_gpu
        assert kernel.metadata.current_version_number == identity['version']
        assert hashlib.sha256(kernel.blob.source.encode()).hexdigest() == spec['script_sha256']
        req = ApiListKernelSessionOutputRequest()
        req.user_name, req.kernel_slug = remote_ref.split('/')
        urls, tokens, logs = {}, set(), []
        for _ in range(1000):
            with session.api.build_kaggle_client() as client:
                result = client.kernels.kernels_api_client.list_kernel_session_output(req)
            logs.append(result.log or '')
            for entry in result.files:
                if entry.file_name in wanted:
                    assert entry.file_name not in urls
                    urls[entry.file_name] = entry.url
            # Failure files are absent in a complete run. Do not scan thousands
            # of inherited, already-collected seals after every required report
            # has been located. The original full-list collector is preserved.
            if (status == 'COMPLETE' and required_complete <= set(urls)) or (status == 'ERROR' and any(p.endswith('/failure.json') for p in urls)) or not result.next_page_token:
                break
            assert result.next_page_token not in tokens
            tokens.add(result.next_page_token)
            req.page_token = result.next_page_token
        else:
            raise ValueError('Original output listing incomplete')
        (dest / 'kernel.redacted.log').write_text(redact('\n'.join(logs)).replace(str(Path.home()), '<HOME>'))
        output = folder / 'collected-summary'
        ledger = folder / 'selected-downloads.jsonl'
        previous = {p['path']: p for p in map(json.loads, ledger.read_text().splitlines())} if ledger.exists() else {}
        for name in sorted(urls):
            target = output / name
            if target.exists():
                pin = previous[str(target)]
                assert sha(target) == pin['sha256'] and target.stat().st_size == pin['bytes']
            else:
                url = urlsplit(urls[name])
                assert url.scheme == 'https' and (url.hostname == 'www.kaggleusercontent.com' or url.hostname.endswith(('.googleapis.com', '.googleusercontent.com')))
                session.storage_hosts.add(url.hostname)
                target.parent.mkdir(parents=True, exist_ok=True)
                partial = target.with_name(target.name + '.partial-' + utc().replace(':', ''))
                with session.requests.Session() as http, http.get(urls[name], stream=True) as response:
                    assert response.status_code == 200
                    with partial.open('xb') as stream:
                        size = 0
                        for block in response.iter_content(1024 * 1024):
                            size += len(block)
                            assert size <= cap and not Path('STOP').exists()
                            stream.write(block)
                assert not target.exists()
                partial.rename(target)
                pin = dict(path=str(target), sha256=sha(target), bytes=target.stat().st_size)
                with ledger.open('a') as stream:
                    stream.write(json.dumps(pin) + '\n')
            record['files'].append(pin)
        if args.kind == 'report-input-certificate' and status == 'COMPLETE':
            assert required_complete <= set(urls)
            value = read(output / cert_root / 'result.json')
            assert value['status'] == 'PASS_PARETO_REPORT_INPUTS'
            assert value['tests'] == 8 and value['failures'] == value['errors'] == 0
            assert value['source_hashes'] == inputs['source_hashes']
            assert all(value[k] == 0 for k in ('metric_calls', 'model_calls', 'statistical_calls', 'gpu_hours'))
            record['verified_result_status'] = value['status']
        elif args.kind == 'mount-probe' and status == 'COMPLETE':
            assert required_complete <= set(urls)
            value = read(output / cert_root / 'result.json')
            assert value['status'] == 'PASS_ORIGINAL_MOUNT_SCOPE'
            assert value['source_hashes'] == inputs['source_hashes']
            assert value['tests'] == 5 and value['failures'] == value['errors'] == 0
            assert all(o['status'] == 'VERIFIED_ORIGINAL_SCOPED_RENDER' for o in value['observations'])
            assert len(value['wheels']) == 1 and value['wheels'][0]['status'] == 'VERIFIED_PINNED_WHEELS'
            assert all(value[k] == 0 for k in ('bootstrap_calls', 'model_calls', 'metric_calls', 'audio_calls', 'statistical_calls', 'gpu_hours'))
            record['verified_result_status'] = value['status']
        elif args.kind == 'report-certificate' and status == 'COMPLETE':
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
            assert audit['pending_intents'] == audit['changed_imported_results'] == 0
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
                        if field == 'scoring_certificate':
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
        elif args.kind in ('blend-score', 'supplemental-pq'):
            failures = [p for p in [output / 'pareto-launch-failure.json', output / score_root / 'failure.json'] if p.exists()]
            record['preserved_failures'] = [dict(path=str(p), sha256=sha(p), report=read(p)) for p in failures]
        elif args.kind in ('score-certificate', 'pq-certificate', 'pq-launch-certificate') and status == 'COMPLETE':
            assert required_complete <= set(urls)
            value = read(output / cert_root / 'result.json')
            expected = ('PASS_DISJOINT_BLEND_SCORING_CONTRACTS', 14, 'orchestration_sources') if args.kind == 'score-certificate' else ('PASS_F0_PQ_OWNERSHIP_CONTRACTS', 7, 'pq_source_hashes')
            if args.kind == 'pq-launch-certificate':
                expected = ('PASS_F0_PQ_LAUNCH_CONTRACTS', 5, 'pq_execution_sources')
            assert value['status'] == expected[0] and value['tests'] == expected[1]
            assert value['failures'] == value['errors'] == 0
            assert value['source_hashes'] == inputs[expected[2]]
            assert value['original_source_hashes'] == inputs['source_hashes']
            assert value['metric_calls'] == value['model_calls'] == value['gpu_hours'] == 0
            record['verified_result_status'] = value['status']
        elif args.kind == 'blend-certificate' and status == 'COMPLETE':
            assert required_complete <= set(urls)
            value = read(output / 'blend-parallel-contracts/result.json')
            assert value['status'] == 'PASS_BLEND_PARALLEL_CONTRACTS'
            expected_tests = 13 if folder.name == 'blend-plan-routing-check-v23' else 10
            assert value['tests'] == expected_tests and value['failures'] == value['errors'] == 0
            assert value['parallel_source_hashes'] == inputs['parallel_source_hashes']
            assert value['original_source_hashes'] == inputs['source_hashes']
            assert value['metric_calls'] == value['model_calls'] == value['gpu_hours'] == 0
            record['verified_result_status'] = value['status']
        elif args.kind == 'blend-render' and status == 'COMPLETE':
            assert required_complete <= set(urls)
            value = read(output / 'blend-parallel-render/result.json')
            assert value['status'] == 'COMPLETE_UNSCORED_BLEND_RENDER'
            assert value['owner'] == inputs['render_owner'] and value['reservation'] == inputs['render_reservation']
            assert value['manifest'] == inputs['manifest']
            assert value['metric_calls'] == value['endpoint_render_calls'] == value['model_calls'] == value['gpu_hours'] == 0
            assert {r['sample_id'] for r in value['rows']} == {r['id'] for r in inputs['rows']}
            assert value['samples'] == len(inputs['rows'])
            for row in value['rows']:
                assert row == read(output / 'blend-parallel-render' / row['sample_id'] / 'result.json')
            record.update(verified_result_status=value['status'], samples=value['samples'], sources=value['sources'])
        elif args.kind == 'render' and status == 'COMPLETE':
            assert required_complete <= set(urls), 'Complete original render reports missing'
            launch = read(output / 'final-render-launch/result.json')
            value = read(output / render_root / 'result.json')
            lock = read(output / render_root / 'run-lock.json')
            assert launch['status'] == 'COMPLETE_ORIGINAL_FINAL_F0_RENDER'
            assert launch['arm'] == inputs['arm'] and launch['partition_index'] == inputs['partition_index']
            assert value['status'] == ('COMPLETE_DFT_F0_ORACLE_RENDER_PENDING_SCORE' if arm == 'dft'
                                       else 'COMPLETE_F0_ORACLE_RENDER_PENDING_SCORE')
            assert value['samples'] == launch['samples'] == len(inputs['rows'])
            assert value['sources'] == launch['sources'] == len({r['source_id'] for r in inputs['rows']})
            assert value['checkpoint_sha256'] == inputs['checkpoint']['sha256']
            assert value['evaluation_spec_sha256'] == inputs['evaluation_spec']['sha256']
            assert lock['spec']['checkpoint'] == inputs['checkpoint']
            assert value['metric_calls'] == value['training_steps'] == 0
            assert value['official_split'] == 'train' and value['role'] == 'fgd-dev'
            assert value['selection'] is value['fresh_test_accessed'] is False
            assert {r['sample_id'] for r in value['rows']} == {r['id'] for r in inputs['rows']}
            for row in value['rows']:
                assert read(output / render_root / row['sample_id'] / 'result.json') == row
            record['verified_result_status'] = value['status']
            record['samples'] = value['samples']
            record['sources'] = value['sources']
            record['session_wall_seconds'] = launch['session_wall_seconds']
        elif args.kind == 'render':
            failure = output / 'final-render-launch/failure.json'
            if failure.exists():
                value = read(failure)
                record['stage'], record['guard'] = value['stage'], value['guard']
                record['verified_result_status'] = value['status']
        elif args.kind == 'score' and status == 'COMPLETE':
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
        elif args.kind == 'training' and status == 'COMPLETE':
            value = read(output / (arm + '-f0/result.json'))
            config_path = output / (arm + '-f0/config.json')
            config = read(config_path)
            assert value['arm'] == config['arm'] == oracle['arm']
            assert config['training'] == oracle['training']
            assert config['matched_plans'] == oracle['matched_plans']
            assert value['training_target'] == 'C' and value['metric_calls'] == value['t4_count'] == 0
            assert value['fresh_test_scored'] is value['root_stop_observed'] is False
            if value['fixed_steps_complete']:
                receipt = read(output / (arm + '-f0/checkpoint-' + format(steps, '06d') + '/receipt.json'))
                assert value['status'] == 'TRAINED_PENDING_F0_DEV_GATE'
                assert value['steps'] == receipt['step'] == steps
                assert receipt['config_sha256'] == sha(config_path)
                assert receipt['matched_plans_sha256'] == oracle['matched_plans']['sha256']
                assert value['checkpoint'] == arm + '-f0/checkpoint-' + format(steps, '06d')
                record['final_checkpoint_sha256'] = receipt['adapter_sha256']
            record['verified_result_status'] = value['status']
            record['fixed_steps_complete'] = value['fixed_steps_complete']
            record['steps'] = value['steps']
            record['checkpoint_bytes_verified_on_mac'] = False
        elif args.kind == 'io' and status == 'COMPLETE':
            value = read(output / 'f0-dev-io-profile/result.json')
            assert value['status'] == 'PASS_ORIGINAL_DEV_NATIVE_IO_PROFILE'
            assert value['sources'] == 64 and value['samples'] == 448 and value['tests'] == 112
            assert value['source_hashes'] == inputs['source_hashes']
            record['verified_result_status'] = value['status']
        elif args.kind == 'mount':
            file = output / 'prepared-mount-verification' / ('result.json' if status == 'COMPLETE' else 'failure.json')
            assert file.is_file(), 'Original mount report absent'
            value = read(file)
            if status == 'COMPLETE':
                assert value['status'] == 'PASS_REAL_PRIVATE_PREPARED_F0_MOUNT'
                assert value['source_hashes'] == inputs['source_hashes']
                assert value['package_sha256'] == inputs['package_sha256']
                assert value['dataset'] == inputs['dataset']
                assert value['dataset_id'] == inputs['dataset_id']
                assert value['dataset_version'] == inputs['dataset_version']
                assert value['mounted']['members'] == inputs['member_count']
                assert all(value[k] == 0 for k in ('new_encodings', 'model_calls', 'metric_calls', 'training_steps', 'gpu_hours', 'mac_audio_bytes'))
            record['verified_result_status'] = value['status']
            record['stage'] = value.get('stage')
            record['guard'] = value.get('guard')
        elif args.kind == 'dataset':
            file = output / 'prepared-dataset-v23' / ('result.json' if status == 'COMPLETE' else 'failure.json')
            if file.exists():
                value = read(file)
                record['verified_result_status'] = value['status']
                record['stage'] = value.get('stage')
                record['guard'] = value.get('guard')
        record['missing_optional'] = sorted(wanted - set(urls))
        receipt = dict(utc=utc(), status=status, metadata_only='Selected original reports',
                       files=record['files'], original_ref=remote_ref, original_version=1,
                       original_kernel_id=identity['kernel_id'], full_output_inventory_collected=False)
        with (folder / 'summary-collection.json').open('x') as stream:
            json.dump(receipt, stream, indent=2)
            stream.write('\n')
        paths.extend([output, ledger, folder / 'summary-collection.json'])
        record['status'] = 'COLLECTED_SELECTED_ORIGINAL_REPORTS'
except BaseException as exc:
    record.update(status='PARKED_SELECTED_OBSERVER', error_type=type(exc).__name__,
                  message=redact(str(exc)).replace(str(Path.home()), '<HOME>'), http_status=getattr(exc, 'status', None))
finally:
    if session:
        session.close()
    requests.adapters.HTTPAdapter.send = send
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/selected reports ' + folder.name + ': ' + record['status'] + '; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 collect selected ' + folder.name + ' reports',
           'Collect terminal original gate/Pareto results; audit original raw seals on Kaggle before the full Pareto report. Preserve unique ownership and keep F1/F2 gated.', paths)
print(json.dumps(dict(status=record['status'], remote_status=record.get('remote_status'),
                     result=record.get('verified_result_status'), stage=record.get('stage'), guard=record.get('guard'),
                     receipt=str(dest / 'receipt.json'))), flush=True)
