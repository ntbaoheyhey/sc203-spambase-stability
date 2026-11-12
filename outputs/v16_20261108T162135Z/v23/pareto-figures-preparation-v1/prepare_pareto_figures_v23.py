"""Prepare plot code; bind only to the original COMPLETE Pareto report."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import pack


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
    return dict(path=str(path), sha256=sha(path))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bind', action='store_true')
    args = parser.parse_args()
    documents = reenter()
    base = Path('outputs/v16_20261108T162135Z')
    prepared = base / 'v23/pareto-figures-preparation-v1'
    worker = Path('.qa/v21/scripts/pareto_figures_worker_v23.py')
    if not args.bind:
        assert not prepared.exists()
        progress('PRE-STEP v23/figure source preparation: authority=V change2/5e/W.6; '
                 'duplicate check=absent figure preparation, final statistical report still separate; '
                 'account=none/GPU=0. Source edits only; no local plot, test or statistics.')
        prepared.mkdir(parents=True)
        for source in (worker, Path(__file__)):
            shutil.copyfile(source, prepared / source.name)
        receipt = dict(utc=utc(), status='PREPARED_SEALED_PARETO_FIGURES', documents=documents,
                       worker_sha256=sha(worker), plot_calls=0, metric_calls=0,
                       statistical_calls=0, tests_run=0, gpu_hours=0)
        (prepared / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
        checkpoint('v23 prepare Pareto figures from sealed report means',
                   'Finish original Pareto owners and seal exports; bind one final report after full '
                   'support. Render figures on Kaggle only from its sealed report; preserve both F0 gates.',
                   [prepared])
        print(json.dumps(receipt), flush=True)
        return
    assert sha(worker) == pin(prepared / worker.name)['sha256']
    folder = base / 'v20b/blend-plan-pareto-figures-v23'
    dest = base / 'v23/pareto-figures-binding-v1'
    assert not folder.exists() and not dest.exists()
    original = base / 'v20b/blend-plan-final-report-v23'
    collection = read(pin(original / 'summary-collection.json')['path'])
    assert collection['status'] == read(original / 'latest-status.json')['status'] == 'COMPLETE'
    pins = {name: pin(original / 'collected-summary/final-pareto-report' / name)
            for name in ('result.json', 'audit.json', 'report.json')}
    assert all(any(row['path'] == item['path'] and row['sha256'] == item['sha256']
                   for row in collection['files']) for item in pins.values())
    assert read(pins['result.json']['path'])['status'] == 'COMPLETE_ORIGINAL_SEALED_PARETO_REPORT'
    progress('PRE-STEP v23/sealed Pareto figure binding: authority=V change2/5e/W.6; '
             'duplicate check=original COMPLETE sealed report, absent figure identity; '
             'account=cementtttt/CPU/GPU=0. Bundle small JSON; plotting only on Kaggle.')
    files = {worker.name: str(prepared / worker.name)}
    files.update({item['path']: item['path'] for item in pins.values()})
    spec = dict(account='cementtttt', gpu=False, original=pins,
                source_hashes={worker.name: sha(worker)})
    created = pack(folder.name, spec['account'], files,
                   'from pareto_figures_worker_v23 import main\nmain(bundle["spec"])',
                   spec, timeout=1800, datasets=[], kernels=[])
    metadata = read(created / 'spec.json')
    metadata.update(ref='cementtttt/sc203-v23-pareto-figures', title='SC203 sealed Pareto figures')
    (created / 'spec.json').write_text(json.dumps(metadata, indent=2) + '\n')
    assert Path(metadata['script']).stat().st_size < 1_000_000
    dest.mkdir(parents=True)
    receipt = dict(utc=utc(), status='BOUND_SEALED_PARETO_FIGURES', documents=documents,
                   folder=str(created), original=pins, source_hashes=spec['source_hashes'],
                   metric_calls=0, statistical_calls=0, plot_calls=0, gpu_hours=0)
    (dest / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    checkpoint('v23 bind figures to original complete Pareto report',
               'Verify and submit the unique CPU figure job; collect small figures after completion. '
               'Preserve all original gates and statistical results.', [created, dest])
    print(json.dumps(receipt), flush=True)


if __name__ == '__main__':
    main()
