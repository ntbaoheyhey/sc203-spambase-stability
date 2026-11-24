"""Package Apollo smoke with fixed metadata, without local model/audio access."""
import argparse
import json
from pathlib import Path
from package_c4 import package


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--account', required=True)
    parser.add_argument('--attempt', type=int, choices=[1,2], default=1)
    parser.add_argument('--profile', choices=['full_file','published_chunk'], default='full_file')
    args = parser.parse_args()
    if args.attempt == 2:
        previous = Path('outputs/lanes/c4/jobs/c4-apollo-smoke-r1')
        prior = json.loads((previous/'manifest.json').read_text())
        assert prior['status'] == 'ERROR' and prior.get('end_utc')
        assert not (previous/'collected/c4-apollo-smoke/result.json').exists()
        assert args.profile == 'published_chunk'
    else:
        assert args.profile == 'full_file'
    base = Path('src/lanes/c4/baselines')
    paths = [base/'apollo_pins.json', *sorted((base/'vendor/apollo').rglob('*'))]
    paths = [p for p in paths if p.is_file()]
    paths.append(Path('scripts/lanes/c4/apollo_smoke_worker.py'))
    fixtures = [Path('outputs/lanes/c4/provenance/parity_source_'+str(i)+'.json') for i in range(2)]
    proofs = [json.loads(p.read_text()) for p in fixtures]
    folder = package('c4-apollo-smoke-r'+str(args.attempt), args.account,
        {str(p): p.read_text() for p in paths},
        {'entries':[p['entry'] for p in proofs], 'apollo_profile':args.profile},
        [*paths, *fixtures, Path('scripts/lanes/c4/prepare_apollo_smoke.py'),
         Path('scripts/lanes/c4/package_c4.py'), Path('docs/lanes/c4/APOLLO_SMOKE_CONTRACT.md')],
        phase='smoke', result_root='c4-apollo-smoke', entrypoint='apollo_smoke_worker',
        kernels=['aajayagh/sc203-v26-k1plus-stage-pilot-r1'], gpu=True, internet=True)
    path = folder/'manifest.json'; manifest = json.loads(path.read_text())
    manifest['collect_paths'] = ['c4-apollo-smoke/result.json']
    manifest['attempt'] = args.attempt
    manifest['author_profile'] = args.profile
    if args.attempt == 2:
        manifest['previous_failed_ref'] = prior['kernel_ref']
        manifest['candidate_policy'] = 'Second author-published configuration; not an inference-identical repair; no quality outcomes used'
    path.write_text(json.dumps(manifest, indent=2)+'\n')
