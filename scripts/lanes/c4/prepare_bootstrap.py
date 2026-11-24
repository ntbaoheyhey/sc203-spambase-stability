"""Prepare one small C4 account bootstrap."""
import argparse
from pathlib import Path
from package_c4 import package


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--account',required=True);args=parser.parse_args()
    path=Path('scripts/lanes/c4/bootstrap_worker.py')
    package('c4-bootstrap-'+args.account+'-r1',args.account,{str(path):path.read_text()},{},
            [path,Path('scripts/lanes/c4/package_c4.py'),Path('scripts/lanes/c4/prepare_bootstrap.py')],
            phase='bootstrap',result_root='c4-bootstrap',entrypoint='bootstrap_worker',gpu=True)
