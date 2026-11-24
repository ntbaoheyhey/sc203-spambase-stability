"""Prepare the CPU proof needed before fresh full E2 and future exact resume."""
import argparse
import json
from pathlib import Path
from package_c4 import package


if __name__ == '__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--account',required=True)
    parser.add_argument('--attempt',type=int,default=1);args=parser.parse_args()
    delivery=Path('outputs/lanes/c4/inputs/v33/dft0_full_e2_delivery.json')
    record=json.loads(delivery.read_text())
    paths=[Path('src/lanes/c4/baselines')/name for name in
           ('v33_resume.py','v33_training.py','v33_contract.py','v33_precision.py','v33_dft0_delivery.py','dft0_command.py')]
    paths += [Path('scripts/lanes/c4')/name for name in
              ('v33_resume_controls_worker.py','v33_dft0_full_worker.py','v33_pool_verify_worker.py')]
    paths += [Path('tests/lanes/c4/test_v33_resume.py'),delivery]
    folder=package(f'c4-v33-resume-controls-r{args.attempt}',args.account,
        {str(p):p.read_text() for p in paths},dict(delivery_path=str(delivery)),
        [*paths,Path('scripts/lanes/c4/prepare_v33_resume_controls.py')],
        phase='guard-test',result_root='c4-v33-resume-controls',entrypoint='v33_resume_controls_worker',
        datasets=record['dataset_sources'])
    path=folder/'manifest.json';row=json.loads(path.read_text())
    row['collect_paths']=['c4-v33-resume-controls/result.json','c4-v33-resume-controls/tests.log']
    path.write_text(json.dumps(row,indent=2)+'\n')
