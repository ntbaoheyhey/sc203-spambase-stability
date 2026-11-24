"""Prepare one fixed public baseline only after all three remote prerequisites."""
import argparse
import json
from pathlib import Path
from guards import validate_public_intake_proof
from package_c4 import package, sha
from public_baseline_guard import (PUBLIC_BASELINE_AUTHORITY, SISNR_BOUND_SOURCES,
    validate_public_baseline, validate_public_baseline_mounts)


def main():
    parser = argparse.ArgumentParser()
    for name in ['account','guard-proof','intake-proof','sisnr-proof']:
        parser.add_argument('--'+name, required=True)
    args = parser.parse_args()
    proof_paths = {name:Path(getattr(args,name)) for name in ['guard_proof','intake_proof','sisnr_proof']}
    proofs = {name:json.loads(p.read_text()) for name,p in proof_paths.items()}
    intake_proof = proofs['intake_proof']
    result_path = Path(intake_proof['result_path'])
    intake_result = json.loads(result_path.read_text())
    cohort_path = result_path.with_name('cohort.json')
    intake = dict(kernel_ref=intake_proof['kernel_ref'],version=intake_proof['version'],
                  result_sha256=intake_proof['result_sha256'],cohort_sha256=intake_result['cohort_sha256'])
    base = Path('src/lanes/c4')
    paths = [base/'eval'/n for n in ['msr.py','msr_clap.py','msr_clap_pin.json','c1_runtime.py',
             'c1_sources.json','sisnr.py','sisnr_pin.json','vendor/msrkit/calculate_metrics.py','vendor/msrkit/LICENSE']]
    paths += sorted(p for p in (base/'eval/vendor/torchmetrics').rglob('*') if p.is_file())
    paths += [base/'baselines/msr_bsrnn_pins.json']
    paths += sorted(p for p in (base/'baselines/vendor/msrkit').rglob('*') if p.is_file())
    paths += [Path('scripts/lanes/c4')/n for n in ['public_bsr_reproduction_worker.py','public_baseline_guard.py','guards.py']]
    paths.append(Path('outputs/lanes/c4/provenance/reproduction_sources/msrkit_inference.py'))
    pins = json.loads((base/'eval/c1_metric_pins.json').read_text())
    inputs = [*paths,*map(Path,SISNR_BOUND_SOURCES),*proof_paths.values(),
              result_path,cohort_path,Path(proofs['sisnr_proof']['result_path']),
              base/'eval/c1_metric_pins.json',Path('docs/lanes/c4/PUBLIC_BSR_PROTOCOL.md'),
              Path('scripts/lanes/c4/prepare_public_bsr_reproduction.py'),Path('scripts/lanes/c4/package_c4.py'),
              Path('tests/lanes/c4/test_guards.py'),Path('tests/lanes/c4/test_public_baseline_guard.py'),
              Path('scripts/lanes/c4/guard_worker.py')]
    folder = package('c4-msrbench-bsr-r1', args.account, {str(p):p.read_text() for p in paths},
                     dict(authority=PUBLIC_BASELINE_AUTHORITY,intake=intake,offline_bootstrap=pins['offline_bootstrap']),
                     inputs,phase='public-reproduction-baseline',authority=PUBLIC_BASELINE_AUTHORITY,
                     result_root='c4-msrbench-bsr',entrypoint='public_bsr_reproduction_worker',
                     kernels=[intake['kernel_ref']],
                     datasets=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'],gpu=True,internet=True)
    path = folder/'manifest.json'; manifest = json.loads(path.read_text())
    for name,p in proof_paths.items():
        manifest[name] = dict(path=str(p),sha256=sha(p))
    manifest['intake'] = intake
    manifest['collect_paths'] = ['c4-msrbench-bsr/result.json','c4-msrbench-bsr/per_source.jsonl','runtime-lock.json']
    validate_public_intake_proof(Path.cwd(),manifest)
    validate_public_baseline(Path.cwd(),manifest)
    validate_public_baseline_mounts(json.loads((folder/'kernel-metadata.json').read_text()),manifest)
    path.write_text(json.dumps(manifest,indent=2)+'\n')


if __name__ == '__main__':
    main()
