"""Count outcome-free source profiles available for C1-109 planning."""
import csv
import json
import subprocess
from collections import Counter, defaultdict

from devfit32_inputs_v34 import OUT, cohort
from run_focus_v34 import FOCUS_PIN


TYPES = ('dark', 'xband', 'comp', 'volume')


def counts(rows):
    sources = defaultdict(list)
    for row in rows:
        sources[row['source_id']].append(row)
    result = Counter()
    for group in sources.values():
        assert len(group) == 7 and len({r['vocal_label'] for r in group}) == 1
        types = {r['types'][0] for r in group if len(r['types']) == 1 and not r['hidden_clipping'][0]}
        flags = tuple(int(label in types) for label in TYPES) + (int(group[0]['vocal_label'] == 'vocal'),)
        if any(flags):
            result[flags] += 1
    return result


def main():
    _, fit = cohort()
    path = 'outputs/lanes/c3/splits_v33/DEV_GATE_rows.jsonl'
    raw = subprocess.check_output(['git', 'show', FOCUS_PIN + ':' + path])
    gate = [json.loads(line) for line in raw.splitlines()]
    assert all(row['split'] == 'DEV_GATE' for row in gate)
    a, b = counts(fit.values()), counts(gate)
    assert sum(a.values()) == 28 and sum(b.values()) == 256
    target = OUT/'devfit32_v34/e0_label_profile_support.csv'
    with target.open('w', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow([*TYPES, 'vocal', 'dev_fit_sources', 'dev_gate_sources',
                         'balanced_half_min_for_profile', 'balanced_half_max_for_profile'])
        for flags in sorted(a.keys() | b.keys()):
            writer.writerow([*flags, a[flags], b[flags], b[flags] // 2, (b[flags] + 1) // 2])


if __name__ == '__main__':
    main()
