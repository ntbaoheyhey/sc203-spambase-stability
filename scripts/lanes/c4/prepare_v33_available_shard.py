"""Select a preplanned complete source from the already verified fit4 release."""
import argparse
import copy
from datetime import datetime, timezone
import json
from pathlib import Path

from account_pool_c4 import ensure_inputs
from guards import ROOT, check_local
from package_c4 import sha
from v33_c3_delivery import PLAN, validate_c3_delivery


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--arm',choices=['POST','D3'],required=True)
    parser.add_argument('--shard',type=int,required=True)
    parser.add_argument('--account',required=True)
    args=parser.parse_args();check_local(ROOT)
    base=Path('outputs/lanes/c4/inputs/v33')
    parent_path=base/'devfit_p001.json';parent=json.loads(parent_path.read_text())
    delivery=json.loads((base/'devfit_p001_delivery.json').read_text())
    references=json.loads((base/'devfit_p001_references.json').read_text())
    plan=json.loads(PLAN.read_text())
    arm=next(p for p in plan['plans'] if p['arm']==args.arm)
    shard=next(s for s in arm['shards'] if s['index']==args.shard)
    by_id={r['pair_id']:r for r in parent['rows']}
    assert all(row in by_id for row in shard['pair_ids']), 'Await C3 release for missing sources'
    subset=copy.deepcopy(parent);subset['rows']=[by_id[row] for row in shard['pair_ids']]
    validate_c3_delivery(subset,args.arm,args.shard)
    stem=f'devfit_{args.arm.lower()}_p{args.shard:03}'
    output=base/(stem+'.json');ref_path=base/(stem+'_references.json');delivery_path=base/(stem+'_delivery.json')
    assert not any(p.exists() for p in [output,ref_path,delivery_path])
    refs={r['row_id']:r for r in references['items']}
    references['items']=[refs[row] for row in shard['pair_ids']]
    if args.arm=='D3':
        first=json.loads((base/'devfit_d3_p001_delivery_r2.json').read_text())
        for key in ['c3_vocal_metric_ack_message','c3_vocal_metric_pin','remaining_dependency']:
            delivery[key]=first[key]
        assert all(r['vocal_panel'] for r in subset['rows'])
    pins=ensure_inputs(args.account,kernels=delivery['kernel_sources'],datasets=delivery.get('dataset_sources',[]))
    original={r['ref']:r for r in delivery['kernel_source_pins']}
    for pin in pins:
        assert all(pin[k]==original[pin['ref']][k] for k in ['ref','version','private','source_sha256'])
    output.write_text(json.dumps(subset,indent=2)+'\n')
    ref_path.write_text(json.dumps(references,indent=2)+'\n')
    delivery.update(input_manifest_file_sha256=sha(output),kernel_source_pins=pins,
        parent_input=dict(path=str(parent_path),sha256=sha(parent_path)),
        subset_rule=dict(arm=args.arm,shard_index=args.shard,rule='Previously committed whole source and all seven variants'),
        enable_internet=True,internet_basis='Same transport setting as verified first POST/D3 shard; model/wheel hashes unchanged',
        utc=datetime.now(timezone.utc).isoformat(),submission_ready=True)
    delivery_path.write_text(json.dumps(delivery,indent=2)+'\n')
    print(json.dumps(dict(arm=args.arm,shard=args.shard,source_ids=shard['source_ids'],pairs=len(subset['rows']),submitted=False)))
