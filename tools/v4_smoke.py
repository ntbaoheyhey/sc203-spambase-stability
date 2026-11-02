#!/usr/bin/env python3
"""Subsecond synthetic numerical work; no datasets, models, torch or network."""
import argparse
import json
import math
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from msr_lab.runlog import RunLog, resolve_config


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--allow-dirty', action='store_true')
    parser.add_argument('--dirty-reason', default='')
    parser.add_argument('--fail-fixture', action='store_true')
    parser.add_argument('--test-receipt', type=Path)
    args = parser.parse_args()
    config = resolve_config({'runtime': {'external_configs': [str(args.test_receipt)] if args.test_receipt else []}})
    test_receipt = json.loads(args.test_receipt.read_text()) if args.test_receipt else None
    # Manifest is versioned before any numerical work begins.
    manifest = ROOT/'docs/v4/fixture_manifest.json'
    with RunLog(ROOT, config, manifest=manifest, allow_dirty=args.allow_dirty,
                dirty_reason=args.dirty_reason) as run:
        f = config['fixture']
        values = []
        for index in range(f['items']):
            start = time.perf_counter()
            x = [f['amplitude']*math.sin(2*math.pi*f['frequency_hz']*i/config['audio']['sample_rate'])
                 for i in range(f['samples'])]
            y = [sample+f['error_amplitude'] for sample in x]
            mse = sum((a-b)**2 for a, b in zip(x, y))/len(x)
            elapsed = time.perf_counter()-start
            values.append(mse)
            middle = {'guard_activated': False, 'alpha_blend': config['audio']['alpha_blend'],
                      'gate_threshold': config['audio']['gate_threshold'],
                      'gate_features': {'input_peak': max(map(abs, x))}, 'fixture_only': True}
            run.item(song_id=f'fixture_song_{index}', clip_id='0', stem='synthetic',
                     condition='constant_offset', method='arithmetic_fixture',
                     seed=config['seeds']['degradation'], duration_seconds=len(x)/config['audio']['sample_rate'],
                     processing_seconds=elapsed, metrics={'fixture_mse': mse}, intermediates=middle)
            run.event('fixture', parameters=f, values=middle, item_id=f'fixture_song_{index}')
        # Exercise training log schema; these are artificial values, not training.
        run.step(step=0, epoch=0, train_loss=values[0], val_metric=values[0],
                 learning_rate=config['training']['learning_rate'], grad_norm=0.0,
                 gpu_memory_bytes=0, metrics={'fixture_only': True})
        if args.fail_fixture:
            raise RuntimeError('Intentional failure fixture: verify failed registry row')
        mean = sum(values)/len(values)
        run.set_summary(primary_metric='fixture_mse', primary_value=mean, ci95=[min(values), max(values)],
                        aggregation='identical deterministic fixtures; CI is degenerate, not a research estimate',
                        n_songs=f['items'], secondary_metrics={
                            'pytest_passed': test_receipt['pytest_passed'],
                            'pytest_seconds': test_receipt['pytest_seconds'],
                            'pytest_exit_code': test_receipt['exit_code'],
                        } if test_receipt else {})
    print(run.run_id)
    print(run.path)


if __name__ == '__main__':
    main()
