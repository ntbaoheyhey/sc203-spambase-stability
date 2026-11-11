"""Stage unchanged metadata from explicit original owners, never audio or latents."""
import io
import json
from pathlib import Path
import unittest


def stage_original_results(records, input_root, output_root):
    from owner_mounted_pin_v22 import owner_result_pin
    from stage_original_metadata_v22 import target_path, sha
    if (Path(output_root)/'STOP').exists():
        raise RuntimeError('Root STOP')
    prepared = []
    targets = set()
    for record in records:
        pin = record['pin']
        target = target_path(output_root, pin['path'])
        if target in targets or target.suffix != '.json':
            raise ValueError('Duplicate or non-JSON owner metadata target')
        targets.add(target)
        current = Path(output_root)
        for part in target.relative_to(output_root).parts:
            current = current/part
            if current.is_symlink():
                raise ValueError('Symlink in owner metadata destination')
        source = owner_result_pin(input_root, record['owner_ref'], record['logical_name'], pin)
        if target.exists() and (not target.is_file() or sha(target) != pin['sha256']):
            raise ValueError('Conflicting original metadata; preserve existing bytes')
        prepared.append((source, target, pin))
    created = reused = 0
    for source, target, pin in prepared:
        if (Path(output_root)/'STOP').exists():
            raise RuntimeError('Root STOP')
        if sha(source) != pin['sha256']:
            raise ValueError('Original mounted metadata changed during staging')
        if target.exists():
            if sha(target) != pin['sha256']:
                raise ValueError('Existing metadata changed during staging')
            reused += 1
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open('xb') as stream:
                stream.write(source.read_bytes())
            if sha(target) != pin['sha256']:
                raise ValueError('Staged metadata hash changed')
            created += 1
    return dict(status='PASS_ORIGINAL_OWNER_METADATA_STAGE', files=len(prepared),
                created=created, reused=reused, audio_files=0, latent_files=0,
                model_calls=0, metric_calls=0)


def main(spec, session_started):
    expected = []
    for part in spec['cache']['partitions']:
        item = part['io_spec']
        expected += [dict(owner_ref=item['owner_refs']['audio'], logical_name='train-audio/result.json',
                          pin=item['cache']['audio_result']),
                     dict(owner_ref=item['owner_refs']['ec'], logical_name='train-ec/result.json',
                          pin=item['ec_result'])]
    if spec['metadata_transport'] != expected or len(expected) != 42:
        raise ValueError('All original owner metadata bindings required')
    out = Path('full-cache-metadata-transport')
    out.mkdir(exist_ok=False)
    suite = unittest.defaultTestLoader.loadTestsFromName('test_full_cache_owner_metadata_v22')
    log = io.StringIO()
    result = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
    (out/'tests.log').write_text(log.getvalue())
    if not result.wasSuccessful() or result.testsRun != 7:
        raise ValueError('Owner metadata transport contracts failed')
    receipt = stage_original_results(expected, '/kaggle/input', Path.cwd())
    receipt['tests'] = result.testsRun
    (out/'result.json').write_text(json.dumps(receipt, indent=2)+'\n')
    from full_train_cache_worker_v22 import main as full_audit
    full_audit(spec, session_started)
