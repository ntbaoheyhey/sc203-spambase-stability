"""Prepare strict inherited-seal transport without repeating any metric."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'src']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc


def main():
    reenter()
    dest = Path('outputs/v16_20261108T162135Z/v22/blend-sparse-cache-preparation-v2')
    assert not dest.exists()
    progress('PRE-STEP v22/sparse predecessor transport: authority=v22 Pareto reporting and sections 5b/5e; duplicate check=original first blend owner COMPLETE and collected, zero new metric or job; account=none/GPU=0. Test inherited-source reconstruction against immutable original seals before binding another blend owner. Local draft/compilation preceded this log; no execution, data change or scientific call occurred.')
    dest.mkdir(parents=True, exist_ok=False)
    for name in ('blend_sparse_cache_v22.py', 'test_blend_sparse_cache_v22.py'):
        shutil.copyfile(Path('.qa/v21/scripts') / name, dest / name)
    subprocess.run(['python3', '-m', 'py_compile', *map(str, dest.glob('*.py'))], check=True)
    environment = dict(os.environ, PYTHONPATH=os.pathsep.join(['src', 'scripts/v20']))
    run = subprocess.run(['.qa/v14-device/bin/python', str(dest / 'test_blend_sparse_cache_v22.py')],
        env=environment, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    (dest / 'tests.log').write_text(run.stdout.replace(str(Path.home()), '<HOME>'))
    assert run.returncode == 0 and 'Ran 12 tests' in run.stdout, run.stdout
    failed = dest.parent / 'blend-sparse-original-audit-v1'
    original = Path('outputs/v16_20261108T162135Z/v20b/blend-dev-source-01-v22/collected/metrics/09eeb3d02f6234dcc04fd9968d1b92346d52b7ea9caf57304022df00bd53ff34')
    assert original.is_dir() and not list(original.iterdir())
    with (failed / 'failure.json').open('x') as stream:
        json.dump(dict(utc=utc(), status='LOCAL_VERIFIER_ASSUMPTION_DIAGNOSED',
            error='The full-directory snapshot treated an empty directory left by the interrupted broad metadata collector as an owned unsealed request.',
            path=str(original), directory_files=[], new_metric_requests=0,
            remedy='Preserve the directory. Verify receipted owned seals and all referenced original imports; every leftover key must belong to that verified union and any present JSON must match its original owner.'), stream, indent=2)
        stream.write('\n')
    record = dict(utc=utc(), status='PREPARED_SPARSE_PREDECESSOR_SEAL_TRANSPORT', tests=12,
        source_hashes={p.name: sha(p) for p in dest.glob('*.py')},
        issue='The original incremental collection contains only owned new seals and pins its already-collected imported owners; the old full-output verifier cannot directly consume that sparse receipt.',
        remedy='Resolve unchanged imported collections recursively, require complete union matching the original audit, reject any duplicate owned request, and copy only byte-identical sealed metadata. No metric arithmetic changes.',
        diagnosis=dict(path=str(failed / 'failure.json'), sha256=sha(failed / 'failure.json')),
        pending='Audit the original sparse receipt with diagnosed empty imported directories preserved; stage it and its original imports in a fresh pinned CPU runtime; only then bind the next unique blend source.',
        new_jobs=0, model_calls=0, metric_calls=0, gpu_hours=0)
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    progress('RESULT v22/sparse predecessor transport: 12 synthetic tests PASS, prior empty imported directory assumption diagnosed; evidence=' + str(dest / 'receipt.json') + '; no original evidence or metric changed.')
    checkpoint('v22 prepare strict sparse blend predecessor transport',
        'Finish sole original EC collections and full-cache verification for matched F0; independently certify sparse blend predecessor seals before any next scoring owner.', [dest, failed])
    print(json.dumps(dict(receipt=str(dest / 'receipt.json'), tests=12)), flush=True)


if __name__ == '__main__':
    main()
