"""Package synthetic SI-SNR controls without local numerical execution."""
import argparse
import json
from pathlib import Path
from package_c4 import package


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--account', required=True)
    args = parser.parse_args()
    base = Path('src/lanes/c4/eval')
    paths = [base/name for name in ['sisnr.py','sisnr_pin.json','msr.py','c1_runtime.py','c1_sources.json']]
    paths += sorted(p for p in (base/'vendor/torchmetrics').rglob('*') if p.is_file())
    paths.append(Path('scripts/lanes/c4/sisnr_test_worker.py'))
    pins = json.loads((base/'c1_metric_pins.json').read_text())
    folder = package('c4-sisnr-tests-r1', args.account, {str(p):p.read_text() for p in paths},
                     dict(offline_bootstrap=pins['offline_bootstrap']),
                     [*paths, base/'c1_metric_pins.json', Path('docs/lanes/c4/PUBLIC_BSR_PROTOCOL.md'),
                      Path('scripts/lanes/c4/prepare_sisnr_tests.py'), Path('scripts/lanes/c4/package_c4.py')],
                     phase='guard-test', result_root='c4-sisnr-tests', entrypoint='sisnr_test_worker',
                     datasets=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'])
    path = folder/'manifest.json'; manifest = json.loads(path.read_text())
    manifest['collect_paths'] = ['c4-sisnr-tests/result.json','runtime-lock.json']
    path.write_text(json.dumps(manifest, indent=2)+'\n')
