"""Reuse the v24 source manifests and rule; run pinned separation on Kaggle."""
import csv
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import uuid


def main(spec):
    assert Path('/kaggle/input').exists()
    started = time.perf_counter()
    out = Path('v25-vocals'); out.mkdir(exist_ok=False)
    os.environ['TORCH_HOME'] = '/kaggle/working/demucs-cache'
    os.environ['MPLCONFIGDIR'] = '/tmp/sc203-mpl'
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q',
        'demucs==4.0.1', 'soundfile==0.14.0'], check=True)
    with (out/'unit-tests.log').open('w') as log:
        subprocess.run([sys.executable, '-m', 'unittest', 'test_stems', '-v'],
            stdout=log, stderr=log, check=True)
    import torch
    from stems import StemCache, SETTINGS, sha
    from runlog import FIELDS
    engine = StemCache(out/'stems')
    if spec.get('expected_checkpoints') is not None:
        assert engine.checkpoints == spec['expected_checkpoints'], 'Pinned separator checkpoint mismatch'
        assert SETTINGS == spec['expected_settings'], 'Pinned separator settings mismatch'
    environment = dict(settings=SETTINGS, checkpoints=engine.checkpoints,
        packages={p: importlib.metadata.version(p) for p in
            ['demucs', 'torch', 'torchaudio', 'soundfile', 'numpy']},
        gpu=torch.cuda.get_device_name(0), gpu_count=torch.cuda.device_count(),
        active_gpus=1, inherited_rule_sha256=spec['rule_sha256'])
    (out/'environment.json').write_text(json.dumps(environment, indent=2)+'\n')
    index = {}
    for p in Path('/kaggle/input').rglob('*.wav'):
        index.setdefault(p.name, []).append(p)
    rows = []
    with (out/'RUN_REGISTRY.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS); writer.writeheader()
        for item in spec['sources']:
            start = time.perf_counter()
            candidates = [p for p in index.get(Path(item['file']).name, [])
                if (not item.get('path_suffix') or p.as_posix().endswith('/'+item['path_suffix']))
                if p.stat().st_size == item['bytes'] and sha(p) == item['sha256']]
            assert candidates, 'Missing pinned clean: '+item['source_id']
            info = engine.separate(candidates[0], item['sha256'])
            seconds = time.perf_counter()-start
            info.update(source_id=item['source_id'], clean_ref=item['ref'],
                split=spec['split'], seconds=seconds)
            info['stems_file'] = str(Path(info['stems_file']).relative_to(out))
            rows.append(info)
            with (out/'per_source.jsonl').open('a') as log:
                log.write(json.dumps(info)+'\n')
            row = {key: '' for key in FIELDS}
            row.update(run_id=uuid.uuid4().hex, date_utc=datetime.now(timezone.utc).isoformat(),
                job=spec['job'], account=spec['account'], code_commit=spec['code_commit'],
                engine_mode='HTDEMUCS', flag_persistent=1, flag_2gpu=0, split=spec['split'],
                n_items=1, item_list_sha256=hashlib.sha256((item['source_id']+'\n').encode()).hexdigest(),
                seed=20261113, precision_transformer='float32', input_gain_mode='mono_mean_std',
                other_params_json=json.dumps(dict(operation='stem_analysis', settings=SETTINGS,
                    source_id=item['source_id'], waveform_sha256=item['sha256'])),
                outputs_ref=spec['kernel_ref']+'/v25-vocals/'+info['stems_file'],
                metrics_ref=spec['kernel_ref']+'/v25-vocals/vocal_labels.csv',
                wall_s=seconds, s_per_item=seconds, gpu_h=seconds/3600, backfilled=0)
            writer.writerow(row); stream.flush()
            print('VOCAL_DONE', item['source_id'], info['vocal_class'], len(rows), flush=True)
    fields = ['source_id', 'split', 'rel_db', 'active_frac', 'vocal_class', 'clean_sha256',
        'clean_ref', 'stems_file', 'stems_sha256', 'stems_bytes', 'seconds']
    with (out/'vocal_labels.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction='ignore')
        writer.writeheader(); writer.writerows(rows)
    wall = time.perf_counter()-started
    result = dict(status='COMPLETE_VOCAL_LABELS', n_sources=len(rows),
        distribution={label: sum(r['vocal_class']==label for r in rows)
            for label in ['vocal', 'no_vocal', 'ambiguous']},
        wall_s=wall, gpu_h=wall*torch.cuda.device_count()/3600,
        active_gpu_h=wall/3600, numeric_tests=4, split=spec['split'],
        labels_sha256=sha(out/'vocal_labels.csv'))
    (out/'result.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result), flush=True)
