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
    dest = Path('outputs/v16_20261108T162135Z/v22/blend-sparse-cache-preparation-v1')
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
    assert run.returncode == 0 and 'Ran 10 tests' in run.stdout, run.stdout
    record = dict(utc=utc(), status='PREPARED_SPARSE_PREDECESSOR_SEAL_TRANSPORT', tests=10,
        source_hashes={p.name: sha(p) for p in dest.glob('*.py')},
        issue='The original incremental collection contains only owned new seals and pins its already-collected imported owners; the old full-output verifier cannot directly consume that sparse receipt.',
        remedy='Resolve unchanged imported collections recursively, require complete union matching the original audit, reject any duplicate owned request, and copy only byte-identical sealed metadata. No metric arithmetic changes.',
        pending='Audit the original sparse receipt; stage it and its original imports in a fresh pinned CPU runtime; only then bind the next unique blend source.',
        new_jobs=0, model_calls=0, metric_calls=0, gpu_hours=0)
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    progress('RESULT v22/sparse predecessor transport: 10 synthetic tests PASS; evidence=' + str(dest / 'receipt.json') + '; no original evidence or metric changed.')
    checkpoint('v22 prepare strict sparse blend predecessor transport',
        'Finish sole original EC collections and full-cache verification for matched F0; independently certify sparse blend predecessor seals before any next scoring owner.', [dest])
    print(json.dumps(dict(receipt=str(dest / 'receipt.json'), tests=10)), flush=True)


if __name__ == '__main__':
    main()
