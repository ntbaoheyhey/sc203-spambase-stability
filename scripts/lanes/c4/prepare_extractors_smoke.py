"""Metadata-only packaging for C4's fixed TRAIN extractor controls."""
import argparse
import json
from pathlib import Path
from package_c4 import package


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--account', required=True)
    args = parser.parse_args()
    base = Path('src/lanes/c4/eval')
    paths = [base/n for n in ['extractors.py','separator_pins.json','separator_sources.json','c1_runtime.py']]
    paths.append(Path('scripts/lanes/c4/extractors_smoke_worker.py'))
    fixtures = [Path('outputs/lanes/c4/provenance/parity_source_'+str(i)+'.json') for i in range(2)]
    entries = [json.loads(p.read_text())['entry'] for p in fixtures]
    pin = json.loads((base/'separator_pins.json').read_text())
    folder = package('c4-extractors-smoke-r1', args.account, {str(p):p.read_text() for p in paths},
        dict(entries=entries), [*paths, *fixtures, Path('scripts/lanes/c4/prepare_extractors_smoke.py'),
            Path('scripts/lanes/c4/package_c4.py'), Path('docs/lanes/c4/EXTRACTORS_CONTRACT.md')],
        phase='smoke', result_root='c4-extractors-smoke', entrypoint='extractors_smoke_worker',
        kernels=[*pin['kernel_sources'],'aajayagh/sc203-v26-k1plus-stage-pilot-r1'],
        datasets=pin['dataset_sources'], gpu=True, internet=False)
    path = folder/'manifest.json'; manifest = json.loads(path.read_text())
    manifest['collect_paths'] = ['c4-extractors-smoke/result.json','runtime-lock.json']
    path.write_text(json.dumps(manifest,indent=2)+'\n')
