"""Bind every new E3 helper and prior training/render/resume controls."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from package_c4 import package
from src.lanes.c4.baselines.v33_e3_delivery import E3_TESTED_PATHS


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--account',required=True)
    parser.add_argument('--attempt',type=int,default=1);args=parser.parse_args()
    delivery=Path('outputs/lanes/c4/inputs/v33/dft0_e3_delivery.json')
    d=json.loads(delivery.read_text())
    paths=[Path(p) for p in E3_TESTED_PATHS]
    paths += [Path('scripts/lanes/c4/v33_dft0_render_worker.py'),
        Path('src/lanes/c4/baselines/v33_render_contract.py'),Path('tests/lanes/c4/test_v33_render.py')]
    paths += [Path('outputs/lanes/c4/inputs/v33')/n for n in
        ['dft0_e3_delivery.json','dft0_full_e2_delivery.json','dft0_renderer_delivery.json','devfit_p001.json']]
    folder=package(f'c4-v33-e3-controls-r{args.attempt}',args.account,
        {str(p):p.read_text() for p in paths},dict(delivery_path=str(delivery)),paths,
        phase='guard-test',result_root='c4-v33-e3-controls',entrypoint='v33_e3_controls_worker',
        kernels=[d['kernel_sources'][0]])
    path=folder/'manifest.json';r=json.loads(path.read_text())
    r['kernel_source_pins']=[d['kernel_source_pins'][0]]
    r['collect_paths']=['c4-v33-e3-controls/'+n for n in ['result.json',
        'test_v33_training.py.log','test_v33_render.py.log','test_v33_resume.py.log','test_v33_e3.py.log']]
    path.write_text(json.dumps(r,indent=2)+'\n')
