"""Guarded fixed-baseline GPU actions; no training, metric call, or automatic retry."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc

BASE = Path('outputs/v16_20261108T162135Z/v20b')
ROOT = BASE.parent/'v21'


def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(8*1024*1024), b''):
            h.update(block)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['assets', 'submit', 'poll', 'collect-json', 'accounting'])
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    docs = reenter()
    folder = args.folder
    assert folder.parent == BASE and folder.name.startswith('baseline-gen-')
    spec, inputs = read(folder/'spec.json'), read(folder/'inputs.json')
    plan = ROOT/('baseline-gen-pilot-distribution-v1.json' if folder.name == 'baseline-gen-dev-pilot'
                 else 'baseline-generation-parts-v2/distribution.json')
    assert subprocess.check_output(['git','show','HEAD:'+str(plan)]) == plan.read_bytes()
    job, = [j for j in read(plan)['jobs'] if j['folder'] == str(folder)]
    assert spec['gpu'] and inputs['training'] is False and inputs['metric_calls'] == 0
    assert inputs['fresh_test'] is False and inputs['model_downloads_allowed'] is False
    assert all(row['role'] == 'fgd-dev' and row['official_split'] == 'train' for row in inputs['rows'])
    for path in [folder/'spec.json', folder/'inputs.json', Path(spec['script'])]:
        assert subprocess.check_output(['git', 'show', 'HEAD:'+str(path)]) == path.read_bytes()
    assert sha(spec['script']) == spec['script_sha256']
    if args.action == 'submit':
        assert not (folder/'submission-intent.json').exists() and not (folder/'submission.json').exists()
        asset_receipt = read(folder/'asset-verification.json')
        assert asset_receipt['status'] == 'VERIFIED_PRIVATE_MODEL_MAPPING' and asset_receipt['spec_sha256'] == sha(folder/'spec.json')
        access = [read(p) for p in (ROOT/'recipient-verification').glob('*/result.json')]
        access = [r for r in access if r['account'] == spec['account'] and r['status'] == 'RECIPIENT_METADATA_LISTINGS_AND_LOCAL_PINS_VERIFIED' and r['plan']['sha256'] == sha(plan)]
        assert access, 'Successful original-input recipient verification required'
        assert set(spec['kernels']) == {r['ref'] for r in access[-1]['inputs']}
        for row in access[-1]['inputs']:
            assert sha(row['receipt']['path']) == row['receipt']['sha256']
        assert not any(r['ref'] == spec['ref'] for r in read(BASE/'kaggle-runs.json')['runs'])
        assert len(inputs['rows'])*inputs['conservative_seconds_per_clip']+600 < inputs['worker_timeout_s'] < spec['timeout_s']
        if 'required_pilot' in job:
            pin = job['required_pilot']
            pilot_path = Path(pin['path'])
            pilot = read(pilot_path)
            assert pilot['status'] == pin['expected_status']
            assert pilot['samples'] == 7 and pilot['sources'] == 1
            collection = read(pilot_path.parents[2]/'metadata-collection.json')
            assert any(row['path'] == str(pilot_path) and row['sha256'] == sha(pilot_path)
                       for row in collection['files'])
            assert all(sha(row['path']) == row['sha256'] for row in collection['files'])
            assert max(pilot['seconds_per_clip'])*2 <= inputs['conservative_seconds_per_clip']
            assert len(inputs['rows'])*max(pilot['seconds_per_clip'])*2+1200 < inputs['worker_timeout_s']
            assert not {r['id'] for r in pilot['rows']} & {r['id'] for r in inputs['rows']}
            mapping = read(job['asset_mapping'])
            assert mapping['status'] == 'verified_private' and mapping['account'] == spec['account']
            assert mapping['plan_sha256'] == sha(plan) and mapping['spec_sha256'] == sha(folder/'spec.json')
            for pin in mapping['receipts']:
                assert sha(pin['path']) == pin['sha256']
    elif args.action not in ['assets']:
        assert (folder/'submission.json').exists()
    if args.action == 'collect-json':
        assert not (folder/'metadata-collection.json').exists(), 'Use original collection receipt'
    if args.action == 'assets':
        assert not (folder/'asset-verification.json').exists()
    progress('PRE-STEP 5e/baseline GPU '+args.action+' '+folder.name+': authority=AUTHORIZATION.md fix-3 train-dev baseline queue; duplicate check=committed original bundle, source support and submission/collection intents; account='+spec['account']+'; quota='+('fresh exact-account check and conservative reservation inside submit_gpu before a sole SaveKernel' if args.action == 'submit' else 'read-only/zero new GPU reservation')+'. No training, metric or test-data action.')
    dest = ROOT/'operations'/('baseline-'+args.action+'-'+utc().replace(':', ''))
    dest.mkdir(parents=True, exist_ok=False)
    result = dict(utc=utc(), action=args.action, folder=str(folder), account=spec['account'], reentry_documents=docs, automatic_retry=False)
    paths = [dest]
    if args.action == 'assets':
        from remote_v20c import Session
        from common import redact
        session = None
        try:
            pin = job['dataset_evidence']
            assert sha(pin['path']) == pin['sha256']
            old = read(pin['path'])
            assert old['status'] == 'verified_private' and old['account'] == spec['datasets'][0].split('/')[0]
            assert spec['datasets'] == [old['dataset']]
            local_root = Path('../sonicmaster-kaggle/.qa/kaggle-inputs/assets')
            checked = []
            for asset in inputs['assets']['files']:
                name = asset['role']+'__'+asset['path'].replace('/', '__')
                local = local_root/name
                assert local.stat().st_size == asset['bytes']
                assert digest(local) == asset['sha256'] == old['files'][name]['sha256']
                checked.append(dict(name=name, bytes=asset['bytes'], sha256=asset['sha256']))
            if 'asset_mapping' in job:
                mapping = read(job['asset_mapping'])
                assert mapping['status'] == 'verified_private' and mapping['account'] == spec['account']
                assert mapping['plan_sha256'] == sha(plan) and mapping['spec_sha256'] == sha(folder/'spec.json')
                assert mapping['file_pins'] == old['files']
                for pin in mapping['receipts']:
                    assert sha(pin['path']) == pin['sha256']
                    verified = read(pin['path'])
                    assert verified['status'] == 'RECIPIENT_PRIVATE_MODEL_MAPPING_VERIFIED'
                    assert verified['private'] and verified['dataset'] == old['dataset']
                sizes = verified['remote_names_sizes']
                version = mapping['dataset_version']
            else:
                session = Session(spec['account'], dest/'transport', {'ListDatasets', 'ListDatasetFiles'}, read_only_account_lock=True)
                session.operation = 'v21_fixed_baseline_verify_private_model_dataset'
                matches = []
                for page in range(1, 101):
                    rows = session.api.dataset_list(mine=True, page=page)
                    matches.extend(r for r in rows if r.ref.removeprefix('/datasets/') == old['dataset'])
                    if not rows:
                        break
                else:
                    raise RuntimeError('Incomplete owner dataset inventory')
                assert len(matches) == 1 and matches[0].is_private
                listing = session.api.dataset_list_files(old['dataset'], page_size=100)
                assert not listing.next_page_token
                sizes = {f.name: f.total_bytes for f in listing.dataset_files}
                version = matches[0].current_version_number
            assert sizes == {name: pin['bytes'] for name, pin in old['files'].items()}
            value = dict(utc=utc(), status='VERIFIED_PRIVATE_MODEL_MAPPING', account=spec['account'], dataset=old['dataset'], dataset_version=version, private=True, spec_sha256=sha(folder/'spec.json'), prior_mapping=job['dataset_evidence'], local_model_pins=checked, remote_names_sizes=sizes, mounted_byte_verification='Mandatory before model load in committed worker', metric_calls=0, new_jobs=0)
            with (folder/'asset-verification.json').open('x') as stream:
                json.dump(value, stream, indent=2)
                stream.write('\n')
            paths.append(folder/'asset-verification.json')
            result.update(status=value['status'], returncode=0)
        except BaseException as exc:
            result.update(status='PARKED_DIAGNOSE_NO_JOB', returncode=2, error_type=type(exc).__name__, message=redact(str(exc)), http_status=getattr(exc, 'status', None))
        finally:
            if session is not None:
                session.close()
    else:
        if args.action == 'submit':
            command = ['.qa/v15-remote/bin/python', '.qa/v21/scripts/submit_gpu_after_local_lock.py', str(folder)]
        elif args.action == 'accounting':
            command = ['.qa/v15-remote/bin/python', 'scripts/v20/reconcile_gpu.py', folder.name]
        else:
            command = ['.qa/v15-remote/bin/python', 'scripts/v20/kaggle_job.py', args.action, str(folder)]
        env = dict(os.environ, KAGGLE_CONFIG_DIR=str(Path.home()/'.config/sc203'))
        with (dest/'command.log').open('x') as stream:
            run = subprocess.run(command, env=env, stdout=stream, stderr=subprocess.STDOUT)
        raw = (dest/'command.log').read_text()
        (dest/'command.redacted.log').write_text(raw.replace(str(Path.home()), '<HOME>'))
        paths = [dest/'command.redacted.log', dest/'result.json']
        result.update(returncode=run.returncode, status='COMPLETED_OPERATION' if run.returncode == 0 else 'PARKED_DIAGNOSE_NO_RETRY')
        if args.action == 'submit':
            result['submission_result'] = read(folder/'submission-result-after-local-lock.json')
            if result['submission_result']['status'] != 'SUBMITTED_VERIFIED_PRIVATE_T4':
                result['status'] = 'PARKED_RECONCILE_NO_RESUBMIT'
                result['returncode'] = 2
            paths += [folder, BASE/'kaggle-runs.json', 'registry/v20-gpu-ledger.jsonl', 'registry/v20-runs.jsonl']
        elif args.action == 'accounting':
            paths += [folder/'gpu-accounting.json', 'registry/v20-gpu-ledger.jsonl']
        else:
            paths += [folder/'polls']
            for name in ['latest-status.json', 'metadata-collection.json']:
                if (folder/name).exists():
                    paths.append(folder/name)
            if args.action == 'collect-json' and (folder/'metadata-collection.json').exists():
                paths.append(folder/'collected')
    (dest/'result.json').write_text(json.dumps(result, indent=2)+'\n')
    progress('RESULT 5e/baseline GPU '+args.action+' '+folder.name+': '+result['status']+'; evidence='+str(dest/'result.json'))
    checkpoint('v21 baseline '+args.action+' '+folder.name, 'Continue original Phase R monitoring and train-dev baseline work; collect each terminal job once, reconcile GPU receipts, and keep FGD training gated.', paths)
    print(json.dumps(dict(receipt=str(dest/'result.json'), status=result['status'], returncode=result['returncode'])), flush=True)
    if result['returncode']:
        raise SystemExit(result['returncode'])


if __name__ == '__main__':
    main()
