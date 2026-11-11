"""Read bounded logs of original active pilots; no kernel mutation."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, reenter, utc


def main():
    documents = reenter()
    base = Path('outputs/v16_20261108T162135Z/v20b')
    jobs = ('fgd-f0-oracle-v22', 'dft-f0-oracle-v22', 'f0-eval-cpu-v22')
    dest = base.parent / 'v22/f0-live-observations' / utc().replace(':', '')
    dest.mkdir(parents=True, exist_ok=False)
    progress('PRE-STEP v22/original F0 bounded logs: authority=sections 5b/5e; '
        'duplicate check=only committed original pilot and CPU-profile identities; account=lquangnhtt/GPU=0. '
        'Read-only serialized streams, at most 15 seconds each; no retry, metric or job mutation.')
    env = dict(os.environ, KAGGLE_CONFIG_DIR=str(Path.home() / '.config/sc203'))
    paths, rows = [dest], []
    for name in jobs:
        folder = base / name
        assert read(folder / 'spec.json')['account'] == 'lquangnhtt'
        identity = folder / 'submission.json'
        assert subprocess.check_output(['git', 'show', 'HEAD:' + str(identity)]) == identity.read_bytes()
        assert not Path('STOP').exists()
        before = set((folder / 'polls').iterdir())
        result = subprocess.run(['.qa/v15-remote/bin/python', 'scripts/v20/kaggle_progress.py', str(folder)],
            env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        observed = sorted(set((folder / 'polls').iterdir()) - before)
        assert all(p.name.startswith('stream-') for p in observed)
        paths.extend(observed)
        (dest / (name + '.redacted.log')).write_text(result.stdout.replace(str(Path.home()), '<HOME>'))
        rows.append(dict(job=name, returncode=result.returncode, observations=[str(p) for p in observed]))
    record = dict(utc=utc(), documents=documents, observations=rows,
        new_jobs=0, metric_calls=0, gpu_hours=0, original_jobs_untouched=True)
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    progress('RESULT v22/original F0 bounded logs saved; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 observe original F0 startup and CPU timing logs',
        'Inspect preserved startup logs, retain original running pilots, and prepare full-dev evaluation '
        'bindings without repeating metrics. Collect the original timing profile when complete.', paths)
    print(json.dumps(dict(receipt=str(dest / 'receipt.json'), observations=rows)), flush=True)


if __name__ == '__main__':
    main()
