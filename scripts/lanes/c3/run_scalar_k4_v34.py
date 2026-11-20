"""Launch the C1-103 check using original per-variant E3 and S scores."""
import argparse
import json
from pathlib import Path

from devfit32_inputs_v34 import OUT, cohort
from kaggle_v34 import collect, program, submit


def original_s(members, lock):
    """Project the original S score records onto the requested columns for transport."""
    jobs = ['blend-m1-fast-r1', *[f'blend-m1-p{i:03}-fast-r1' for i in range(2,9)]]
    rows = {}
    for job in [*jobs, 'reference28-full-r3']:
        path = OUT/'jobs'/('c3-v33-'+job)/'collected/c3-v33-devfit-scores/result.json'
        body = json.loads(path.read_text())
        assert body['split_lock_sha256'] == lock and body['status'] == 'COMPLETE'
        for row in body['rows']:
            if row['arm'] != 'S':
                continue
            k = row['row_id']
            assert row['split']=='DEV_FIT' and row['score_support']==[0,1320960]
            assert members[k]['source_id']==row['source_id']
            if job == 'reference28-full-r3':
                rows[k]['pq'] = row['audiobox']['PQ']
                continue
            assert k not in rows
            rows[k] = dict(mel_ssim=row['mel_ssim'], mmsnr=row['mmsnr']['value'], kl=row['kl'])
            if 'xband' in members[k]['types']:
                rows[k]['attr.xband.cosine_abs_error_after'] = row['attributes']['metrics']['xband']['values']['cosine_abs_error_after']
    path = OUT/'devfit32_v34/sc203-c3-v34-reference32-r1/scores.jsonl'
    with path.open() as stream:
        for line in stream:
            row = json.loads(line)
            if (row['arm'], row['component']) == ('S','pq'):
                k = row['row_id']
                assert members[k]['source_id']==row['source_id'] and 'pq' not in rows[k]
                rows[k]['pq'] = row['values']['pq']
    assert rows.keys()==members.keys() and all('pq' in values for values in rows.values())
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('submit','collect'))
    parser.add_argument('owner')
    parser.add_argument('name')
    args=parser.parse_args()
    if args.action=='collect':
        collect(args.owner,args.name,{'scalar_k4.csv'},'k4',OUT/'devfit32_v34'/args.name)
    else:
        lock,members=cohort()
        original='vanthinhh/sc203-c3-v34-e3-pq-fast32-r2'
        published='vanthinhh/sc203-c3-v34-e3-scalar32-r1'
        spec=dict(lock=lock,members=members,reference=original_s(members,lock),original=original,published=published)
        submit(args.owner,args.name,program(Path('src/lanes/c3/scalar_k4_v34.py'),spec,'k4'),
               [original,published],timeout=900)
