"""Package prospective DFT0 renderer admission plus existing training controls."""
import argparse
import json
from pathlib import Path
from package_c4 import package


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--account',required=True)
    parser.add_argument('--attempt',type=int,default=1); args = parser.parse_args()
    paths = [Path('scripts/lanes/c4')/name for name in
        ['guards.py','job_c4.py','v33_dft0_render_worker.py','v33_render_controls_worker.py',
         'prepare_v33_dft0_render.py']]
    paths += [Path('src/lanes/c4/baselines')/name for name in
        ['v33_render_contract.py','v33_training.py','v33_dft0_delivery.py','v33_e3_delivery.py',
         'v33_contract.py','v33_precision.py','dft0_command.py']]
    paths += [Path('tests/lanes/c4')/name for name in ['test_v33_render.py','test_v33_training.py']]
    paths += [Path('outputs/lanes/c4/inputs/v33')/name for name in
        ['dft0_full_e2_delivery.json','dft0_renderer_delivery.json','devfit_p001.json',
         'dft0_e3_delivery.json','dft0_e3_renderer_delivery.json']]
    folder = package(f'c4-v33-render-controls-r{args.attempt}',args.account,
        {str(p):p.read_text() for p in paths},{},[*paths,Path('scripts/lanes/c4/prepare_v33_render_controls.py')],
        phase='guard-test',result_root='c4-v33-render-controls',entrypoint='v33_render_controls_worker')
    p=folder/'manifest.json';r=json.loads(p.read_text())
    r['collect_paths']=['c4-v33-render-controls/'+name for name in
                       ['result.json','test_v33_training.py.log','test_v33_render.py.log']]
    p.write_text(json.dumps(r,indent=2)+'\n')
