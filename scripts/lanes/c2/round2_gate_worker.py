"""Read the learned label gates on private Kaggle and export source-balanced summaries."""
import json
from pathlib import Path
import sys
import tempfile
from time import monotonic

import numpy as np
import torch
from torch.nn import functional as F


def checkpoint_gates(paths, training, n_labels, file_hash):
    expected = {entry['checkpoint_sha256']: variant for variant, entry in training.items()}
    gates = {}
    for path in paths:
        variant = expected.get(file_hash(path))
        if variant is None:
            continue
        if variant in gates:
            raise ValueError('Duplicate checkpoint for ' + variant)
        # Historical recipes store torch.__version__ as PyTorch's own string subclass.
        from torch.torch_version import TorchVersion
        with torch.serialization.safe_globals([TorchVersion]):
            state = torch.load(path, map_location='cpu', weights_only=True)
        recipe = state['recipe']
        mode = 'labels' if variant == 'prompt-vocal' else 'null'
        if (state.get('schema') != 1 or state['step'] != 2000 or recipe['seed'] != 20333
                or recipe['prompt_mode'] != mode or recipe['vocal_mode'] != 'stem'):
            raise ValueError('Wrong frozen prompt or stem recipe for ' + variant)
        learned = state['learned']
        weight = learned['extra.gate.weight']
        bias = learned['extra.gate.bias']
        if (weight.shape != (5, n_labels) or bias.shape != (5,)
                or not torch.isfinite(weight).all() or not torch.isfinite(bias).all()):
            raise ValueError('Invalid label gate for ' + variant)
        gates[variant] = (weight.float(), bias.float())
    if gates.keys() != training.keys():
        raise ValueError('Missing a frozen checkpoint on the private mounts')
    return gates


@torch.inference_mode()
def gate_shifts(labels, gates):
    weight, bias = gates['prompt-vocal']
    zero = torch.zeros_like(labels)
    full = F.linear(labels, weight, bias).sigmoid()
    full_null = F.linear(zero, weight, bias).sigmoid()
    no_prompt = F.linear(zero, *gates['no-prompt']).sigmoid()
    # Convert 0..1 gate units to percentage points, without changing either checkpoint.
    within = (full - full_null).double().numpy() * 100
    between = (full - no_prompt).double().numpy() * 100
    bias_gap = float((full_null[0] - no_prompt[0]).abs().double().mean() * 100)
    null_span = float((no_prompt.amax(dim=0) - no_prompt.amin(dim=0)).amax() * 100)
    return np.stack((within, np.abs(within), np.abs(between)), axis=-1), bias_gap, null_span


def panel_responses(items, shifts, groups, draws, seed):
    rows = []
    lookup = {r['row_id']: i for i, r in enumerate(items)}
    if len(lookup) != len(items):
        raise ValueError('Duplicate variant in the frozen render request')
    for scope, keys in groups.items():
        by_source = {}
        for key in sorted(keys):
            i = lookup[key]
            by_source.setdefault(items[i]['source_id'], []).append(i)
        source = np.array([shifts[by_source[s]].mean(axis=0) for s in sorted(by_source)])
        if not len(source):
            raise ValueError('Empty registered label panel: ' + scope)
        # The first row is the mean of the five per-layer statistics for each song.
        data = np.concatenate((source.mean(axis=1, keepdims=True), source), axis=1)
        point = data.mean(axis=0)
        ix = draws(len(source))
        lo, hi = np.quantile(data[ix].mean(axis=1), [.025, .975], axis=0)
        blocks = ['mean_of_five'] if scope.startswith('single_') else ['mean_of_five', *range(5)]
        for j, block in enumerate(blocks):
            row = dict(scope=scope, layer=block, n_sources=len(source), n_pairs=len(keys), draws=len(ix),
                       seed=seed, unit='gate_percentage_points')
            for k, metric in enumerate(('within_signed', 'within_abs', 'vs_no_prompt_abs')):
                row[metric], row[metric + '_lo'], row[metric + '_hi'] = point[j, k], lo[j, k], hi[j, k]
            rows.append(row)
    return rows


def main_round2_gates(spec, files):
    started = monotonic()
    output = Path.cwd() / 'round2-gates'
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        root = Path(tmp)
        for name, content in files.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
        sys.path.insert(0, str(root))
        from iad.data import file_hash
        from iad.round2 import TYPES, type_vector
        from devfit32_tables_v34 import DRAWS, SEED, draws, write_csv
        from e0_focus_v34 import TYPES as FOCUS_TYPES, population

        request = json.loads(files['request.json'])
        if request['split'] != 'DEV_FIT' or request['gate_eligible'] or (DRAWS, SEED) != (spec['draws'], spec['seed']):
            raise ValueError('Expected the frozen DEV_FIT panel and its source draws')
        items = request['items']
        members = {r['row_id']: r for r in items}
        singles, vocal, focus = population(members)
        torch.set_num_threads(1)
        gates = checkpoint_gates((Path('/') / 'kaggle/input').rglob('iad-train/latest.pt'), spec['training'], len(TYPES), file_hash)
        labels = torch.cat([type_vector(r['types'], 'cpu') for r in items])
        shifts, bias_gap, null_span = gate_shifts(labels, gates)
        groups = dict(DEV_FIT32=set(members), FOCUS_union=focus, vocal_panel=vocal)
        groups.update({'single_' + name: {k for k in singles if members[k]['types'] == [name]} for name in FOCUS_TYPES})
        rows = panel_responses(items, shifts, groups, draws, SEED)
        stage = root / 'results'
        stage.mkdir()
        write_csv(stage / 'gate_response.csv', rows)
        result = dict(status='COMPLETE_FROZEN_LABEL_GATES', n_sources=len({r['source_id'] for r in items}), n_pairs=len(items),
                      selected_w=spec['selected_w'], draws=DRAWS, seed=SEED, freeze_commit=spec['freeze_commit'],
                      training=spec['training'], bias_only_mean_abs_gap_pp=bias_gap, null_model_max_observed_span_pp=null_span,
                      mean_abs_gate_shift_pp={r['scope']: r['within_abs'] for r in rows if r['layer']=='mean_of_five'},
                      wall_s=monotonic() - started)
        (stage / 'result.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
        stage.rename(output)
