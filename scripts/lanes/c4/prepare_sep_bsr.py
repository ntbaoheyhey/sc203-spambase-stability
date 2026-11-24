"""Commit-bound metadata package for separate/restore/residual TRAIN feasibility."""
import argparse
import json
from pathlib import Path
from package_c4 import package


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--account',required=True)
    parser.add_argument('--job',default='c4-sep-bsr-smoke-r1'); args = parser.parse_args()
    base = Path('src/lanes/c4/baselines'); ep = Path('src/lanes/c4/eval')
    paths = [base/'msr_bsrnn_pins.json', *sorted((base/'vendor/msrkit').rglob('*'))]
    paths = [p for p in paths if p.is_file()]
    paths += [ep/n for n in ['extractors.py','separator_pins.json','separator_sources.json','c1_runtime.py']]
    paths.append(Path('scripts/lanes/c4/sep_bsr_smoke_worker.py'))
    fixtures = [Path('outputs/lanes/c4/provenance/parity_source_'+str(i)+'.json') for i in range(2)]
    entries = [json.loads(p.read_text())['entry'] for p in fixtures]
    pin = json.loads((ep/'separator_pins.json').read_text())
    inputs = [*paths, *fixtures, Path('scripts/lanes/c4/prepare_sep_bsr.py'),Path('scripts/lanes/c4/package_c4.py'),
              Path('docs/lanes/c4/PIPELINE_SMOKE_CONTRACT.md'),Path('outputs/lanes/c4/provenance/demucs_license.txt'),
              Path('outputs/lanes/c4/provenance/demucs_readme.txt'),Path('outputs/lanes/c4/provenance/demucs_separate.py')]
    folder = package(args.job, args.account, {str(p):p.read_text() for p in paths},
        dict(entries=entries), inputs, phase='smoke', result_root='c4-sep-bsr-smoke', entrypoint='sep_bsr_smoke_worker',
        kernels=[*pin['kernel_sources'],'aajayagh/sc203-v26-k1plus-stage-pilot-r1'],
        datasets=pin['dataset_sources'], gpu=True, internet=True)
    path = folder/'manifest.json'; manifest = json.loads(path.read_text())
    manifest['collect_paths'] = ['c4-sep-bsr-smoke/result.json','runtime-lock.json']
    path.write_text(json.dumps(manifest,indent=2)+'\n')
