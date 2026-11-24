"""Bind the already published Apollo profile to saved fixed-TRAIN P5 waveforms."""
import argparse
import json
from pathlib import Path
from package_c4 import package


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--account', required=True); args = parser.parse_args()
    base = Path('src/lanes/c4/baselines')
    paths = [base/'apollo_pins.json', *sorted((base/'vendor/apollo').rglob('*'))]
    paths = [p for p in paths if p.is_file()]
    paths.append(Path('scripts/lanes/c4/apollo_smoke_worker.py'))
    fixtures = [Path('outputs/lanes/c4/provenance/parity_source_'+str(i)+'.json') for i in range(2)]
    proofs = [json.loads(p.read_text()) for p in fixtures]
    verified = Path('outputs/lanes/c4/provenance/c4-apollo-smoke-r2_verified.json')
    assert json.loads(verified.read_text())['all_pass']
    folder = package('c4-apollo-post-p5-smoke-r1', args.account,
        {str(p): p.read_text() for p in paths},
        dict(entries=[p['entry'] for p in proofs], apollo_profile='published_chunk', input_arm='P5'),
        [*paths, *fixtures, verified, Path('scripts/lanes/c4/prepare_apollo_post.py'),
         Path('scripts/lanes/c4/package_c4.py'), Path('docs/lanes/c4/PIPELINE_SMOKE_CONTRACT.md')],
        phase='smoke', result_root='c4-apollo-smoke', entrypoint='apollo_smoke_worker',
        kernels=['aajayagh/sc203-v30-h1-infer-p0-r1'], gpu=True, internet=True)
    path = folder/'manifest.json'; manifest = json.loads(path.read_text())
    manifest['collect_paths'] = ['c4-apollo-smoke/result.json']
    manifest['author_profile'] = 'published_chunk'; manifest['input_arm'] = 'P5'
    manifest['candidate_policy'] = 'Same candidate2 inference; explicit post-decoder adaptation, no parameter search'
    path.write_text(json.dumps(manifest, indent=2)+'\n')
