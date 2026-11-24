"""Run original train extraction and require any inherited first-seen receipt."""
import importlib
import json
from pathlib import Path

def main(spec):
    worker = spec['native_compatibility']['worker']
    if worker not in ('train_partition_audio_v22', 'train_partition_audio_reuse_v22'):
        raise ValueError('Unexpected original train extraction entry')
    importlib.import_module(worker).main(spec)
    from sonic_panel.fgd_contracts import sha256_file
    checked = []
    for item in spec['native_compatibility']['prior_first_seen']:
        path = Path(item['logical_path'])
        observed = json.loads(path.read_text())
        if observed != item['value'] or sha256_file(path) != item['sha256']:
            raise ValueError('Previously observed decoded identity changed in recovery')
        checked.append(dict(path=str(path), sha256=sha256_file(path)))
    out = Path('native-compatibility')
    out.mkdir(exist_ok=False)
    with (out/'result.json').open('x') as stream:
        json.dump(dict(status='COMPLETE_NATIVE_COMPATIBLE_TRAIN_AUDIO',
            original_first_seen_verified=checked,
            original_audio_result_sha256=sha256_file('train-audio/result.json'),
            channel_rule='duplicate_mono_without_gain; stored original FLAC bytes unchanged',
            metric_calls=0, model_calls=0, training_steps=0),stream,indent=2)
        stream.write('\n')
