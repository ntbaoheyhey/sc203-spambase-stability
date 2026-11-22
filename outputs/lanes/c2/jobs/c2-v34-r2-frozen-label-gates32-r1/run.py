import base64,json,zlib
FILES=json.loads(zlib.decompress(base64.b64decode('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')))
SPEC=json.loads('{"code_commit": "b53d51fac51746ae698d38a453c6b89c77b2ca50", "worker_sha256": "1cc63071d5716752835f1769d6b125fbfd0476d6a6a603ab541e2514911e33f5", "training": {"prompt-vocal": {"kernel_ref": "doanemily/sc203-c2-v34-r2-prompt-vocal-train-r3", "checkpoint_sha256": "5868c197dcaa03fd22cc468c1d989237ba7086f64ec90c07e157123270b701db"}, "no-prompt": {"kernel_ref": "doanemily/sc203-c2-v34-r2-no-prompt-train-r2", "checkpoint_sha256": "51bcbdcc9b7adb2472adcf6f86ebca40d427cfce5bc87423898e77bef470db0e"}}, "freeze_commit": "358a4e64bb7094e3f13d962421bdbb89daa95906", "selected_w": 0.5, "seed": 20261120, "draws": 10000, "request_commit": "20a0783e9ca27de8b9af0ef89b47610d0acd067f", "stats_commit": "2c3ad082ea8d3a8c28e7e04d56604cad3c6553c4", "kernel_ref": "doanemily/sc203-c2-v34-r2-frozen-label-gates32-r1", "embedded_hashes": {"request.json": "7a36771b4a3d05fed9a9dec72a74000d62d200d9c44eb58006f8eb61f41e4466", "iad/__init__.py": "9cfc4f4eea4530f8a7b7140cbcf8ca6f7b6b7cf279c4cdc757dfff4bd93e8abb", "iad/data.py": "86bce24889a2e1c2b43776313825629ad2a1670e5ca4e9571b6bc2fe269a3b59", "iad/round2.py": "c05d560b2827588417c9063e8c7ad7cf7141626a5f91ba12dab9623c83c1af2f", "devfit32_tables_v34.py": "5dec8d507161e29b854388ce06c13b5dc824c644638e1e91edaa817d4e4acffc", "e0_focus_v34.py": "941e3c76677427981bd9aa20994702d3f63b7dd8ad1d5a455f3bb417c43e79b8"}}')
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

main_round2_gates(SPEC,FILES)
