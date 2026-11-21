"""Read blend coordinates from a C4 DEV_FIT request and align C3 scores by arm."""
import csv
import json
import math

import numpy as np


# The original requests predate blend_alpha and use tenths for BLEND_01 ... BLEND_09.
LEGACY_ALPHA = {'S': 0, **{f'BLEND_{i:02d}': i / 10 for i in range(1, 10)}, 'X': 1}


def blend_grid(request_path=None):
    weights = LEGACY_ALPHA
    if request_path is not None:
        request = json.loads(request_path.read_text())
        if request.get('split') != 'DEV_FIT' or request.get('gate_eligible'):
            raise ValueError('Expected an exploratory C4 DEV_FIT request')
        weights = request.get('blend_alpha', LEGACY_ALPHA)
        declared = {'S', 'X'} | {arm for arm in request['candidate_arms'] if arm.startswith('BLEND_')}
        if not isinstance(weights, dict) or set(weights) != declared:
            raise ValueError('blend_alpha must name both endpoints and every requested blend arm')
    if any(type(a) not in (int, float) or not math.isfinite(a) or not 0 <= a <= 1
           for a in weights.values()):
        raise ValueError('Blend coordinates must be finite numbers between 0 and 1')
    if weights['S'] != 0 or weights['X'] != 1 or len(set(weights.values())) != len(weights):
        raise ValueError('Expected distinct blend coordinates from S = 0 to X = 1')
    arms = sorted(weights, key=weights.__getitem__)
    return arms, np.array([weights[arm] for arm in arms], dtype=float)


def score_rows(path, arms, *, require_all_blend_arms=True):
    selected = set(arms)
    with path.open(newline='') as stream:
        for row in csv.DictReader(stream):
            arm = row['arm']
            if arm in selected:
                yield row
            elif require_all_blend_arms and arm.startswith('BLEND_'):
                raise ValueError(f'Missing coordinate for scored arm {arm}. Supply its C4 --blend-request.')


def grid_columns(arms, alpha):
    coordinates = dict(zip(arms, alpha))
    if coordinates == LEGACY_ALPHA:
        return {}  # Preserve the published 11-node table format.
    return dict(blend_nodes=len(arms), blend_arm_alpha=json.dumps(coordinates, separators=(',', ':')))
