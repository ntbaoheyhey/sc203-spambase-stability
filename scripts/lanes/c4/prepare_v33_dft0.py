"""Package the officially delivered, committed C2 E2a smoke recipe on C4."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from package_c4 import package, sha
from src.lanes.c4.baselines.v33_contract import canonical_hash
from src.lanes.c4.baselines.v33_dft0_delivery import validate_delivery


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--delivery',type=Path,required=True)
    parser.add_argument('--guard-proof',type=Path,required=True)
    parser.add_argument('--account',required=True)
    parser.add_argument('--attempt',type=int,default=1)
    args=parser.parse_args()
    for path in (args.delivery,args.guard_proof):
        assert not path.is_absolute() and '..' not in path.parts
        assert path.is_relative_to(Path('outputs/lanes/c4'))
    delivery=validate_delivery(json.loads(args.delivery.read_text()))
    contract=delivery['training_contract']
    assert contract['bucket']=='E2a' and delivery['c2_spec']['recipe']['steps']==200
    assert delivery['c2_spec']['recipe']['require_sources']==8, 'This worker is only the paired stage8 smoke'
    assert delivery['dft0_spec']['output_name']=='c4-v33-dft0-e2a'
    base=Path('src/lanes/c4/baselines');scripts=Path('scripts/lanes/c4')
    paths=[base/name for name in ('v33_training.py','v33_contract.py','v33_precision.py',
                                  'dft0_command.py','v33_dft0_delivery.py')]
    paths += [scripts/'v33_dft0_worker.py',scripts/'v33_stage8_verify_worker.py',args.delivery]
    spec=dict(delivery_path=str(args.delivery),training_contract=contract)
    folder=package(f'c4-v33-dft0-e2a-smoke-r{args.attempt}',args.account,
        {str(p):p.read_text() for p in paths},spec,
        [*paths,args.guard_proof,scripts/'prepare_v33_dft0.py',scripts/'guards.py',
         scripts/'job_c4.py',scripts/'package_c4.py',Path('docs/lanes/c4/DFT0_EXECUTION_v33.md')],
        phase='v33-pool-train',result_root='c4-v33-dft0-e2a',entrypoint='v33_dft0_worker',
        kernels=delivery['kernel_sources'],datasets=delivery['dataset_sources'],gpu=True,internet=True,
        authority=dict(phase='v33-pool-train',study='v33',split='POOL_TRAIN',official_split='train',
            arm='DFT0',bucket=contract['bucket'],training_contract_sha256=canonical_hash(contract)))
    path=folder/'manifest.json';record=json.loads(path.read_text())
    record['delivery_path']=str(args.delivery)
    record['training_guard_proof']=dict(path=str(args.guard_proof),sha256=sha(args.guard_proof))
    record['kernel_source_pins']=delivery['kernel_source_pins']
    record['collect_paths']=['c4-v33-dft0-e2a/'+name for name in
        ('result.json','c2-worker-result.json','recipe.json','probe_before.json','probe_after.json',
         'mechanics.json','runtime.json','train.jsonl','failure.json','accelerator.json','stage8-verify.json')]
    path.write_text(json.dumps(record,indent=2)+'\n')
