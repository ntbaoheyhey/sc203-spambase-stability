"""Submit one unique matched CPU recovery after committed preflight checks."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v16', '.qa/v21/scripts']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from cpu_f0_budget_v22 import validate_cpu_matched_plans


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
    return dict(path=str(path), sha256=sha(path))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('arm', choices=['FGD', 'DFT'])
    args = parser.parse_args()
    documents = reenter()
    root = Path('outputs/v16_20261108T162135Z')
    base = root / 'v20b'
    prep_path = root / 'v22/cpu-f0-launch-binding-v1/receipt.json'
    prep = read(pin(prep_path)['path'])
    assert prep['status'] == 'BOUND_MATCHED_CPU_RECOVERY_PENDING_PRIVATE_PREFLIGHT'
    plans = read(pin(prep['matched_plans']['path'])['path'])
    assert pin(prep['matched_plans']['path']) == prep['matched_plans']
    budgets = validate_cpu_matched_plans(plans)
    assert budgets == prep['budgets']
    for key in ('original_profile', 'original_contracts'):
        assert pin(prep[key]['path']) == prep[key]
    folder = base / (args.arm.lower() + '-f0-cpu-r1-v22')
    assert str(folder) in prep['folders']
    spec = read(pin(folder / 'spec.json')['path'])
    inputs = read(pin(folder / 'inputs.json')['path'])
    assert pin(spec['script'])['sha256'] == spec['script_sha256']
    assert not spec['gpu'] and spec['account'] == inputs['account'] == 'lquangnhtt'
    assert spec['timeout_s'] == prep['timeout_seconds']
    assert inputs['cpu_oracle']['arm'] == args.arm
    for key in ('training', 'execution'):
        assert inputs['cpu_oracle'][key] == plans[args.arm][key]
    assert inputs['cpu_oracle']['matched_plans'] == prep['matched_plans']
    original = base / (args.arm.lower() + '-f0-oracle-v22')
    assert read(original / 'latest-status.json')['status'] == 'ERROR'
    accounting = read(pin(original / 'gpu-accounting.json')['path'])
    assert accounting['status'] == 'TERMINAL_WITHIN_RESERVED_BOUND'
    assert accounting['terminal_status'] == 'ERROR' and not accounting['pending_reservation']
    operation = read(pin(root / 'v21/operations/plan-access-verify-2026-11-11T182509.126208+0000/result.json')['path'])
    assert operation['passed'] and operation['status'] == 'RECIPIENT_METADATA_LISTINGS_AND_LOCAL_PINS_VERIFIED'
    assert pin(operation['receipt']['path']) == operation['receipt']
    access = read(operation['receipt']['path'])
    assert access['account'] == spec['account']
    assert pin(access['plan']['path']) == access['plan'] == operation['plan']
    plan = read(access['plan']['path'])
    assert str(folder) in plan['same_inputs_for']
    assert set(plan['jobs'][0]['source_refs']) == set(spec['kernels'])
    assert set(plan['jobs'][0]['datasets']) == set(spec['datasets'])
    assert set(item['ref'] for item in access['inputs']) == set(spec['kernels'])
    for item in access['inputs']:
        assert pin(item['receipt']['path']) == item['receipt']
    assert all(not (folder / name).exists() for name in ('submission-intent.json', 'submission.json', 'submission-result.json'))
    assert not any(row['ref'].removeprefix('/code/') == spec['ref'] for row in read(base / 'kaggle-runs.json')['runs'])
    dest = root / 'v22/cpu-f0-first-submissions' / (args.arm.lower() + '-' + utc().replace(':', ''))
    dest.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(__file__, dest / Path(__file__).name)
    progress('PRE-STEP v22/' + args.arm + ' CPU recovery first submission: authority=v22 2/5b/5e; '
             'duplicate check=original CUDA attempt terminal and accounted, unique CPU folder has no intent, '
             'identity or registry ref; account=lquangnhtt/CPU/GPU=0. Matched full recipe, measured session '
             'envelope, runtime certificate and original recipient pins verified; one diagnosed recovery, no gate change.')
    environment = dict(os.environ, KAGGLE_CONFIG_DIR=str(Path.home() / '.config/sc203'))
    launched = subprocess.run(['.qa/v15-remote/bin/python', 'scripts/v20/kaggle_job.py', 'submit', str(folder)],
                              env=environment, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    from common import redact
    (dest / 'command.redacted.log').write_text(redact(launched.stdout).replace(str(Path.home()), '<HOME>'))
    result = read(folder / 'submission-result.json') if (folder / 'submission-result.json').exists() else dict(status='NO_RECEIPT_RECONCILE')
    record = dict(utc=utc(), arm=args.arm, documents=documents, preparation=pin(prep_path),
                  access=operation['receipt'], budget=budgets[args.arm], result=result,
                  returncode=launched.returncode, remote_retries=0, metric_calls=0, gpu_hours=0)
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    paths = [dest, folder, base / 'kaggle-runs.json', 'registry/v20-runs.jsonl']
    if result['status'] != 'SUBMITTED_VERIFIED_PRIVATE_CPU':
        blocked = Path('docs/v21/BLOCKED.md')
        with blocked.open('a') as stream:
            stream.write('\n## ' + utc() + ' — ' + args.arm + ' CPU recovery submission parked\n\n'
                '- Item: ' + result['status'] + '.\n- Evidence: `' + str(dest / 'receipt.json') + '`.\n'
                '- Attempts: one unique recovery submission; no automatic retry.\n'
                '- Next alternative: reconcile the original identity and diagnose the saved transport before any action.\n'
                '- User decision: none for diagnosis; no gate or integrity waiver.\n')
        paths.append(blocked)
    progress('RESULT v22/' + args.arm + ' CPU recovery first submission: ' + result['status'] + '; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 first-submit ' + args.arm + ' matched CPU recovery',
               'Preserve submitted CPU recovery owners; first-submit only an absent matched arm, then monitor '
               'both and original blend-dev-source-03-v22. Complete full-train-dev F0 gates before F1.', paths)
    print(json.dumps(dict(status=result['status'], receipt=str(dest / 'receipt.json'))), flush=True)


if __name__ == '__main__':
    main()
