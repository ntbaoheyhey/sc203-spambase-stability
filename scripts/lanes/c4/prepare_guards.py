"""Prepare the first C4 CPU package after a lease exists."""
import argparse
from pathlib import Path
from package_c4 import package


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--account',required=True)
    parser.add_argument('--attempt',type=int,default=1)
    args=parser.parse_args()
    paths=[Path('scripts/lanes/c4')/n for n in ['guards.py','guard_worker.py',
           'live_capacity_c4.py','kaggle_access.py','dispatch_io.py','public_baseline_guard.py']]
    paths.append(Path('tests/lanes/c4/test_guards.py'))
    paths.append(Path('tests/lanes/c4/test_public_baseline_guard.py'))
    package('c4-guards-r'+str(args.attempt),args.account,{str(p):p.read_text() for p in paths},{},
            [*paths,Path('scripts/lanes/c4/package_c4.py'),Path('scripts/lanes/c4/prepare_guards.py'),
             Path('docs/lanes/c4/EVAL_CONTRACT.md')],phase='guard-test',result_root='c4-guards',
            entrypoint='guard_worker')


if __name__=='__main__':main()
