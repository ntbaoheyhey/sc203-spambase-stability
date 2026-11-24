"""Prepare fresh full E2 or an exact unfinished DFT0 continuation, never warm start."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from package_c4 import package, sha
from guards import job_folder, ROOT
from src.lanes.c4.baselines.v33_contract import canonical_hash
from src.lanes.c4.baselines.v33_dft0_delivery import validate_delivery
from src.lanes.c4.baselines.v33_resume import build_resume_plan


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--delivery', type=Path, required=True)
    parser.add_argument('--guard-proof', type=Path, required=True)
    parser.add_argument('--resume-proof', type=Path, required=True)
    parser.add_argument('--account', required=True)
    parser.add_argument('--attempt', type=int, default=1)
    parser.add_argument('--resume-parent', type=Path)
    args = parser.parse_args()
    for path in [args.delivery, args.guard_proof, args.resume_proof]:
        assert path.is_relative_to(Path('outputs/lanes/c4')) and '..' not in path.parts
    delivery = validate_delivery(json.loads(args.delivery.read_text())); contract = delivery['training_contract']
    assert delivery['c2_spec']['recipe'] == delivery['full_e2_recipe']['recipe']
    assert delivery['c2_spec']['recipe']['steps'] == 400 and delivery['c2_spec']['recipe']['require_sources'] == 64
    assert delivery['starting_state'] == 'FRESH_ORIGINAL_DECODER; no smoke warm start'
    proof = json.loads(args.resume_proof.read_text())
    assert proof['all_pass'] and proof['private_verified'] and proof['phase'] == 'guard-test'
    base = Path('src/lanes/c4/baselines'); scripts = Path('scripts/lanes/c4')
    paths = [base/name for name in ('v33_training.py','v33_contract.py','v33_precision.py',
                                  'dft0_command.py','v33_dft0_delivery.py','v33_resume.py')]
    paths += [scripts/'v33_dft0_full_worker.py', scripts/'v33_pool_verify_worker.py', args.delivery]
    for path in [base/'v33_resume.py', scripts/'v33_dft0_full_worker.py', scripts/'v33_pool_verify_worker.py']:
        assert proof['source_hashes'][str(path)] == sha(path), 'Resume/full runtime controls are stale'
    inputs = [*paths, args.guard_proof, args.resume_proof, scripts/'prepare_v33_full_dft0.py',
              scripts/'guards.py', scripts/'job_c4.py', scripts/'package_c4.py',
              Path('docs/lanes/c4/DFT0_EXECUTION_v33.md')]
    spec = dict(delivery_path=str(args.delivery), training_contract=contract, resume_plan=None)
    kernels = list(delivery['kernel_sources']); pins = list(delivery['kernel_source_pins'])
    if args.resume_parent:
        folder = job_folder(ROOT, args.resume_parent)
        parent = json.loads((folder/'manifest.json').read_text())
        parent_proof_path = Path('outputs/lanes/c4/provenance')/(folder.name+'_verified.json')
        parent_proof = json.loads(parent_proof_path.read_text())
        result_path = folder/'collected'/parent['result_path']; result = json.loads(result_path.read_text())
        recipe_path = result_path.with_name('recipe.json'); recipe = json.loads(recipe_path.read_text())
        assert parent_proof['all_pass'] and parent_proof['private_verified']
        assert parent_proof['result_sha256'] == sha(result_path)
        source = dict(ref=parent['kernel_ref'], version=parent['version'], private=True,
                      source_sha256=parent['script_sha256'])
        spec['resume_plan'] = build_resume_plan(delivery, parent, result, recipe, source)
        kernels.append(source['ref']); pins.append(source)
        inputs += [folder/'manifest.json', parent_proof_path, result_path, recipe_path]
    folder = package(f'c4-v33-dft0-e2a-full-r{args.attempt}', args.account,
        {str(p):p.read_text() for p in paths}, spec, inputs,
        phase='v33-pool-train', result_root=delivery['dft0_spec']['output_name'],
        entrypoint='v33_dft0_full_worker', kernels=kernels, datasets=delivery['dataset_sources'],
        gpu=True, internet=True, authority=dict(phase='v33-pool-train', study='v33', split='POOL_TRAIN',
            official_split='train', arm='DFT0', bucket=contract['bucket'],
            training_contract_sha256=canonical_hash(contract)))
    path = folder/'manifest.json'; record = json.loads(path.read_text())
    record['delivery_path'] = str(args.delivery)
    record['training_guard_proof'] = dict(path=str(args.guard_proof), sha256=sha(args.guard_proof))
    record['resume_guard_proof'] = dict(path=str(args.resume_proof), sha256=sha(args.resume_proof))
    record['resume_plan'] = spec['resume_plan']; record['kernel_source_pins'] = pins
    record['collect_paths'] = [delivery['dft0_spec']['output_name']+'/'+name for name in
        ('result.json','c2-worker-result.json','recipe.json','probe_before.json','probe_after.json',
         'mechanics.json','runtime.json','train.jsonl','failure.json','accelerator.json','pool-verify.json','resume.json')]
    path.write_text(json.dumps(record, indent=2)+'\n')


if __name__ == '__main__':
    main()
