"""Observe the four original F0/Pareto owners serially; no submission or scoring."""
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
    jobs = ('fgd-f0-oracle-v22', 'dft-f0-oracle-v22', 'f0-eval-cpu-v22',
            'blend-dev-source-02-v22')
    terminal = {'COMPLETE', 'ERROR', 'CANCELLED', 'CANCEL_ACKNOWLEDGED'}
    dest = base.parent / 'v22/f0-active-observations' / utc().replace(':', '')
    dest.mkdir(parents=True, exist_ok=False)
    progress('PRE-STEP v22/original F0 and Pareto status: authority=v22 sections 2/5b/5e; '
        'duplicate check=committed original identities, read-only serialized poll, terminal owners skipped; '
        'account=lquangnhtt/GPU=0. No resubmission, scientific metric, model call or repeated seal.')
    env = dict(os.environ, KAGGLE_CONFIG_DIR=str(Path.home() / '.config/sc203'))
    paths, rows = [dest], []
    for name in jobs:
        folder = base / name
        for file in ('spec.json', 'submission.json'):
            p = folder / file
            assert subprocess.check_output(['git', 'show', 'HEAD:' + str(p)]) == p.read_bytes()
        spec, identity = read(folder / 'spec.json'), read(folder / 'submission.json')
        assert identity['kernel_id'] and spec['account'] == 'lquangnhtt'
        prior = read(folder / 'latest-status.json') if (folder / 'latest-status.json').exists() else {}
        if prior.get('status') in terminal:
            rows.append(dict(job=name, prior_terminal=prior, remote_calls=0))
            continue
        assert not Path('STOP').exists()
        before = set((folder / 'polls').iterdir()) if (folder / 'polls').exists() else set()
        result = subprocess.run(['.qa/v15-remote/bin/python',
            '.qa/v21/scripts/bounded_observation_v22.py', 'poll', str(folder), '--remote'],
            env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        (dest / (name + '.redacted.log')).write_text(result.stdout.replace(str(Path.home()), '<HOME>'))
        status = read(folder / 'latest-status.json') if (folder / 'latest-status.json').exists() else None
        rows.append(dict(job=name, kernel_id=identity['kernel_id'], account=spec['account'],
            returncode=result.returncode, observation=status))
        paths.extend(sorted(set((folder / 'polls').iterdir()) - before))
        if (folder / 'latest-status.json').exists():
            paths.append(folder / 'latest-status.json')
    record = dict(utc=utc(), documents=documents, observations=rows,
        new_jobs=0, metric_calls=0, gpu_hours=0, remote_retries=0)
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    states = [(row['job'], (row.get('observation') or row.get('prior_terminal') or {}).get('status'))
              for row in rows]
    progress('RESULT v22/original F0 and Pareto status: ' + json.dumps(states) +
        '; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 observe original matched pilots and CPU evaluation',
        'Collect the original CPU evaluation profile if COMPLETE; prepare full-source F0 evaluation '
        'bindings while both original pilots run. Retain the original Pareto owner and independent gates.', paths)
    print(json.dumps(dict(receipt=str(dest / 'receipt.json'), states=states)), flush=True)


if __name__ == '__main__':
    main()
