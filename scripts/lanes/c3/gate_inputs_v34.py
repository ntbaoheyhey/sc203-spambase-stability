"""Stage a deterministic slice of the locked gate, prioritizing FOCUS sources."""
import argparse
import json
from pathlib import Path
from collections import defaultdict
from devfit32_inputs_v34 import OUT,cohort
from run_focus_v34 import FOCUS_PIN
from kaggle_v34 import program,submit,collect


def selected(offset,count):
    lock,_=cohort()
    root=OUT/'splits_v33'
    population=[json.loads(s) for s in (root/'DEV_GATE_rows.jsonl').read_text().splitlines()]
    assert len(population)==2100
    groups=defaultdict(list)
    for r in population:groups[r['source_id']].append(r)
    def is_focus(group):
        return any(r['vocal_label']=='vocal' or (
            len(r['types'])==1 and r['types'][0] in ('dark','xband','comp','volume') and not r['hidden_clipping'][0])
            for r in group)
    assert len(groups)==300 and sum(is_focus(group) for group in groups.values())==256
    ids=sorted(groups,key=lambda s:(not is_focus(groups[s]),s))
    assert 0<=offset<300 and 0<count<=300-offset
    items=[r for s in ids[offset:offset+count] for r in groups[s]]
    assert len(items)==7*count
    row_ids={r['row_id'] for r in items}
    with (OUT/'provenance/splits_v33_transport_index.jsonl').open() as f:
        index={row['row_id']:row['global_index'] for line in f for row in [json.loads(line)] if row['row_id'] in row_ids}
    return dict(dataset='amaai-lab/SonicMasterDataset',revision=json.loads((root/'lock.json').read_text())['dataset_revision'],
                split_lock=lock,focus_pin=FOCUS_PIN,items=[dict(r,global_index=index[r['row_id']]) for r in items])


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=('stage','collect'));p.add_argument('owner');p.add_argument('name')
    p.add_argument('--offset',type=int,default=0);p.add_argument('--count',type=int,default=28);args=p.parse_args()
    if args.action=='collect':
        collect(args.owner,args.name,{'result.json'},'gate_stage',OUT/'gate_v34'/args.name)
    else:
        submit(args.owner,args.name,program(Path('src/lanes/c3/gate_stage_v34.py'),selected(args.offset,args.count),'gate_stage'),
               timeout=43200,internet=True)
