"""Restore exact original metadata before the unchanged, guarded F0 entry."""
import io
import json
from pathlib import Path
import unittest


def stage_bound_metadata(spec, input_root, output_root):
    from sonic_panel.fgd_contracts import pinned_json
    from full_cache_owner_metadata_v22 import stage_original_results
    source = pinned_json(spec['original_cache_inputs'])
    oracle = spec['oracle']
    if (source['account'] != spec['account']
            or source['source_hashes'] != oracle['source_hashes']
            or source['cache']['manifest'] != oracle['train_manifest']):
        raise ValueError('Original cache input scope differs from the matched arm')
    expected = []
    for part in source['cache']['partitions']:
        item = part['io_spec']
        expected.extend([
            dict(owner_ref=item['owner_refs']['audio'], logical_name='train-audio/result.json',
                 pin=item['cache']['audio_result']),
            dict(owner_ref=item['owner_refs']['ec'], logical_name='train-ec/result.json',
                 pin=item['ec_result']),
        ])
    if len(expected) != 42 or expected != source['metadata_transport']:
        raise ValueError('All 42 original cache metadata owners must be retained')
    for row in expected:
        if source['source_hashes'].get(row['pin']['path']) != row['pin']['sha256']:
            raise ValueError('Original metadata pin differs from certified source')
    original = spec['original_full_cache']
    if oracle['train_cache'] != original['cache'] or oracle['runtime_bootstrap'] != original['bootstrap']:
        raise ValueError('Arm must use the original full-cache and runtime receipts')
    expected.extend(dict(owner_ref=original['owner_ref'],
                         logical_name='full-train-cache-owner/' + name + '.json',
                         pin=original[name]) for name in ('result', 'cache', 'bootstrap'))
    return stage_original_results(expected, input_root, output_root)


def main(spec, session_started):
    from sonic_panel.fgd_contracts import sha256_file
    if Path('STOP').exists():
        raise RuntimeError('Root STOP')
    for name, digest in spec['compact_transport_source_hashes'].items():
        if sha256_file(name) != digest:
            raise ValueError('Compact F0 transport source changed')
    output = Path('paired-f0-owner-transport')
    output.mkdir(exist_ok=False)
    suite = unittest.defaultTestLoader.loadTestsFromName('test_paired_f0_owner_transport_v22')
    log = io.StringIO()
    tested = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
    (output / 'tests.log').write_text(log.getvalue())
    if not tested.wasSuccessful() or tested.testsRun != 7:
        raise ValueError('Compact owner transport contracts failed')
    staged = stage_bound_metadata(spec, '/kaggle/input', Path.cwd())
    with (output / 'result.json').open('x') as stream:
        json.dump(dict(status='PASS_BOUND_ORIGINAL_METADATA_TRANSPORT', tests=tested.testsRun,
                       staging=staged, model_calls=0, metric_calls=0, training_steps=0), stream, indent=2)
        stream.write('\n')
    from paired_f0_entry_v22 import main as original_entry
    return original_entry(spec, session_started)
