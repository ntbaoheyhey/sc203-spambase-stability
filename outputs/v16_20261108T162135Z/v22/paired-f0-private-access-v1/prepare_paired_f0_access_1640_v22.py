"""Prepare original private F0 access and verify both collection path formats."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16', 'src']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from verify_shared_inputs import collection_relative_path


def main():
    reenter()
    progress('PRE-STEP v22/F0 private access preparation: authority=v22 sections 2/V.4, existing private SC203 input reuse and fix-1; duplicate check=two committed immutable arms with no submission intent, identical 43 original mounts; account=none/GPU=0. Validate the prepared local summary-path repair against original collection formats before a read-only recipient check; unchanged hash/listing checks and no scientific worker edits.')
    root = Path('outputs/v16_20261108T162135Z')
    base = root / 'v20b'
    dest = root / 'v22/paired-f0-private-access-v1'
    assert not dest.exists()
    folders = [base / (arm + '-f0-oracle-v22') for arm in ('fgd', 'dft')]
    specs = [read(folder / 'spec.json') for folder in folders]
    for folder in folders:
        assert not list(folder.glob('submission*.json'))
        assert subprocess.check_output(['git', 'show', 'HEAD:' + str(folder / 'spec.json')]) == (folder / 'spec.json').read_bytes()
    assert specs[0]['kernels'] == specs[1]['kernels'] and len(specs[0]['kernels']) == 43
    assert specs[0]['datasets'] == specs[1]['datasets'] and specs[0]['account'] == specs[1]['account'] == 'lquangnhtt'
    receipts = {}
    files = 0
    for ref in specs[0]['kernels']:
        matches = [p for p in base.glob('*/submission.json') if read(p)['ref'].removeprefix('/code/') == ref]
        assert len(matches) == 1
        folder = matches[0].parent
        receipt = next(p for p in [folder / name for name in ('metadata-collection.json', 'collection.json', 'summary-collection.json')] if p.exists())
        for item in read(receipt)['files']:
            assert sha(item['path']) == item['sha256']
            relative = collection_relative_path(item['path'], folder, receipt)
            assert relative and not relative.startswith('collected')
            files += 1
        receipts[ref] = dict(path=str(receipt), sha256=sha(receipt))
    checks = 0
    for path, receipt, expected in [
        ('owner/collected/worker/result.json', 'owner/metadata-collection.json', 'worker/result.json'),
        ('owner/collected-summary/worker/result.json', 'owner/summary-collection.json', 'worker/result.json'),
    ]:
        assert collection_relative_path(path, 'owner', receipt) == expected
        checks += 1
    for path, receipt in [
        ('foreign/collected/a.json', 'owner/metadata-collection.json'),
        ('owner/collected-summary/a.json', 'owner/metadata-collection.json'),
        ('owner/collected/../a.json', 'owner/metadata-collection.json'),
        ('owner/collected', 'owner/metadata-collection.json'),
    ]:
        try:
            collection_relative_path(path, 'owner', receipt)
        except ValueError:
            checks += 1
        else:
            raise AssertionError('Invalid evidence path accepted')
    dest.mkdir(parents=True, exist_ok=False)
    plan = dict(jobs=[dict(account='lquangnhtt', folder=str(folders[0]),
        source_refs=specs[0]['kernels'], datasets=specs[0]['datasets'])], private_only=True,
        same_inputs_for=[str(folder) for folder in folders], original_collections=receipts)
    (dest / 'access-plan.json').write_text(json.dumps(plan, indent=2) + '\n')
    record = dict(utc=utc(), status='PASS_F0_ORIGINAL_PRIVATE_INPUT_PLAN',
        original_owners=len(receipts), original_files_rehashed=files, path_boundary_checks=checks,
        source=dict(path='scripts/v21/verify_shared_inputs.py', sha256=sha('scripts/v21/verify_shared_inputs.py')),
        new_jobs=0, metric_calls=0, gpu_hours=0, scientific_source_changed=False,
        plan=dict(path=str(dest / 'access-plan.json'), sha256=sha(dest / 'access-plan.json')))
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    progress('RESULT v22/F0 private access plan: ' + str(files) + ' original file hashes and six path boundaries PASS; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 prepare original private F0 input verification',
        'Verify paired-f0-private-access-v1/access-plan.json as lquangnhtt, then first-submit each matched arm exactly once with fresh quota.',
        [dest, 'scripts/v21/verify_shared_inputs.py'])
    print(json.dumps(record), flush=True)


if __name__ == '__main__':
    main()
