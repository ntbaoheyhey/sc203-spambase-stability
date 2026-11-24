"""Create a pinned public-source CPU build/test package."""
import argparse
import json
from pathlib import Path
from package_c4 import package


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--account',required=True)
    parser.add_argument('--attempt',type=int,choices=[1,2,3],default=1);args=parser.parse_args()
    if args.attempt>1:
        previous=Path('outputs/lanes/c4/jobs')/('c4-zimtohrli-r'+str(args.attempt-1))
        receipt=json.loads((previous/'manifest.json').read_text())
        assert receipt['status']=='ERROR' and receipt.get('end_utc')
        assert not (previous/'collected/c4-zimtohrli/result.json').exists()
    paths=[Path('src/lanes/c4/eval')/n for n in ['msr.py','zimtohrli.py','zimtohrli_source_pin.json']]
    paths.append(Path('scripts/lanes/c4/zimtohrli_worker.py'))
    folder=package('c4-zimtohrli-r'+str(args.attempt),args.account,{str(p):p.read_text() for p in paths},{},
        [*paths,Path('scripts/lanes/c4/prepare_zimtohrli.py'),Path('scripts/lanes/c4/package_c4.py'),
         Path('docs/lanes/c4/ZIMTOHRLI_CONTRACT.md')],
        phase='guard-test',result_root='c4-zimtohrli',entrypoint='zimtohrli_worker',internet=True)
    if args.attempt>1:
        path=folder/'manifest.json';manifest=json.loads(path.read_text())
        manifest.update(attempt=args.attempt,previous_failed_ref=receipt['kernel_ref'],
                        remedy='Remove unavailable metadata getters only; original distance/default constructor unchanged')
        path.write_text(json.dumps(manifest,indent=2)+'\n')
