"""Collect bounded original report JSON; no scoring, statistics or audio."""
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
from common import redact

parser = argparse.ArgumentParser()
parser.add_argument('folder', type=Path)
parser.add_argument('--kind', required=True, choices=('original-seals', 'report-metadata', 'gate', 'assembly-certificate', 'final-pareto'))
args = parser.parse_args()
base = Path('outputs/v16_20261108T162135Z')
folder = args.folder
assert folder.parent == base / 'v20b'
docs = reenter()
assert not (folder / 'summary-collection.json').exists(), 'Preserve prior collection'
for name in ('spec.json', 'inputs.json', 'submission.json', 'submission-result.json'):
    p = folder / name
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(p)]) == p.read_bytes(), p
spec, inputs, identity, submitted = [read(folder / n) for n in
    ('spec.json', 'inputs.json', 'submission.json', 'submission-result.json')]
allowed = {'aajayagh','lquangnhtt','sirvesta128','mnhcutephoomaique',
           'vientaifjs','tietietie','cementtttt','tnpham1710'}
ref = identity['ref'].removeprefix('/code/')
assert spec['account'] in allowed and not spec['gpu'] and identity['version'] == 1
assert ref.split('/')[0] == spec['account'] and ref.split('/')[1].startswith('sc203-')
assert submitted['status'] == 'SUBMITTED_VERIFIED_PRIVATE_CPU' and submitted['ref'] == ref
for line in subprocess.check_output(['ps', '-axo', 'pid,command'], text=True).splitlines()[1:]:
    pid, command = line.strip().split(None, 1)
    if int(pid) not in (os.getpid(), os.getppid()) and ' -lc ' not in command:
        assert not ('collect' in command and str(folder) in command), 'Original collector active'
if args.kind == 'original-seals':
    assert folder.name.startswith('blend-plan-f0-seals-') and '-pcm16-' in folder.name
    root = 'f0-original-seals'
elif args.kind == 'report-metadata':
    assert folder.name == 'blend-plan-report-metadata-pcm16-v23'
    root = 'pareto-report-manifest'
elif args.kind == 'gate':
    assert folder.name in ('fgd-f0-gate-v23', 'dft-f0-gate-v23')
    root = 'final-gate-launch'
elif args.kind == 'assembly-certificate':
    assert folder.name == 'blend-plan-final-assembly-check-v23'
    root = 'final-pareto-contracts'
else:
    assert folder.name == 'blend-plan-final-report-v23'
    root = 'final-pareto-report'
required = {'offline-bootstrap/result.json', root + '/result.json'}
if args.kind == 'gate':
    required |= {root + '/gate.json', root + '/intent.json'}
elif args.kind == 'assembly-certificate':
    required.add(root + '/tests.log')
elif args.kind == 'final-pareto':
    required |= {root + '/' + name for name in ('intent.json', 'audit.json', 'report.json')}
wanted = required | {root + '/failure.json'}
cap = 25_000_000
free = shutil.disk_usage('.').free
assert free >= 60_000_000_000 and free - cap * len(wanted) >= 50_000_000_000
dest = base / 'v23/final-report-collections' / utc().replace(':', '')
dest.mkdir(parents=True)
progress('PRE-STEP v23/selected final report ' + folder.name + ': authority=W.6/5b; '
    'duplicate check=immutable original identity, no prior summary or active collector; account=' +
    spec['account'] + '/CPU/GPU=0. Selected JSON only; maximum transfer bytes=' + str(cap * len(wanted)) +
    ', projected free=' + str(free-cap*len(wanted)) + '. No audio, score, gate or bootstrap computation.')
os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home() / '.config/sc203')
from remote_v20c import Session
from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest, ApiListKernelSessionOutputRequest
import requests
original_send = requests.adapters.HTTPAdapter.send
def bounded(adapter, request, **kwargs):
    kwargs['timeout'] = (20,45)
    return original_send(adapter, request, **kwargs)
requests.adapters.HTTPAdapter.send = bounded
session = None
paths = [dest]
record = dict(utc=utc(), documents=docs, kind=args.kind, original=identity,
    maximum_transfer_bytes=cap*len(wanted), disk_free_before=free, files=[],
    metric_calls=0, statistical_calls=0, new_jobs=0, audio_bytes=0, gpu_hours=0)
try:
    session = Session(spec['account'], dest/'transport',
        {'GetKernelSessionStatus','GetKernel','ListKernelSessionOutput'}, read_only_account_lock=True)
    status = session.api.kernels_status(ref).status.name
    (folder/'latest-status.json').write_text(json.dumps(dict(utc=utc(),ref=ref,status=status))+'\n')
    paths.append(folder/'latest-status.json')
    record['remote_status'] = status
    if status not in ('COMPLETE','ERROR','CANCELLED','CANCEL_ACKNOWLEDGED'):
        record['status'] = 'PRESERVE_ORIGINAL_ACTIVE_OWNER'
    else:
        request = ApiGetKernelRequest()
        request.user_name, request.kernel_slug = ref.split('/')
        with session.api.build_kaggle_client() as client:
            kernel = client.kernels.kernels_api_client.get_kernel(request)
        assert kernel.metadata.is_private and not kernel.metadata.enable_gpu
        assert kernel.metadata.current_version_number == identity['version']
        assert hashlib.sha256(kernel.blob.source.encode()).hexdigest() == spec['script_sha256']
        request = ApiListKernelSessionOutputRequest()
        request.user_name, request.kernel_slug = ref.split('/')
        urls, tokens, logs = {}, set(), []
        for _ in range(1000):
            with session.api.build_kaggle_client() as client:
                output = client.kernels.kernels_api_client.list_kernel_session_output(request)
            logs.append(output.log or '')
            for entry in output.files:
                if entry.file_name in wanted:
                    assert entry.file_name not in urls
                    urls[entry.file_name] = entry.url
            if required <= urls.keys() or not output.next_page_token or (status != 'COMPLETE' and root+'/failure.json' in urls):
                break
            assert output.next_page_token not in tokens
            tokens.add(output.next_page_token)
            request.page_token = output.next_page_token
        else:
            raise ValueError('Selected original output listing incomplete')
        (dest/'kernel.redacted.log').write_text(redact('\n'.join(logs)).replace(str(Path.home()),'<HOME>'))
        target_root, ledger = folder/'collected-summary', folder/'selected-downloads.jsonl'
        previous = {p['path']:p for p in map(json.loads,ledger.read_text().splitlines())} if ledger.exists() else {}
        for name, remote_url in sorted(urls.items()):
            target = target_root/name
            if target.exists():
                pin = previous[str(target)]
                assert sha(target) == pin['sha256'] and target.stat().st_size == pin['bytes']
            elif args.kind == 'assembly-certificate':
                assert result['status'] == 'PASS_FINAL_PARETO_ASSEMBLY_CONTRACTS'
                assert result['tests'] == inputs['expected_tests'] == 7
                assert result['failures'] == result['errors'] == 0
                assert result['source_hashes'] == inputs['source_hashes']
                assert all(result[k] == 0 for k in ('metric_calls','model_calls','gpu_hours'))
            elif args.kind == 'final-pareto':
                assert result['status'] == 'COMPLETE_ORIGINAL_SEALED_PARETO_REPORT'
                assert result['contract'] == 'SC203_V23_FINAL_PARETO_ASSEMBLY_V1'
                assert result['sources'] == 64 and result['samples'] == 448
                assert result['binding'] == {key: inputs[key] for key in (
                    'certificate','metadata_ref','metadata_result','exports','source_hashes','frozen_plan')}
                assert set(result['files']) == {'intent.json','audit.json','report.json'}
                assert all(sha(target_root/root/name) == digest for name,digest in result['files'].items())
                assert result['statistical_calls'] == 1
                assert all(result[k] == 0 for k in ('metric_calls','f0_gate_calls','model_calls','audio_bytes','gpu_hours','scientific_gate_changes'))
                assert result['fresh_test_accessed'] is result['self_switch_allowed'] is False
            else:
                url = urlsplit(remote_url)
                assert url.scheme == 'https' and (url.hostname == 'www.kaggleusercontent.com' or url.hostname.endswith(('.googleapis.com','.googleusercontent.com')))
                session.storage_hosts.add(url.hostname)
                target.parent.mkdir(parents=True,exist_ok=True)
                partial = target.with_name(target.name+'.partial-'+utc().replace(':',''))
                with session.requests.Session() as http, http.get(remote_url,stream=True) as response:
                    assert response.status_code == 200
                    size = 0
                    with partial.open('xb') as stream:
                        for block in response.iter_content(1024*1024):
                            size += len(block)
                            assert size <= cap and not Path('STOP').exists()
                            stream.write(block)
                assert not target.exists()
                partial.rename(target)
                pin = dict(path=str(target),sha256=sha(target),bytes=size)
                with ledger.open('a') as stream:
                    stream.write(json.dumps(pin)+'\n')
            record['files'].append(pin)
        if status == 'COMPLETE':
            assert required <= urls.keys(), 'Complete original reports missing'
            result = read(target_root/root/'result.json')
            if args.kind == 'original-seals':
                assert result['status'] == 'COMPLETE_ORIGINAL_SEAL_EXPORT'
                assert result['contract'] == 'SC203_V23_COMPACT_ORIGINAL_SEALS_V2_PCM16'
                binding = result['binding']
                for key in ('account','certificate','manifest','groups','runtime','source_hashes'):
                    assert binding[key] == inputs[key], key
                assert result['owners'] == sorted(g['ref'] for g in inputs['groups'])
                assert all(result[k] == 0 for k in ('metric_calls','statistical_calls','gate_calls','model_calls','gpu_hours','audio_bytes'))
            elif args.kind == 'report-metadata':
                assert result['status'] == 'PASS_COMPLETE_PARETO_REPORT_METADATA'
                assert result['source_hashes'] == inputs['source_hashes']
                assert result['sources'] == 64 and result['samples'] == 448 and result['cells'] == 6720
                assert all(result[k] == 0 for k in ('metric_calls','statistical_calls','model_calls','gpu_hours'))
                assert result['f0_gate_repeated'] is False and result['full_seal_union_complete'] is False
            else:
                assert result['status'] == 'COMPLETE_UNCHANGED_FULL_SUPPORT_F0_GATE'
                assert result['arm'] == inputs['gate']['arm'] and result['sources'] == 64 and result['samples'] == 448
                assert result['source_hashes'] == inputs['gate']['source_hashes']
                assert result['gate_sha256'] == sha(target_root/root/'gate.json')
                assert all(result[k] == 0 for k in ('metric_calls','inference_calls','training_steps','gpu_hours')) and result['fresh_test'] is False
            record['verified_result_status'] = result['status']
        receipt = dict(utc=utc(),status=status,files=record['files'],original_ref=ref,
            original_version=1,original_kernel_id=identity['kernel_id'],
            metadata_only='Selected final report JSON',full_output_inventory_collected=False)
        with (folder/'summary-collection.json').open('x') as stream:
            json.dump(receipt,stream,indent=2)
            stream.write('\n')
        paths += [target_root,ledger,folder/'summary-collection.json']
        record['status'] = 'COLLECTED_SELECTED_ORIGINAL_REPORTS'
except BaseException as exc:
    record.update(status='PARKED_REPORT_OBSERVER',error_type=type(exc).__name__,
        message=redact(str(exc)).replace(str(Path.home()),'<HOME>'))
finally:
    if session:
        session.close()
    requests.adapters.HTTPAdapter.send = original_send
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
progress('RESULT v23/selected final report '+folder.name+': '+record['status']+'; evidence='+str(dest/'receipt.json'))
checkpoint('v23 collect original final report '+folder.name,
    'Complete original seal exports and metadata audit; preserve active F0 gates and Pareto scorers. Bind complete raw-seal union and report on Kaggle only after all owners finish.',paths)
print(json.dumps({k:record.get(k) for k in ('status','remote_status','verified_result_status','error_type','message')}),flush=True)
if record['status'] == 'PARKED_REPORT_OBSERVER':
    raise SystemExit(2)
