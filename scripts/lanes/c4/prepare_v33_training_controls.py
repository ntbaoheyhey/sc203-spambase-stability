"""Package bounded training admission controls from committed source."""
import argparse
import json
from pathlib import Path
from package_c4 import package


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--account', required=True)
    parser.add_argument('--attempt', type=int, default=1)
    args = parser.parse_args()
    paths = [Path('src/lanes/c4/baselines')/name for name in
             ('v33_training.py', 'v33_dft0_delivery.py', 'v33_contract.py', 'v33_precision.py', 'dft0_command.py')]
    paths += [Path('scripts/lanes/c4')/name for name in
              ('guards.py', 'job_c4.py', 'v33_training_controls_worker.py')]
    paths += [Path('tests/lanes/c4/test_v33_training.py')]
    folder = package(f'c4-v33-training-controls-r{args.attempt}', args.account,
        {str(p):p.read_text() for p in paths}, {},
        [*paths, Path('scripts/lanes/c4/prepare_v33_training_controls.py'),
         Path('docs/lanes/c4/DFT0_EXECUTION_v33.md')],
        phase='guard-test', result_root='c4-v33-training-controls',
        entrypoint='v33_training_controls_worker')
    path = folder/'manifest.json'; row = json.loads(path.read_text())
    row['collect_paths'] = ['c4-v33-training-controls/result.json', 'c4-v33-training-controls/tests.log']
    path.write_text(json.dumps(row, indent=2)+'\n')
