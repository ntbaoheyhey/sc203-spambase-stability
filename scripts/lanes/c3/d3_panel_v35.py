"""Read C4's locked final D3 roster, its delivered request and the matching S scores."""
import hashlib
import json
import math
import subprocess
from collections import Counter

from devfit32_inputs_v34 import OUT


C4_REQUEST = 'b7cff05a20e2f24f502bd2cb0e67373c9e4ca6d5'
C4_ROSTER = '57c2656b0dc9ee306d0c9f3fd0282ef5ba88c4f3'
VOCAL_PIN = 'a5979fffeda2cf7b2325fcaada62939c477e7c0f'
MIX_NAME = 'sc203-c3-v34-d3-mix15-r1'
VOCAL_NAME = 'sc203-c3-v34-d3-vocal15-r1'


def final_panel(lock):
    roster = json.loads(subprocess.check_output([
        'git', 'show', C4_ROSTER+':outputs/lanes/c4/inputs/v35/d3_vocal_panel.json']))
    raw = subprocess.check_output([
        'git', 'show', C4_REQUEST+':outputs/lanes/c4/requests/v35_d3_vocal15_full.json'])
    request = json.loads(raw)
    items = {r['row_id']:r for r in request['items']}
    membership = {r['row_id']:r['source_id'] for r in roster['rows']}
    assert roster['split'] == request['split'] == 'DEV_FIT' and not request['gate_eligible']
    assert request['split_lock_sha256'] == roster['split_lock_sha256'] == lock
    assert request['candidate_arms'] == [roster['reference'], *roster['arms']] == ['S','SEP_SM','SEP_SM_V']
    assert len(items) == len(request['items']) == len(roster['rows']) == roster['n_pairs'] == request['n_pairs']
    assert {k:r['source_id'] for k,r in items.items()} == membership
    assert Counter(membership.values()) == dict.fromkeys(roster['source_ids'], 7)
    assert len(set(roster['source_ids'])) == roster['n_sources'] == request['n_sources'] >= 10
    assert set(roster['pilot_outside_primary']).isdisjoint(roster['source_ids'])
    assert all(r['vocal_label'] == 'vocal' and all(pin['scoring_support'] == [0,1320960]
               for pin in r['arms'].values()) for r in items.values())
    assert roster['scorer_commit'] == VOCAL_PIN
    assert request['primary_vocal_metric'] == roster['vocal_metric'] == 'msrkit_mmsnr_48k'
    assert request['mix_metric'] == roster['mix_metric'] == 'Audiobox PQ'
    assert request['bootstrap'] == roster['bootstrap'] == dict(unit='source', draws=10000, seed=20261120)
    assert request['decision_rule'] == roster['rule']
    assert roster['rule']['vocal_ci95_lower_strictly_above'] == 0
    assert roster['rule']['mix_mean_delta_pq_at_least'] == -.05
    return request, membership, hashlib.sha256(raw).hexdigest()


def original_s_pq(items, lock):
    """Bind each scalar from the original reference job to its canonical waveform."""
    records = OUT/'jobs/c3-v33-latent-fit-p001-r2/collected/c3-v33-latents/items'
    for key, item in items.items():
        record = json.loads((records/key/'record.json').read_text())
        assert record['row_id'] == key and record['source_id'] == item['source_id']
        assert record['split_lock_sha256'] == lock and record['score_support'] == [0,1320960]
        files = {f['name']:f['sha256'] for f in record['files']}
        for arm, name in [('C','C.flac'), ('X','X.flac'), ('S','S.wav')]:
            pin = item['arms'][arm]
            assert pin['sha256'] == files[name] and pin['path'] == f'c3-v33-latents/items/{key}/{name}'
    scores = {}
    path = OUT/'devfit32_v34/sc203-c3-v34-reference32-r1/scores.jsonl'
    with path.open() as stream:
        for line in stream:
            row = json.loads(line)
            key = row['row_id']
            if key in items and row['arm'] == 'S' and row['component'] == 'pq':
                assert row['plan_id'] == '1725cbc74794f29547821a65259e7ce2cedb701657d0ba4e619aa0586b4d6e53'
                assert key not in scores and items[key]['source_id'] == row['source_id']
                value = row['values']['pq']
                assert math.isfinite(value)
                scores[key] = value
    assert scores.keys() == items.keys()
    return scores
