"""Submit the sole second Pareto owner after its original private preflight."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
    return dict(path=str(path), sha256=sha(path))


def main():
    documents = reenter()
    base = Path('outputs/v16_20261108T162135Z')
    prepared = base / 'v22/blend-second-owner-binding-v1'
    folder = base / 'v20b/blend-dev-source-02-v22'
    prep = read(pin(prepared / 'receipt.json')['path'])
    spec = read(pin(folder / 'spec.json')['path'])
    inputs = read(pin(folder / 'inputs.json')['path'])
    assert pin(spec['script'])['sha256'] == spec['script_sha256']
    assert not spec['gpu'] and spec['account'] == inputs['account'] == 'lquangnhtt'
    assert prep['tests'] == 19 and prep['inherited_requests'] == 10864
    certificate = inputs['sparse_certificate']
    assert pin(certificate['path']) == certificate
    proof = read(certificate['path'])
    assert proof['status'] == 'PASS_PINNED_SPARSE_BLEND_PREDECESSOR'
    assert proof['account'] == spec['account']
    parent = read(pin(base / 'v20b/blend-sparse-r1-v22/spec.json')['path'])
    assert spec['datasets'] == parent['datasets']
    assert spec['timeout_s'] == prep['timeout_seconds'] <= 43200
    assert prep['original_first_owner_seconds'] < spec['timeout_s']
    access_pin = pin(base / 'v21/recipient-verification/2026-11-11T155729.034383+0000/result.json')
    access = read(access_pin['path'])
    assert access['status'] == 'RECIPIENT_METADATA_LISTINGS_AND_LOCAL_PINS_VERIFIED'
    assert access['account'] == spec['account']
    assert access['plan'] == pin(prepared / 'access-plan.json')
    assert {row['ref'] for row in access['inputs']} == set(spec['kernels'])
    for row in access['inputs']:
        assert pin(row['receipt']['path']) == row['receipt']
    assert not (folder / 'submission-intent.json').exists()
    assert not (folder / 'submission.json').exists()
    registry = base / 'v20b/kaggle-runs.json'
    assert not any(row['ref'] == spec['ref'] for row in read(registry)['runs'])
    destination = base / 'v22/second-blend-submission' / utc().replace(':', '')
    destination.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(__file__, destination / Path(__file__).name)
    progress('PRE-STEP v22/second serial Pareto owner first submission: authority=v22 V change 2 and 5e; '
             'duplicate check=committed sole-source ownership, no intent or registry identity, original 10864 seals '
             'certified and recipient input pins verified; account=lquangnhtt/CPU/GPU=0. Same pinned scorer and '
             'private datasets; 19 contracts repeat before scoring. No prior owner or sealed request is replayed.')
    os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home() / '.config/sc203')
    import kaggle_job
    kaggle_job.submit(folder, spec)
    result = read(folder / 'submission-result.json')
    record = dict(utc=utc(), documents=documents, preparation=pin(prepared / 'receipt.json'),
                  original_sparse_certificate=certificate, private_access=access_pin,
                  result=result, gpu_hours=0, remote_retries=0,
                  scientific_scorer_unchanged=True, inherited_requests=prep['inherited_requests'])
    (destination / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    paths = [destination, folder, registry, 'registry/v20-runs.jsonl']
    if result['status'] != 'SUBMITTED_VERIFIED_PRIVATE_CPU':
        blocked = Path('docs/v21/BLOCKED.md')
        with blocked.open('a') as stream:
            stream.write('\n## ' + utc() + ' — second Pareto submission parked\n\n- Item: ' + result['status'] +
                         '.\n- Evidence: `' + str(destination / 'receipt.json') + '`.\n'
                         '- Attempts: first submission only, no retry.\n'
                         '- Next alternative: reconcile original identity and diagnose retained transport before action; '
                         'continue full-cache/F0 work.\n- User decision: none for diagnosis; no metric or integrity waiver.\n')
        paths.append(blocked)
    progress('RESULT v22/second Pareto first submission: ' + result['status'] +
             '; evidence=' + str(destination / 'receipt.json'))
    checkpoint('v22 submit second serial Pareto blend owner',
               'Monitor original full-cache-r1-v22 and blend-dev-source-02-v22; collect complete original summaries '
               'and bind matched F0 only after cache verification and fresh quota.', paths)
    print(json.dumps(dict(status=result['status'], receipt=str(destination / 'receipt.json'))), flush=True)


if __name__ == '__main__':
    main()
