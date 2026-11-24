"""Prepare fixed TRAIN BSRNN smoke without local audio or weight access."""
import argparse
import json
from pathlib import Path
from package_c4 import package


if __name__ == '__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--account',required=True);args=parser.parse_args()
    base=Path('src/lanes/c4/baselines')
    paths=[base/'msr_bsrnn_pins.json',*sorted((base/'vendor/msrkit').rglob('*'))]
    paths=[p for p in paths if p.is_file()]
    paths.append(Path('scripts/lanes/c4/bsrnn_smoke_worker.py'))
    proofs=[json.loads(Path('outputs/lanes/c4/provenance/parity_source_'+str(i)+'.json').read_text()) for i in range(2)]
    folder=package('c4-bsrnn-smoke-r1',args.account,{str(p):p.read_text() for p in paths},
        {'entries':[p['entry'] for p in proofs]},
        [*paths,Path('scripts/lanes/c4/prepare_bsrnn_smoke.py'),Path('scripts/lanes/c4/package_c4.py'),
         Path('docs/lanes/c4/BASELINE_PLAN.md')],
        phase='smoke',result_root='c4-bsrnn-smoke',entrypoint='bsrnn_smoke_worker',
        kernels=['aajayagh/sc203-v26-k1plus-stage-pilot-r1'],gpu=True,internet=True)
    path=folder/'manifest.json';manifest=json.loads(path.read_text())
    manifest['collect_paths']=['c4-bsrnn-smoke/result.json']
    path.write_text(json.dumps(manifest,indent=2)+'\n')
