"""Compare the three practical reconstruction models on their recorded TRAIN losses."""
import argparse
import csv
import json
import sys
from collections import defaultdict
from itertools import zip_longest
from pathlib import Path
from statistics import mean

import numpy as np


ROOT = Path(__file__).resolve().parents[3]
JOBS = ROOT / 'outputs/lanes/c2/jobs'
IAD = JOBS / 'c2-iad-e3-r1/collected/iad-train'
IADS = JOBS / 'c2-v34-iads-train-r3/collected/iad-train'
DFT0 = Path('outputs/lanes/c4/jobs/c4-v33-dft0-e3-r1/collected/c4-v33-dft0-e3-r1')
METRICS = ('loss', 'wave_l1', 'mrstft')
COORDINATE = ('source_id', 'variant_id', 'chunk_index', 'start_sample', 'frames')
ROUND1_CONTRASTS = (('E3', 'DFT0'), ('IAD-S', 'DFT0'), ('E3', 'IAD-S'))


def paired_probes(models, stats, seed, draws, contrasts=ROUND1_CONTRASTS):
    probes = {}
    for arm, result in models.items():
        for stage in ('before', 'after'):
            rows = result[f'fixed_probe_{stage}']['rows']
            keyed = {tuple(row[key] for key in COORDINATE): row for row in rows}
            if len(keyed) != len(rows) or not keyed:
                raise ValueError(f'Missing or duplicate fixed probe for {arm}, {stage}')
            probes[arm, stage] = keyed
    keys = sorted(probes[contrasts[0][0], 'after'])
    if any(set(probe) != set(keys) for probe in probes.values()):
        raise ValueError('Pairing requires the same source, variant, chunk and crop in each probe table')
    coordinates = defaultdict(list)
    for coord in keys:
        coordinates[coord[0]].append(coord)

    summaries = []
    for arm, reference in contrasts:
        for metric in METRICS:
            def source_values(model, stage):
                table = probes[model, stage]
                return np.array([mean(table[key][metric] for key in group) for group in coordinates.values()])
            initial = source_values(arm, 'before')
            initial_ref = source_values(reference, 'before')
            final = source_values(arm, 'after')
            final_ref = source_values(reference, 'after')
            if not np.isfinite([initial, initial_ref, final, final_ref]).all():
                raise ValueError(f'Nonfinite fixed probe loss for {arm} or {reference}, {metric}')
            delta = final - final_ref
            estimate = stats({sid: [v] for sid, v in zip(coordinates, delta)})
            n = estimate['n']
            omitted = (delta.sum() - delta) / (n - 1) if n > 1 else []
            summaries.append(dict(arm=arm, reference=reference, step=models[arm]['step'], metric=metric,
                                  n_sources=n, n_windows=len(keys), initial_arm_mean=initial.mean(),
                                  initial_reference_mean=initial_ref.mean(), final_arm_mean=final.mean(),
                                  final_reference_mean=final_ref.mean(), mean_delta=estimate['mean'],
                                  lo=estimate['lo'], hi=estimate['hi'],
                                  lower_sources=int((delta < 0).sum()), tied_sources=int((delta == 0).sum()),
                                  higher_sources=int((delta > 0).sum()),
                                  leave_one_out_min=min(omitted) if n > 1 else None,
                                  leave_one_out_max=max(omitted) if n > 1 else None,
                                  draws=draws if n > 1 else 0, seed=seed if n > 1 else None))
    return summaries


def logged_steps(path):
    with path.open() as stream:
        for line in stream:
            yield json.loads(line)


def online_losses(iad_path, dft_path, steps, block_size=500):
    """Summarize the observed batch objectives as the two models change during training."""
    blocks = []
    values, sources = [], set()
    for expected, (iad, dft) in enumerate(zip_longest(logged_steps(iad_path), logged_steps(dft_path)), 1):
        if iad is None or dft is None or iad['step'] != expected or dft['step'] != expected:
            raise ValueError('The online loss series must contain consecutive optimizer steps')
        if not np.isfinite([iad['loss'], dft['loss']]).all():
            raise ValueError(f'Nonfinite training loss at step {expected}')
        values.append((iad['loss'], dft['loss']))
        sources.update(sample['source_id'] for sample in iad['samples'])
        if expected % block_size == 0 or expected == steps:
            loss = np.array(values)
            delta = loss[:, 0] - loss[:, 1]
            blocks.append(dict(first_step=expected - len(values) + 1, last_step=expected, n_steps=len(values),
                               n_sources_in_e3_batches=len(sources), e3_mean=loss[:, 0].mean(),
                               dft0_mean=loss[:, 1].mean(), e3_minus_dft0=delta.mean(),
                               dft0_lower_steps=int((delta > 0).sum()), tied_steps=int((delta == 0).sum()),
                               e3_lower_steps=int((delta < 0).sum())))
            values, sources = [], set()
    if values or not blocks or blocks[-1]['last_step'] != steps:
        raise ValueError('Online loss series does not end at the requested final step')
    return blocks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--c3-root', type=Path, default=ROOT, help='Checkout with the source-bootstrap helper')
    parser.add_argument('--c4-root', type=Path, default=ROOT, help='Checkout with the completed practical DFT0 result')
    parser.add_argument('--output-dir', type=Path, required=True)
    parser.add_argument('--round2-results', type=Path, nargs=3, metavar=('FULL', 'NO_PROMPT', 'NO_VOCAL'),
                        help='Compare the two planned round-two contrasts from completed training result JSONs')
    args = parser.parse_args()
    sys.path.insert(0, str(args.c3_root / 'src/lanes/c3'))
    from devfit32_tables_v34 import DRAWS, SEED, stats

    if args.round2_results:
        from package_v34 import ROUND2_VARIANTS
        models = {}
        for name, path in zip(('prompt-vocal', 'no-prompt', 'no-vocal'), args.round2_results):
            result = json.loads(path.read_text())
            arch = result['architecture']
            if (result['status'] != 'COMPLETE' or result['no_x'] or result['x_source'] != 'x'
                    or arch['trainable_parameters'] != 459812
                    or (arch['prompt_mode'], arch['vocal_mode']) != ROUND2_VARIANTS[name]):
                raise ValueError(f'Expected a completed {name} checkpoint')
            models[name] = result
        contrasts = (('prompt-vocal', 'no-prompt'), ('prompt-vocal', 'no-vocal'))
    else:
        dft0 = args.c4_root / DFT0
        models = {'E3': json.loads((IAD / 'result.json').read_text()),
                  'IAD-S': json.loads((IADS / 'result.json').read_text()),
                  'DFT0': json.loads((dft0 / 'result.json').read_text())['train_result']}
        contrasts = ROUND1_CONTRASTS
    if any(r['step'] != 2000 or r['latent_source'] != 'sonic' or r['sources'] != 147 for r in models.values()):
        raise ValueError('Expected completed E3 training on the 147-source release')
    outputs = [('paired_train_probes.csv', paired_probes(models, stats, SEED, DRAWS, contrasts))]
    if not args.round2_results:
        outputs.append(('online_loss_by_step.csv', online_losses(IAD / 'train.jsonl', dft0 / 'train.jsonl',
                                                                  models['E3']['step'])))
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for name, rows in outputs:
        with (args.output_dir / name).open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)


if __name__ == '__main__':
    main()
