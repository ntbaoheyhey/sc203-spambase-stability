"""Small commit-bound package of original SonicMaster CLI and fixed TRAIN inputs."""
import argparse
import json
from pathlib import Path
from package_c4 import package


if __name__ == '__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--account',required=True)
    parser.add_argument('--arm',required=True,choices=['SM0','SM5']);args=parser.parse_args()
    base=Path('src/lanes/c4/baselines');ep=Path('src/lanes/c4/eval')
    recipe=Path('outputs/lanes/c4/provenance/sonicmaster_cli_recipe.json')
    binding=Path('outputs/lanes/c4/provenance/sonicmaster_cli_source_binding.json')
    paths=[base/'sonicmaster_pins.json',binding,*sorted((base/'vendor/sonicmaster'/args.arm).rglob('*'))]
    paths=[p for p in paths if p.is_file()]
    paths += [ep/'c1_runtime.py',ep/'c1_sources.json',Path('scripts/lanes/c4/sonicmaster_cli_worker.py'),
              Path('scripts/lanes/c4/sonicmaster_cli_observer.py')]
    metadata=json.loads(recipe.read_text());metrics=json.loads((ep/'c1_metric_pins.json').read_text())
    spec=dict(metadata,arm=args.arm,offline_bootstrap=metrics['offline_bootstrap'])
    folder=package('c4-'+args.arm.lower()+'-cli-r1',args.account,{str(p):p.read_text() for p in paths},spec,
        [*paths,recipe,ep/'c1_metric_pins.json',Path('scripts/lanes/c4/prepare_sonicmaster_cli.py'),
         Path('scripts/lanes/c4/package_c4.py'),Path('docs/lanes/c4/SONICMASTER_CLI_CONTRACT.md')],
        phase='smoke',result_root='c4-sonicmaster-cli',entrypoint='sonicmaster_cli_worker',gpu=True,
        kernels=['aajayagh/sc203-v26-k1plus-stage-pilot-r1','lquangnhtt/sc203-v25-k0-stage-lquangnhtt-r1'],
        datasets=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'])
