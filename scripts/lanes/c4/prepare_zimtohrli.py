"""Create a pinned public-source CPU build/test package."""
import argparse
from pathlib import Path
from package_c4 import package


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--account',required=True);args=parser.parse_args()
    paths=[Path('src/lanes/c4/eval')/n for n in ['msr.py','zimtohrli.py','zimtohrli_source_pin.json']]
    paths.append(Path('scripts/lanes/c4/zimtohrli_worker.py'))
    package('c4-zimtohrli-r1',args.account,{str(p):p.read_text() for p in paths},{},
        [*paths,Path('scripts/lanes/c4/prepare_zimtohrli.py'),Path('scripts/lanes/c4/package_c4.py'),
         Path('docs/lanes/c4/ZIMTOHRLI_CONTRACT.md')],
        phase='guard-test',result_root='c4-zimtohrli',entrypoint='zimtohrli_worker',internet=True)
