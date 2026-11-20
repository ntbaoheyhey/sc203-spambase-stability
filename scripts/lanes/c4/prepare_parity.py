"""Build two predetermined one-source TRAIN parity jobs without copying C1 scores."""
import argparse
import json
from pathlib import Path
from package_c4 import package


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--account',required=True)
    parser.add_argument('--part',type=int,choices=[0,1],required=True)
    args=parser.parse_args()
    ep=Path('src/lanes/c4/eval')
    pp=Path('outputs/lanes/c4/provenance')/('parity_source_'+str(args.part)+'.json')
    proof=json.loads(pp.read_text());pins=json.loads((ep/'c1_metric_pins.json').read_text())
    paths=[ep/n for n in ['c1_runtime.py','parity.py','c1_sources.json','c1_metric_pins.json']]
    paths.append(Path('scripts/lanes/c4/parity_worker.py'))
    spec={k:pins[k] for k in ['offline_bootstrap','metric_pins','metric_sources','visqol','metric_cache_manifest_sha256']}
    # The pinned C1 worker supports one source through its existing decision_parity branch.
    spec.update(item='h1',phase='score',part=args.part,entries=[proof['entry']],
        source_ids=[proof['source_id']],arms=proof['arms'],scoring_profile='decision',decision_parity=True,
        support_frames=1320960,support_id='common',output_root='c4-parity',
        cohort_sha256=proof['cohort_sha256'],parity_reference=proof)
    folder=package('c4-parity-p'+str(args.part)+'-r1',args.account,
        {str(p):p.read_text() for p in paths},spec,
        [*paths,pp,Path('scripts/lanes/c4/prepare_parity.py'),Path('scripts/lanes/c4/package_c4.py'),
         Path('docs/lanes/c4/EVAL_CONTRACT.md')],phase='parity',result_root='c4-parity',
        entrypoint='parity_worker',kernels=[*proof['mounts']['kernel_sources'],proof['source_kernel']],
        datasets=proof['mounts']['dataset_sources'])
    # Metadata-only collection, never waveform or model artifacts.
    path=folder/'manifest.json';manifest=json.loads(path.read_text())
    manifest['collect_paths']=['c4-parity/result.json','c4-parity/scorer-result.json','c4-parity/runtime.json',
                               'c4-parity/windows.json','c4-parity/alignment.jsonl','runtime-lock.json']
    path.write_text(json.dumps(manifest,indent=2)+'\n')


if __name__=='__main__':main()
