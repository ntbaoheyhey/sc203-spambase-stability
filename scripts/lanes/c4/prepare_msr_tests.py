"""Package pinned numerical tests without executing any metric locally."""
import argparse
import json
from pathlib import Path
from package_c4 import package


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--account',required=True)
    args = parser.parse_args()
    ep = Path('src/lanes/c4/eval')
    paths = [ep/n for n in ['msr.py','c1_runtime.py','c1_sources.json',
             'vendor/msrkit/calculate_metrics.py','vendor/msrkit/LICENSE']]
    paths += [Path('tests/lanes/c4/test_msr.py'),Path('scripts/lanes/c4/msr_test_worker.py')]
    pins = json.loads((ep/'c1_metric_pins.json').read_text())
    source = json.loads(Path('outputs/lanes/c4/provenance/parity_source_0.json').read_text())
    package('c4-msr-tests-r1',args.account,{str(p):p.read_text() for p in paths},
        {'offline_bootstrap':pins['offline_bootstrap']},
        [*paths,ep/'c1_metric_pins.json',Path('scripts/lanes/c4/prepare_msr_tests.py'),
         Path('scripts/lanes/c4/package_c4.py'),Path('docs/lanes/c4/MSR_CONTRACT.md')],
        phase='guard-test',result_root='c4-msr-tests',entrypoint='msr_test_worker',
        datasets=source['mounts']['dataset_sources'])
