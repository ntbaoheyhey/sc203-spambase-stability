"""Export C2-114 from the two completed PQ/fast batches and original S scalars."""
import csv
import json
import math
from collections import Counter

import requests

from devfit32_inputs_v34 import OUT, cohort
from guard_c3 import guard
from kaggle_access import authenticate, output_pages
from run_scalar_k4_v34 import original_s


DIRECT = 'IAD_SONIC'
CONTROL = 'IAD_S_SONIC'
STRENGTHS = (0, 250, 500, 750, 1000)
METRICS = ('pq', 'mel_ssim', 'mmsnr', 'attr.xband.cosine_abs_error_after')
BATCHES = (
    (DIRECT, 'vanthinhh/sc203-c3-v34-e3-pq-fast32-r2'),
    (CONTROL, 'cementtttt/sc203-c3-v34-iads-pq-fast32-r1'),
)
FOLDER = OUT / 'devfit32_v34'


def read_selected(family, ref, lock, eligible):
    owner, name = ref.split('/')
    guard(owner, ref)
    result = json.loads((FOLDER / name / 'result.json').read_text())
    assert result['status'] == 'COMPLETE' and not result['failures'] and result['split_lock'] == lock
    api = authenticate(owner)
    url, = (entry.url for page in output_pages(api, ref) for entry in page.files
            if entry.file_name == 'batch_v34/scores.jsonl')
    scores = {}
    with requests.get(url, stream=True, timeout=90) as response:
        response.raise_for_status()
        for line in response.iter_lines():
            row = json.loads(line)
            key = row['row_id']
            if key not in eligible:
                continue
            assert row['plan_id'] == result['plan_id'] and row['source_id'] == eligible[key]['source_id']
            fields = {'pq': METRICS[:1], 'fast': METRICS[1:]}[row['component']]
            target = scores.setdefault((key, row['arm']), {})
            for field in fields:
                value = row['values'][field]
                assert field not in target and math.isfinite(value)
                target[field] = value
    strengths = STRENGTHS if family == DIRECT else STRENGTHS[1:]
    assert scores.keys() == {(key, f'{family}_w{w:04d}') for key in eligible for w in strengths}
    assert all(set(record) == set(METRICS) for record in scores.values())
    aliases = {tuple(row) for row in result.get('pcm_aliases', []) if row[0] in eligible}
    expected = {(key, CONTROL + '_w0000', DIRECT + '_w0000') for key in eligible} if family == CONTROL else set()
    assert aliases == expected
    return scores, aliases


def main():
    lock, members = cohort()
    eligible = {key: row for key, row in members.items()
                if row['types'] == ['xband'] and row['hidden_clipping'][0] is False}
    counts = Counter(row['source_id'] for row in eligible.values())
    assert (len(counts), len(eligible)) == (8, 9)
    baseline = original_s(members, lock)
    scores = {(key, 'S'): {m: baseline[key][m] for m in METRICS} for key in eligible}
    alias_of = {}
    for family, ref in BATCHES:
        records, aliases = read_selected(family, ref, lock, eligible)
        scores.update(records)
        for key, arm, original in aliases:
            scores[key, arm] = scores[key, original]
            alias_of[key, arm] = original

    configs = [('S', '')] + [(f'{f}_w{w:04d}', w / 1000) for f, _ in BATCHES for w in STRENGTHS]
    rows = []
    for key, member in sorted(eligible.items()):
        sid = member['source_id']
        for arm, strength in configs:
            record = scores[key, arm]
            assert all(math.isfinite(record[m]) for m in METRICS)
            rows.append(dict(source_id=sid, row_id=key, n_variants=counts[sid], arm=arm, w=strength,
                             pcm_alias_of=alias_of.get((key, arm), ''), **record))
    assert len(rows) == len(scores) == 99
    path = FOLDER / 'locked_single_xband_variants.csv'
    temporary = path.with_suffix('.csv.tmp')
    with temporary.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(path)
    print(f'{path.name}: {len(rows)} rows, {len(counts)} sources, {len(eligible)} variants, {len(alias_of)} aliases')


if __name__ == '__main__':
    main()
