"""Package two fixed TRAIN source controls without local scientific computation."""
import argparse
import json
from pathlib import Path
from package_c4 import package


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--account',required=True)
    parser.add_argument('--attempt',type=int,choices=[1,2],default=1);args=parser.parse_args()
    if args.attempt==2:
        previous=Path('outputs/lanes/c4/jobs/c4-msr-clap-r1')
        prior=json.loads((previous/'manifest.json').read_text())
        assert prior['status']=='ERROR' and prior.get('end_utc')
        assert not (previous/'collected/c4-msr-clap/result.json').exists()
    base=Path('src/lanes/c4/eval')
    paths=[base/n for n in ['msr.py','msr_clap.py','msr_clap_pin.json','c1_runtime.py','c1_sources.json',
                           'vendor/msrkit/calculate_metrics.py','vendor/msrkit/LICENSE']]
    paths.append(Path('scripts/lanes/c4/msr_clap_worker.py'))
    proofs=[json.loads(Path('outputs/lanes/c4/provenance/parity_source_'+str(i)+'.json').read_text()) for i in range(2)]
    pins=json.loads((base/'c1_metric_pins.json').read_text())
    folder=package('c4-msr-clap-r'+str(args.attempt),args.account,{str(p):p.read_text() for p in paths},
        dict(entries=[p['entry'] for p in proofs],source_ids=[p['source_id'] for p in proofs],
             offline_bootstrap=pins['offline_bootstrap']),
        [*paths,Path('scripts/lanes/c4/prepare_msr_clap.py'),Path('scripts/lanes/c4/package_c4.py'),
         Path('docs/lanes/c4/CLAP_CONTRACT.md')],
        phase='smoke',result_root='c4-msr-clap',entrypoint='msr_clap_worker',
        kernels=['aajayagh/sc203-v26-k1plus-stage-pilot-r1'],
        datasets=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'],internet=True)
    path=folder/'manifest.json';manifest=json.loads(path.read_text())
    manifest['collect_paths']=['c4-msr-clap/result.json','c4-msr-clap/embeddings.json','runtime-lock.json']
    manifest['attempt']=args.attempt
    if args.attempt==2:
        manifest['previous_failed_ref']=prior['kernel_ref']
        manifest['remedy']='Convert NumPy boolean control to JSON bool; metric/model/preprocessing/tolerances unchanged'
    path.write_text(json.dumps(manifest,indent=2)+'\n')
