"""Prepare source-pinned H1 TRAIN64 saved-vector distribution parity."""
import argparse
import json
from pathlib import Path
from package_c4 import package


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--account',required=True); args = parser.parse_args()
    base = Path('src/lanes/c4/eval'); reference = Path('outputs/lanes/c4/provenance/h1_fad_reference.json')
    pin = json.loads(reference.read_text()); metrics = json.loads((base/'c1_metric_pins.json').read_text())
    paths = [base/n for n in ['distribution_fad.py','c1_runtime.py','c1_sources.json']]
    paths.append(Path('scripts/lanes/c4/fad_parity_worker.py'))
    folder = package('c4-fad-parity-r1',args.account,{str(p):p.read_text() for p in paths},
        dict(reference=pin,offline_bootstrap=metrics['offline_bootstrap']),
        [*paths,reference,base/'c1_metric_pins.json',Path('scripts/lanes/c4/prepare_fad_parity.py'),
         Path('scripts/lanes/c4/package_c4.py'),Path('docs/lanes/c4/FAD_PARITY_CONTRACT.md')],
        phase='parity',result_root='c4-fad-parity',entrypoint='fad_parity_worker',
        kernels=[p['kernel_ref'] for p in pin['parts']]+[pin['reference_kernel']],
        datasets=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'])
    p = folder/'manifest.json'; manifest = json.loads(p.read_text())
    manifest['collect_paths'] = ['c4-fad-parity/result.json','runtime-lock.json']
    p.write_text(json.dumps(manifest,indent=2)+'\n')
