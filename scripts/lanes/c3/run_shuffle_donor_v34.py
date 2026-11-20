"""Run the signed donor projection for the delivered DEV_FIT32 shuffle control."""
import argparse
import hashlib
import json
from pathlib import Path

from devfit32_inputs_v34 import OUT, cohort
from kaggle_v34 import collect, program, submit


TABLES = {'donor_variants.csv', 'donor_sources.csv', 'donor_summary.csv', 'result.json'}


def prepare(path):
    lock, members = cohort()
    raw = path.read_bytes()
    request = json.loads(raw)
    comparison = request['requested_comparisons']
    assert request['split'] == 'DEV_FIT' and request['split_lock_sha256'] == lock
    assert not request['gate_eligible'] and comparison['donor_copy']['support'] == [0, 1320960]
    arms = request['candidate_arms']
    expected = [f'IAD_SHUFFLE_SONIC_w{w:04d}' for w in (0, 250, 500, 750, 1000)]
    assert arms == expected
    kernels = set(request['kernel_sources']) | set(comparison['reference']['raw_comparison_mounts'])
    rows = {}
    for item in request['items']:
        key = item['row_id']
        condition = item['conditioning']
        donor = condition['row_id']
        assert key not in rows and members[key]['source_id'] == item['source_id']
        assert condition['x_source'] == 'shuffled' and members[donor]['source_id'] != item['source_id']
        assert members[donor]['source_id'] == condition['source_id']
        rows[key] = dict(donor_id=donor, clean=item['arms']['C'], target=item['arms']['X'],
                         donor=condition['donor_x'], correct=item['paired_correct_x'],
                         shuffle={arm:item['arms'][arm] for arm in arms})
    assert rows.keys() == members.keys()
    modules = ('devfit32_batch_v34', 'devfit32_tables_v34', 'e0_focus_v34')
    spec = dict(lock=lock, request_sha256=hashlib.sha256(raw).hexdigest(), arms=arms,
                members=members, rows=rows, modules={m:Path('src/lanes/c3', m+'.py').read_text() for m in modules})
    return spec, sorted(kernels), request['dataset_sources']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('submit', 'collect'))
    parser.add_argument('owner')
    parser.add_argument('name')
    parser.add_argument('--request', type=Path)
    parser.add_argument('--resume')
    parser.add_argument('--k4-from',help='Recompute the paper contrasts from this original C3 donor run')
    args = parser.parse_args()
    if args.action == 'collect':
        if args.k4_from:
            collect(args.owner,args.name,{'donor_k4.csv'},'donor_k4',OUT/'devfit32_v34'/args.name)
        else:
            collect(args.owner, args.name, TABLES, 'shuffle_donor', OUT/'devfit32_v34'/args.name)
    else:
        if args.request is None:
            parser.error('--request is required for submission')
        spec, kernels, datasets = prepare(args.request)
        if args.k4_from:
            if args.resume or not args.k4_from.startswith(args.owner+'/sc203-c3-v34-shuffle-donor-'):
                parser.error('K4 reads an original donor output on the same owner')
            pairs = {k:[spec['members'][k]['source_id'], r['donor_id']] for k,r in spec['rows'].items()}
            check = dict(lock=spec['lock'],request_sha256=spec['request_sha256'],original=args.k4_from,pairs=pairs)
            submit(args.owner,args.name,program(Path('src/lanes/c3/donor_k4_v34.py'),check,'donor_k4'),
                   [args.k4_from],timeout=900)
        else:
            if args.resume:
                if not args.resume.startswith(args.owner + '/sc203-c3-v34-shuffle-donor-'):
                    parser.error('Expected an earlier C3 donor result on the same account')
                spec['resume'] = args.resume
                kernels.append(args.resume)
            submit(args.owner, args.name, program(Path('src/lanes/c3/shuffle_donor_v34.py'), spec, 'shuffle_donor'),
                   kernels, datasets, timeout=5400)
