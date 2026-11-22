"""Freeze the 24-track selector roster and stage only its original C/X on Kaggle."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

from sonic_val_population_v35 import OUT, REV, git, val_rows

DESIGN = 'e86c43c5171c26214ea84aa6e76497b2f732548b'
DATASET = 'amaai-lab/SonicMasterDataset'
ROLE = 'separator_selection'
ROSTER = OUT / 'selector24.json'
STAGE = Path('src/lanes/c3/sonic_selector_stage_v35.py')


def roster():
    history_path = OUT / 'source_history.csv'
    raw = git('show', f'{DESIGN}:{history_path}')
    if raw != history_path.read_bytes():
        raise ValueError('VAL source roles differ from the design')
    history = list(csv.DictReader(io.StringIO(raw.decode())))
    rank = lambda sid: (hashlib.sha256(('SC203-VAL-SELECT-v1|' + sid).encode()).hexdigest(), sid)
    eligible = [r['source_id'] for r in history if r['outside_known_lists'] == r['vocal'] == 'True']
    selected = sorted(eligible, key=rank)[:24]
    held_out = {r['source_id'] for r in history if r['design_role'] == 'held_out_for_design'}
    if (len(eligible) != 237 or len(selected) != len(set(selected)) or len(held_out) != 307
            or set(selected) != {r['source_id'] for r in history if r['design_role'] == ROLE}
            or held_out.intersection(selected)):
        raise ValueError('Selector membership differs from the locked source roles')
    catalog = val_rows()
    rows = []
    for sid in selected:
        variants = sorted(catalog[sid], key=lambda r: r['row_id'])
        if [r['row_id'] for r in variants] != [f'{sid}_deg{i}' for i in range(1, 8)]:
            raise ValueError(f'Incomplete selector track {sid}')
        for r in variants:
            if (r['vocal_label'] != 'vocal' or r['inner_split'] != 'val' or r['sample_rate'] != 44100
                    or r['target_sample_rate'] != 44100 or r['clip_end'] - r['clip_start'] != 30
                    or not r['prompt'].strip()):
                raise ValueError(f'Invalid selector source metadata for {r["row_id"]}')
            rows.append(dict(r, parquet_path=f'data/{Path(r["metadata_shard"]).stem}.parquet'))
    return dict(design_commit=DESIGN, dataset=DATASET, revision=REV, role=ROLE,
                source_history_sha256=hashlib.sha256(raw).hexdigest(), source_ids=selected,
                n_sources=len(selected), n_variants=len(rows), n_held_out_sources=len(held_out),
                columns={'x': 'input_flac', 'c': 'gt_flac'}, native_frames=1323000,
                scoring_support=[0, 1320960], rows=rows)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action', choices=('roster', 'submit-stage', 'collect-stage'))
    p.add_argument('owner', nargs='?')
    p.add_argument('name', nargs='?')
    p.add_argument('--resume', action='append', default=[])
    args = p.parse_args()
    if args.action == 'roster':
        data = roster()
        tmp = ROSTER.with_suffix('.tmp')
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + '\n')
        tmp.replace(ROSTER)
        print(ROSTER, data['n_sources'], data['n_variants'], hashlib.sha256(ROSTER.read_bytes()).hexdigest())
        return
    if not args.owner or not args.name:
        p.error('Staging and collection require the owner and job name')
    from kaggle_v34 import collect, program, submit
    from guard_c3 import guard
    guard(args.owner, args.owner + '/' + args.name)
    if args.action == 'collect-stage':
        collect(args.owner, args.name, {'manifest.json'}, 'selector_stage', OUT / args.name, include_failed=True)
        return
    raw = ROSTER.read_bytes()
    data = json.loads(raw)
    if data != roster():
        raise ValueError('Selector inputs differ from the registered metadata')
    for ref in args.resume:
        owner, slug = ref.split('/')
        guard(owner, ref)
        if not slug.startswith('sc203-c3-v34-val-selector-stage-'):
            raise ValueError('Unexpected selector stage checkpoint')
    spec = dict(data, roster_sha256=hashlib.sha256(raw).hexdigest(), ref=args.owner + '/' + args.name,
                resume=args.resume, worker_seconds=5400)
    submit(args.owner, args.name, program(STAGE, spec, 'selector_stage'), kernels=args.resume,
           internet=True, timeout=6000)


if __name__ == '__main__':
    main()
