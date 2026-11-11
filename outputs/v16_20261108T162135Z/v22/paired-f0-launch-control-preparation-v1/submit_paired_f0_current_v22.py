"""First-submit one immutable oracle arm after all shared preconditions pass."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16', 'src']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

ROOT = Path('outputs/v16_20261108T162135Z')
BASE = ROOT / 'v20b'


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), str(path)
    return dict(path=str(path), sha256=sha(path))


def require_first_attempt(folder, ref, runs, ledger_rows):
    """A partial submission is unresolved, never a new launch opportunity."""
    for name in ('submission-intent.json', 'submission.json', 'submission-result.json'):
        if (folder / name).exists():
            raise ValueError('Existing submission evidence: reconcile without resubmission')
    if any(row['ref'].removeprefix('/code/') == ref for row in runs):
        raise ValueError('Existing original kernel registry identity')
    if any(row['entry_id'] == folder.name + '-reservation' or row.get('kernel', '').removeprefix('/code/') == ref
           for row in ledger_rows):
        raise ValueError('Existing original GPU reservation')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('arm', choices=['FGD', 'DFT'])
    parser.add_argument('access_receipt', type=Path)
    args = parser.parse_args()
    documents = reenter()
    prep_path = ROOT / 'v22/paired-f0-launch-binding-v2/receipt.json'
    prep = read(pin(prep_path)['path'])
    assert prep['status'] == 'BOUND_MATCHED_F0_PENDING_PRIVATE_PREFLIGHT'
    assert all(pin(value['path']) == value for value in prep['original_cache'].values())
    cache = read(prep['original_cache']['result']['path'])
    assert cache['status'] == 'PASS_COMPLETE_ORIGINAL_TRAIN_CACHE_CPU_AUDIT'
    assert cache['complete_original_source_support'] and cache['sources'] == 570
    for name in ('device_profile', 'accounting', 'matched_plans', 'compact_transport'):
        assert pin(prep[name]['path']) == prep[name]
    folder = BASE / (args.arm.lower() + '-f0-oracle-v22')
    assert str(folder) in prep['folders']
    spec = read(pin(folder / 'spec.json')['path'])
    inputs = read(pin(folder / 'inputs.json')['path'])
    assert pin(spec['script'])['sha256'] == spec['script_sha256']
    assert spec['gpu'] and spec['account'] == inputs['account'] == 'lquangnhtt'
    assert inputs['oracle']['arm'] == args.arm
    from sonic_panel.paired_decoder_training import validate_matched_plans
    plans = read(prep['matched_plans']['path'])
    budget = validate_matched_plans(plans)[args.arm]
    assert inputs['oracle']['matched_plans'] == prep['matched_plans']
    assert spec['timeout_s'] == plans[args.arm]['execution']['remote_timeout_seconds']
    for key in ('training', 'execution'):
        assert inputs['oracle'][key] == plans[args.arm][key]
    reservation = 2 * (spec['timeout_s'] + 600) / 3600
    assert reservation + plans[args.arm]['feasibility']['prior_f0_t4_seconds'] / 3600 <= 8 + 1e-12
    access = read(pin(args.access_receipt)['path'])
    assert access['status'] == 'RECIPIENT_METADATA_LISTINGS_AND_LOCAL_PINS_VERIFIED'
    assert access['account'] == spec['account']
    plan = read(pin(access['plan']['path'])['path'])
    assert pin(access['plan']['path']) == access['plan']
    assert len(plan['jobs']) == 1 and plan['jobs'][0]['account'] == spec['account']
    assert set(plan['jobs'][0]['source_refs']) == set(spec['kernels'])
    assert set(plan['jobs'][0]['datasets']) == set(spec['datasets'])
    assert set(row['ref'] for row in access['inputs']) == set(spec['kernels'])
    for item in access['inputs']:
        assert pin(item['receipt']['path']) == item['receipt']
    ledger = Path('registry/v20-gpu-ledger.jsonl')
    require_first_attempt(folder, spec['ref'], read(BASE / 'kaggle-runs.json')['runs'],
        [json.loads(line) for line in ledger.read_text().splitlines() if line.strip()])
    dest = ROOT / 'v22/paired-f0-first-submissions' / (args.arm.lower() + '-' + utc().replace(':', ''))
    dest.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(__file__, dest / Path(__file__).name)
    progress('PRE-STEP v22/' + args.arm + ' oracle first submission: authority=v22 sections 2/V.4; '
             'duplicate check=immutable matched bundles, no arm intent/identity/reservation or registry ref; '
             'account=lquangnhtt; quota=fresh live API check inside original submit_gpu. Complete 570-source '
             'cache and same original runtime/data/sigma/capacity/loss/steps verified; cumulative arm cap <=8 '
             'T4-hours including profile and reservation margin. No quality gate is implied.')
    environment = dict(os.environ, KAGGLE_CONFIG_DIR=str(Path.home() / '.config/sc203'))
    launched = subprocess.run(['.qa/v15-remote/bin/python', 'scripts/v20/submit_gpu.py', str(folder)],
        env=environment, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    from common import redact
    (dest / 'command.redacted.log').write_text(redact(launched.stdout).replace(str(Path.home()), '<HOME>'))
    result_path = folder / 'submission-result.json'
    result = read(result_path) if result_path.exists() else dict(status='NO_RECEIPT_RECONCILE')
    record = dict(utc=utc(), arm=args.arm, documents=documents, preparation=pin(prep_path),
        access=pin(args.access_receipt), reservation_t4_hours=reservation, result=result,
        returncode=launched.returncode, remote_retries=0, matched_budget=budget,
        scientific_gate_result=None, metric_calls=0)
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    paths = [dest, folder, BASE / 'kaggle-runs.json', 'registry/v20-runs.jsonl', ledger]
    if result['status'] != 'SUBMITTED_VERIFIED_PRIVATE_T4':
        blocked = Path('docs/v21/BLOCKED.md')
        with blocked.open('a') as stream:
            stream.write('\n## ' + utc() + ' — ' + args.arm + ' original F0 submission parked\n\n'
                '- Item: ' + result['status'] + '.\n- Evidence: `' + str(dest / 'receipt.json') + '`.\n'
                '- Attempts: one first-submit helper, zero automatic retries.\n'
                '- Next alternative: reconcile original identity and reservation; diagnose transport before any recovery; '
                'continue other arm only within its unchanged conditions.\n'
                '- User decision: none for diagnosis; no gate or quota waiver.\n')
        paths.append(blocked)
    progress('RESULT v22/' + args.arm + ' oracle first submission: ' + result['status'] + '; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 first-submit ' + args.arm + ' matched oracle pilot',
        'Preserve running original arms; complete the other matched first submission only if absent, then collect '
        'final checkpoints and score each independent F0 gate on full train-dev. Monitor the original Pareto owner.', paths)
    print(json.dumps(dict(status=result['status'], receipt=str(dest / 'receipt.json'))), flush=True)


if __name__ == '__main__':
    main()
