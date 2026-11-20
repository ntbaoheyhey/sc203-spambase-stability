"""Prepare matched E3 no-X training or an exact continuation within the same cap."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from guards import ROOT,job_folder
from package_c4 import package,sha
from src.lanes.c4.baselines.v33_contract import canonical_hash
from src.lanes.c4.baselines.v33_e3_delivery import E3_TESTED_PATHS,validate_e3_delivery,validate_e3_proof
from src.lanes.c4.baselines.v33_resume import build_resume_plan


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--account',required=True)
    parser.add_argument('--attempt',type=int,default=1)
    parser.add_argument('--guard-proof',type=Path,required=True)
    parser.add_argument('--resume-parent',type=Path)
    args=parser.parse_args()
    assert args.guard_proof.parent==Path('outputs/lanes/c4/provenance')
    delivery_path=Path('outputs/lanes/c4/inputs/v33/dft0_e3_delivery.json')
    delivery=validate_e3_delivery(json.loads(delivery_path.read_text()))
    contract=delivery['training_contract']
    proof=json.loads(args.guard_proof.read_text())
    validate_e3_proof(ROOT,proof)
    paths=[Path(n) for n in E3_TESTED_PATHS if n.startswith('src/') or n.endswith('/v33_dft0_e3_worker.py')]
    paths.append(delivery_path)
    inputs=[*map(Path,E3_TESTED_PATHS),delivery_path,args.guard_proof,Path('scripts/lanes/c4/package_c4.py')]
    spec=dict(delivery_path=str(delivery_path),training_contract=contract,resume_plan=None)
    kernels=list(delivery['kernel_sources']);pins=list(delivery['kernel_source_pins'])
    if args.resume_parent:
        folder=job_folder(ROOT,args.resume_parent)
        parent=json.loads((folder/'manifest.json').read_text())
        parent_proof_path=Path('outputs/lanes/c4/provenance')/(folder.name+'_verified.json')
        parent_proof=json.loads(parent_proof_path.read_text())
        result_path=folder/'collected'/parent['result_path'];recipe_path=result_path.with_name('recipe.json')
        result=json.loads(result_path.read_text());recipe=json.loads(recipe_path.read_text())
        assert parent_proof['all_pass'] and parent_proof['private_verified']
        assert parent_proof['result_sha256']==sha(result_path)
        source=dict(ref=parent['kernel_ref'],version=parent['version'],private=True,
                    source_sha256=parent['script_sha256'])
        spec['resume_plan']=build_resume_plan(delivery,parent,result,recipe,source)
        kernels.append(source['ref']);pins.append(source)
        inputs += [folder/'manifest.json',parent_proof_path,result_path,recipe_path]
    folder=package(f'c4-v33-dft0-e3-r{args.attempt}',args.account,
        {str(p):p.read_text() for p in paths},spec,inputs,phase='v33-pool-train',
        result_root=delivery['dft0_spec']['output_name'],entrypoint='v33_dft0_e3_worker',
        kernels=kernels,datasets=delivery['dataset_sources'],gpu=True,internet=True,
        authority=dict(phase='v33-pool-train',study='v33',split='POOL_TRAIN',official_split='train',
            arm='DFT0',bucket=contract['bucket'],training_contract_sha256=canonical_hash(contract)))
    path=folder/'manifest.json';record=json.loads(path.read_text())
    record.update(delivery_path=str(delivery_path),
        training_guard_proof=dict(path=str(args.guard_proof),sha256=sha(args.guard_proof)),
        resume_plan=spec['resume_plan'],kernel_source_pins=pins)
    record['collect_paths']=[delivery['dft0_spec']['output_name']+'/'+name for name in
        ('result.json','c2-worker-result.json','recipe.json','probe_before.json','probe_after.json',
         'mechanics.json','runtime.json','train.jsonl','failure.json','accelerator.json','resume.json')]
    path.write_text(json.dumps(record,indent=2)+'\n')


if __name__=='__main__':
    main()
