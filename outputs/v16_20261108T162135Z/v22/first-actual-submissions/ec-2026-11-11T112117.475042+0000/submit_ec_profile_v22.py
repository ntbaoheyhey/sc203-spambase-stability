"""First actual EC-recovery/profile requests, preserving all prior local evidence."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

ROOT = Path('outputs/v16_20261108T162135Z')
BASE = ROOT / 'v20b'


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), str(path)
    return dict(path=str(path), sha256=sha(path))


def remote_once(action, folder):
    import remote
    import common
    original_mutex = remote.mutex

    def bounded_controller(kind='cpu-worker'):
        if kind != 'remote-controller':
            return original_mutex(kind)
        handle = (common.OUT / ('.' + kind + '.lock')).open('a')
        start = time.monotonic()
        while True:
            common.stop()
            try:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return handle
            except BlockingIOError:
                if time.monotonic() - start >= 45:
                    handle.close()
                    raise
                time.sleep(0.5)

    remote.mutex = bounded_controller
    try:
        if action == 'ec':
            import kaggle_job
            original_put, original_registry = kaggle_job.put, kaggle_job.registry
            old = folder / 'submission-result.json'
            new = folder / 'submission-result-first-remote.json'
            before = sha(old)
            assert not new.exists()

            def preserving_put(path, value):
                return original_put(new if Path(path) == old else path, value)

            def unique_registry(row):
                row = dict(row, run_id=folder.name + '-first-remote', evidence=common.artifact(new))
                return original_registry(row)

            kaggle_job.put, kaggle_job.registry = preserving_put, unique_registry
            try:
                kaggle_job.submit(folder, read(folder / 'spec.json'))
            finally:
                kaggle_job.put, kaggle_job.registry = original_put, original_registry
                assert sha(old) == before, 'Prior local-lock result must remain byte-identical'
        else:
            import submit_gpu
            sys.argv = ['scripts/v20/submit_gpu.py', str(folder)]
            submit_gpu.main()
    finally:
        remote.mutex = original_mutex


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('ec', 'profile'))
    parser.add_argument('--remote', action='store_true')
    args = parser.parse_args()
    folder = BASE / ('train-ec-p21-r1-v22' if args.action == 'ec' else 'f0-profile-v22')
    if args.remote:
        remote_once(args.action, folder)
        return
    documents = reenter()
    for line in subprocess.check_output(['ps','-axo','pid,command'], text=True).splitlines():
        if ' -lc ' not in line and '.qa/v21/scripts/dispatch_train_cache_v22.py --accounts' in line:
            raise SystemExit('Preserve active original dispatcher; no request made')
    spec = read(folder / 'spec.json')
    inputs = read(folder / 'inputs.json')
    assert spec['account'] == 'lquangnhtt' and spec['gpu'] == (args.action == 'profile')
    for path in (folder / 'spec.json', folder / 'inputs.json', Path(spec['script'])):
        pin(path)
    assert sha(spec['script']) == spec['script_sha256']
    assert not (folder / 'submission-intent.json').exists() and not (folder / 'submission.json').exists()
    assert not any(row['ref'] == spec['ref'] for row in read(BASE / 'kaggle-runs.json')['runs'])
    if args.action == 'ec':
        prior = read(folder / 'submission-result.json')
        assert prior['error_type'] == 'BlockingIOError' and prior['http_status'] is None
        assert not list((folder / 'submission-transport').glob('http-*.json'))
        assert not (folder / 'submission-transport/identity.json').exists()
        preparation = pin(ROOT / 'v22/train-ec-packaging-recovery-v1/receipt.json')
        assert read(preparation['path'])['isolated_synthetic_tests'] == 11
        access = ROOT / 'v21/recipient-verification/2026-11-11T105128.752024+0000/result.json'
        verification = read(access)
        assert verification['status'] == 'RECIPIENT_METADATA_LISTINGS_AND_LOCAL_PINS_VERIFIED'
        assert verification['account'] == spec['account']
        assert set(spec['kernels']) == {row['ref'] for row in verification['inputs']}
        access_pin = pin(access)
        for row in verification['inputs']:
            assert sha(row['receipt']['path']) == row['receipt']['sha256']
        result_name = 'submission-result-first-remote.json'
    else:
        assert not (folder / 'submission-result.json').exists()
        preparation = pin(ROOT / 'v22/matched-device-profile-v1/receipt.json')
        prep = read(preparation['path'])
        assert spec['timeout_s'] == prep['session_timeout_seconds'] == 900
        assert inputs['scientific_training'] is False and inputs['real_audio'] is False and inputs['metric_calls'] == 0
        assert spec['kernels'] == []
        assert spec['datasets'] == read(BASE / 'train-ec-p21-v22/spec.json')['datasets']
        for key in ('runtime', 'sigma', 'model_evidence'):
            assert pin(prep[key]['path']) == prep[key]
        assert read(prep['runtime']['path'])['status'] == 'PASS_SYNTHETIC_PAIRED_F0_CONTRACTS'
        assert read(inputs['phase_r_audit']['path'])['status'] == 'PASS'
        assert read(inputs['phase_r_analysis']['path'])['decision_branch'] == 'CODEC_G2_ALLOWED'
        for key in ('phase_r_audit', 'phase_r_analysis'):
            assert pin(inputs[key]['path']) == inputs[key]
        access_pin = pin(ROOT / 'v22/binary-summary-reconciliation-v1/receipt.json')
        result_name = 'submission-result.json'
    progress('PRE-STEP v22/first actual ' + args.action + ' submission: authority=AUTHORIZATION.md v22 V.4/F0, fix-1 and section 5e; duplicate check=committed immutable bundle and original proof, absent remote intent/identity and registry ref, original dispatcher finished; account=lquangnhtt; quota=' + ('fresh real quota and conservative two-device reservation within submit_gpu' if args.action == 'profile' else 'CPU only/GPU=0') + '. Preserve local-lock failure; bounded mutex wait, zero automatic remote retries. Profile uses synthetic inputs only and is charged to both pilot arm caps.')
    dest = ROOT / 'v22/first-actual-submissions' / (args.action + '-' + utc().replace(':', ''))
    dest.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(__file__, dest / Path(__file__).name)
    env = dict(os.environ, KAGGLE_CONFIG_DIR=str(Path.home() / '.config/sc203'))
    with (dest / 'command.log').open('x') as stream:
        run = subprocess.run(['.qa/v15-remote/bin/python', __file__, args.action, '--remote'], env=env, stdout=stream, stderr=subprocess.STDOUT)
    raw = (dest / 'command.log').read_text()
    (dest / 'command.redacted.log').write_text(raw.replace(str(Path.home()), '<HOME>'))
    result_path = folder / result_name
    result = dict(utc=utc(), action=args.action, returncode=run.returncode, documents=documents, preparation=preparation, asset_evidence=access_pin, result=read(result_path) if result_path.exists() else None, original_numerics_changed=False, automatic_remote_retries=0)
    (dest / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
    status = result['result']['status'] if result['result'] else 'NO_RECEIPT_RECONCILE'
    paths = [folder, dest / 'result.json', dest / 'command.redacted.log', dest / Path(__file__).name, BASE / 'kaggle-runs.json', 'registry/v20-runs.jsonl']
    if args.action == 'profile':
        paths.append('registry/v20-gpu-ledger.jsonl')
    progress('RESULT v22/first actual ' + args.action + ' submission: ' + status + '; evidence=' + str(dest / 'result.json'))
    checkpoint('v22 first actual ' + args.action + ' submission', 'Monitor original train-cache and EC owners and the synthetic matched T4 profile; collect each terminal result once, then bind F0 only after complete cache and measured feasibility.', paths)
    print(json.dumps(dict(status=status, receipt=str(dest / 'result.json'))), flush=True)
    if status not in ('SUBMITTED_VERIFIED_PRIVATE_CPU', 'SUBMITTED_VERIFIED_PRIVATE_T4'):
        raise SystemExit(2)


if __name__ == '__main__':
    main()
