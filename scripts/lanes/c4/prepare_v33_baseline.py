"""Prepare a fixed v33 arm only from a committed C3 delivery and input contract."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from package_c4 import package, sha
from src.lanes.c4.baselines.v33_contract import validate_fit, canonical_hash


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--account', required=True)
    parser.add_argument('--arm', choices=['BLEND_M1', 'POST', 'D3'], required=True)
    parser.add_argument('--input-manifest', type=Path, required=True)
    parser.add_argument('--delivery', type=Path, required=True)
    parser.add_argument('--shard', type=int, required=True)
    parser.add_argument('--attempt', type=int, default=1)
    args = parser.parse_args()
    for path in (args.input_manifest, args.delivery):
        assert not path.is_absolute() and '..' not in path.parts
        assert path.is_relative_to(Path('outputs/lanes/c4'))
    manifest = validate_fit(json.loads(args.input_manifest.read_text()))
    from v33_c3_delivery import PLAN, validate_c3_delivery
    cohort_binding = validate_c3_delivery(manifest, args.arm, args.shard)
    delivery = json.loads(args.delivery.read_text())
    assert delivery['input_manifest_file_sha256'] == sha(args.input_manifest)
    assert delivery['c3_contract_sha256'] == manifest['c3_contract_sha256']
    assert delivery['c3_geometry_ack_message'] and delivery['c1_split_ack_message']
    assert delivery['waveform_ready'] is True
    kernels = list(delivery['kernel_sources']); datasets = list(delivery.get('dataset_sources', []))
    for ref in [*kernels, *datasets]:
        assert len(ref.split('/')) >= 2 and ref.split('/')[1].startswith('sc203-')
    base = Path('src/lanes/c4/baselines'); script = Path('scripts/lanes/c4'); evaluation = Path('src/lanes/c4/eval')
    paths = [base/'v33_contract.py', base/'v33_precision.py', base/'v33_transforms.py',
             base/'m1_v33_pin.json', base/'vendor/sc203/m1.py']
    names = {'BLEND_M1': ('v33_fit_worker', 'c4-v33-fit'),
             'POST': ('v33_post_worker', 'c4-v33-post'), 'D3': ('v33_d3_worker', 'c4-v33-d3')}
    entrypoint, result_root = names[args.arm]
    paths.append(script/(entrypoint+'.py'))
    if args.arm in {'POST', 'D3'}:
        paths.append(script/'sonicmaster_cli_worker.py')
    if args.arm == 'POST':
        paths += [base/'apollo_pins.json', *[p for p in (base/'vendor/apollo').rglob('*') if p.is_file()]]
        kernels.append('hoangan269/sc203-c4-apollo-smoke-r2')
    if args.arm == 'D3':
        assert delivery['c3_vocal_metric_ack_message']
        assert any(row.get('vocal_panel') is True for row in manifest['rows'])
        paths += [base/'sonicmaster_pins.json', script/'v33_model_runtime.py', script/'v33_sm5_observer.py',
                  Path('outputs/lanes/c4/provenance/sonicmaster_cli_source_binding.json')]
        paths += [p for p in (base/'vendor/sonicmaster/SM5').rglob('*') if p.is_file()]
        paths += [evaluation/name for name in ('extractors.py', 'c1_runtime.py', 'separator_pins.json', 'separator_sources.json')]
        pin = json.loads((evaluation/'separator_pins.json').read_text())
        kernels += pin['kernel_sources']; datasets += pin['dataset_sources']
    inputs = [*paths, args.input_manifest, args.delivery, PLAN, script/'plan_v33_shards.py',
              script/'v33_c3_delivery.py', script/'prepare_v33_baseline.py', script/'package_c4.py',
              script/'guards.py', Path('docs/lanes/c4/BASELINE_PLAN_v33.md')]
    folder = package(f'c4-v33-{args.arm.lower()}-p{args.shard:03d}-r{args.attempt}', args.account,
                     {str(p): p.read_text() for p in paths},
                     dict(input_manifest=manifest, input_manifest_sha256=canonical_hash(manifest),
                          c3_cohort_binding=cohort_binding), inputs,
                     phase='v33-dev-fit', result_root=result_root, entrypoint=entrypoint,
                     kernels=list(dict.fromkeys(kernels)), datasets=list(dict.fromkeys(datasets)),
                     gpu=args.arm != 'BLEND_M1', internet=delivery.get('enable_internet', False),
                     authority=dict(phase='v33-dev-fit', study='v33', split='DEV_FIT', official_split='train',
                                    arm=args.arm, input_manifest_sha256=canonical_hash(manifest)))
    path = folder/'manifest.json'; record = json.loads(path.read_text())
    # Access observations contain the original recipient, which is not part of
    # the immutable source identity when a prepared shard changes leased owner.
    identity = {'ref', 'id', 'private', 'version', 'source_sha256'}
    for pin in delivery['kernel_source_pins']:
        assert identity <= set(pin) <= identity | {'kind', 'recipient'}
    record['kernel_source_pins'] = [
        {key: pin[key] for key in pin if key in identity}
        for pin in delivery['kernel_source_pins']]
    record['collect_paths'] = [result_root+'/result.json']
    path.write_text(json.dumps(record, indent=2)+'\n')


if __name__ == '__main__':
    main()
