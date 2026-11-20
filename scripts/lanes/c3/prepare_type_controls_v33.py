"""Prepare first controls for source-exact attribute metrics and declared LSD."""
import json
from pathlib import Path
from package_v33 import package


def main():
    account='vanthinhh'
    paths=['src/lanes/c3/eval/'+name for name in [
        'c1_runtime.py','c1_sources.json','c1_metric_pins.json',
        'sonicmaster_types.py','lsd.py','type_controls_worker.py']]
    paths.append('src/lanes/c3/vendor/sonicmaster/evaluation/evaluate_control_multiple_degs_mass.py')
    files={name:Path(name).read_text() for name in paths}
    bootstrap=json.loads(Path('src/lanes/c3/eval/c1_metric_pins.json').read_text())['offline_bootstrap']
    spec=dict(offline_bootstrap=dict(bootstrap,account=account))
    package('c3-v33-type-controls-r1',account,files,spec,
            ['scripts/lanes/c3/prepare_type_controls_v33.py','scripts/lanes/c3/package_v33.py',
             'docs/lanes/c3/TYPE_METRICS_v33.md'],task='D.3',
            entrypoint='src.lanes.c3.eval.type_controls_worker',result_root='c3-v33-metric-controls',
            datasets=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'])


if __name__=='__main__':main()
