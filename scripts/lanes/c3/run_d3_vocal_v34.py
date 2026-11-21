"""Run the original HTDemucs vocal scorer on missing D3 arms and pair with whole-mix PQ."""
import argparse
import csv
import hashlib
import json
import subprocess
from pathlib import Path

from devfit32_inputs_v34 import OUT, cohort
from kaggle_v34 import collect, program, submit


def prepare(owner):
    lock,members=cohort()
    path=OUT/'requests/d3_paired_full_vocal_plan_v33.json'
    raw=path.read_bytes()
    request=json.loads(raw)
    assert request['split']=='DEV_FIT' and request['split_lock_sha256']==lock and not request['gate_eligible']
    assert request['candidate_arms']==['S','SEP_SM','SEP_SM_V'] and len(request['items'])==14
    items={r['row_id']:r for r in request['items']}
    assert {r['source_id'] for r in items.values()}=={'1492585','1683638'}
    full_members={r['row_id']:r for r in (json.loads(line) for line in (OUT/'splits_v33/DEV_FIT_rows.jsonl').read_text().splitlines())}
    pin_path='outputs/lanes/c3/provenance/vocal_extractor_v33.json'
    pin_bytes=subprocess.check_output(['git','show','a5979fffeda2cf7b2325fcaada62939c477e7c0f:'+pin_path])
    pin=json.loads(pin_bytes)
    old=json.loads((OUT/'jobs/c3-v33-reference28-vocal-r2/collected/c3-v33-vocal/result.json').read_text())
    assert old['status']=='COMPLETE' and old['split_lock_sha256']==lock
    assert hashlib.sha256(pin_bytes).hexdigest()==old['vocal_pin_sha256']
    baseline={}
    for row in old['rows']:
        key=row['row_id']
        if key not in items or row['arm']!='S':
            continue
        assert row['source_id']==members[key]['source_id'] and row['score_support']==[0,1320960]
        assert row['vocal']['pin']==pin and row['vocal']['separation_support']==[0,1320960]
        assert all(row['audio_pins'][a]['sha256']==items[key]['arms'][a]['sha256'] for a in ('C','X','S'))
        baseline[key]=dict(value=row['vocal']['mmsnr']['value'],clean_stem=row['vocal']['clean_vocal_pcm_sha256'])
    assert baseline.keys()==items.keys()
    files={name:Path(name).read_text() for name in old['source_hashes']}
    assert all(hashlib.sha256(text.encode()).hexdigest()==old['source_hashes'][name] for name,text in files.items())
    separators=json.loads(files['src/lanes/c3/eval/separator_pins.json'])
    with (OUT/'devfit32_v34/sc203-c3-v34-d3-mix-r1/d3_mix_sources.csv').open() as f:
        quality=[r for r in csv.DictReader(f) if r['metric']=='pq']
    assert len(quality)==4 and all(r['n_pairs']=='7' for r in quality)
    kernels=(set(request['kernel_sources']) | set(separators['kernel_sources'])) - {
        'lquangnhtt/sc203-v20-visqol-setup-2-localefix-20261110','vanthinhh/sc203-c3-v33-metric-assets-r1'}
    native=dict(split='DEV_FIT',profile='full',split_lock_sha256=lock,items=request['items'],
                membership=[full_members[k] for k in items],source_hashes=old['source_hashes'],
                vocal_pin=pin,vocal_pin_sha256=old['vocal_pin_sha256'])
    return dict(native=native,files=files,baseline=baseline,quality=quality,
                original_request_sha256=hashlib.sha256(raw).hexdigest(),
                checkpoint_owner_slug='sc203-v25-t6-vocals-train198-r1',
                demucs_checkpoints=separators['demucs_checkpoints']), sorted(kernels), separators['dataset_sources']


def prepare_k4():
    """Read S component scores before any source averaging."""
    lock, members = cohort()
    request = json.loads((OUT/'requests/d3_paired_full_vocal_plan_v33.json').read_text())
    assert request['split'] == 'DEV_FIT' and request['split_lock_sha256'] == lock
    items = {row['row_id']: row for row in request['items']}
    assert len(items) == 14 and all(members[k]['source_id'] == row['source_id'] for k, row in items.items())
    reference = {k: {} for k in items}
    for metric, relative in (
        ('pq', 'c3-v33-reference28-full-r3/collected/c3-v33-devfit-scores/result.json'),
        ('vocal_mmsnr', 'c3-v33-reference28-vocal-r2/collected/c3-v33-vocal/result.json'),
    ):
        batch = json.loads((OUT/'jobs'/relative).read_text())
        assert batch['status'] == 'COMPLETE' and batch['split_lock_sha256'] == lock
        for row in batch['rows']:
            key = row['row_id']
            if key not in items or row['arm'] != 'S':
                continue
            assert metric not in reference[key] and row['source_id'] == items[key]['source_id']
            assert row['score_support'] == [0, 1320960] and row['split'] == 'DEV_FIT'
            assert all(row['audio_pins'][role]['sha256'] == items[key]['arms'][role]['sha256'] for role in ('C','S','X'))
            if metric == 'pq':
                reference[key][metric] = row['audiobox']['PQ']
            else:
                reference[key][metric] = row['vocal']['mmsnr']['value']
                reference[key]['clean_vocal_sha256'] = row['vocal']['clean_vocal_pcm_sha256']
    assert all(set(s) == {'pq', 'vocal_mmsnr', 'clean_vocal_sha256'} for s in reference.values())
    refs = ['vanthinhh/sc203-c3-v34-d3-mix-r1', 'vanthinhh/sc203-c3-v34-d3-vocal-r1']
    return dict(lock=lock, items=items, reference=reference, mix=refs[0], vocal=refs[1]), refs


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('submit','collect'))
    parser.add_argument('owner')
    parser.add_argument('name')
    parser.add_argument('--resume')
    parser.add_argument('--k4', action='store_true', help='Recompute four D3 effects from the original component records on CPU')
    args=parser.parse_args()
    if args.k4:
        if args.resume:
            parser.error('--resume applies to vocal scoring')
        if args.action == 'collect':
            collect(args.owner,args.name,{'d3_k4.csv'},'k4',OUT/'devfit32_v34'/args.name)
        else:
            spec,kernels=prepare_k4()
            submit(args.owner,args.name,program(Path('src/lanes/c3/d3_k4_v34.py'),spec,'k4'),kernels,timeout=900)
    elif args.action=='collect':
        collect(args.owner,args.name,{'result.json','d3_vocal_variants.csv','d3_joint_sources.csv','d3_joint.csv'},
                'd3_vocal',OUT/'devfit32_v34'/args.name,include_failed=True)
    else:
        spec,kernels,datasets=prepare(args.owner)
        if args.resume:
            if not args.resume.startswith(args.owner+'/sc203-c3-v34-d3-vocal-'):
                parser.error('Expected an earlier private D3 vocal run')
            spec['resume']=args.resume
            kernels.append(args.resume)
        submit(args.owner,args.name,program(Path('src/lanes/c3/d3_vocal_v34.py'),spec,'d3_vocal'),
               kernels,datasets,gpu=True,timeout=1800)
