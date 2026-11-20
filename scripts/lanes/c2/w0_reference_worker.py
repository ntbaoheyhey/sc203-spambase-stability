"""Measure the PCM difference at the E3 decoder's off setting on DEV_FIT32."""
from collections import defaultdict
import json
from pathlib import Path
import time


def pcm_difference(a, b):
    import numpy as np
    delta = np.subtract(a, b, dtype=np.float64)
    absolute = np.abs(delta)
    return dict(rms=float(np.sqrt(np.mean(np.square(delta)))),
                max_abs=float(absolute.max()), outside_one_lsb=int((absolute > 1 / 32768).sum()))


def summarize_differences(rows):
    import numpy as np
    grouped = defaultdict(list)
    for row in rows:
        grouped[row['source_id']].append(row)
    draws = np.random.default_rng(20261120).integers(len(grouped), size=(10000, len(grouped)))
    result = {}
    for comparison in rows[0]['differences']:
        per_source = np.array([np.mean([r['differences'][comparison]['rms'] for r in group])
                               for _, group in sorted(grouped.items())])
        means = per_source[draws].mean(axis=1)
        values = [r['differences'][comparison] for r in rows]
        worst = max(rows, key=lambda r: r['differences'][comparison]['max_abs'])
        result[comparison] = dict(mean_clip_rms=float(per_source.mean()),
            ci95=np.quantile(means, [0.025, 0.975]).tolist(),
            max_abs=worst['differences'][comparison]['max_abs'], max_abs_row=worst['row_id'],
            identical_pairs=sum(v['max_abs'] == 0 for v in values),
            pairs_above_one_lsb=sum(v['outside_one_lsb'] > 0 for v in values),
            samples_above_one_lsb=sum(v['outside_one_lsb'] for v in values))
    return dict(n_sources=len(grouped), n_pairs=len(rows), comparisons=result)


def read_native(path, subtype):
    import numpy as np
    import soundfile as sf
    with sf.SoundFile(path) as stream:
        if (stream.channels, stream.samplerate, len(stream), stream.subtype) != (2, 44100, 1323000, subtype):
            raise ValueError('Unexpected WAV geometry or export for ' + path.name)
        wave = stream.read(1320960, dtype='float32', always_2d=True)
    if wave.shape != (1320960, 2) or not np.isfinite(wave).all():
        raise ValueError('Invalid PCM on common score support')
    return wave


def main_w0_reference(spec, files):
    started = time.monotonic()
    working = Path.cwd()
    inputs, out = working.parent / 'input', working / 'w0-reference'
    if working.name != 'working' or working.parent.name != 'kaggle' or not inputs.is_dir():
        raise RuntimeError('The waveform comparison runs in the Kaggle working directory')
    out.mkdir()
    try:
        renders = [p.parent.parent for p in inputs.glob('**/iad-render-runtime/result.json')
                   if json.loads(p.read_text()).get('checkpoint_sha256') == spec['checkpoint_sha256']]
        if not renders:
            raise ValueError('Expected the released IAD-S render containing the common off output')
        records = {}
        for release in inputs.glob('**/c3-v33-latents/result.json'):
            for path in release.parent.glob('items/*/record.json'):
                if path.parent.name in records:
                    raise ValueError('Overlapping reference releases')
                records[path.parent.name] = path
        rows = []
        for item in spec['items']:
            key = item['row_id']
            record = records[key]
            meta = json.loads(record.read_text())
            pins = {f['name']: f['sha256'] for f in meta['files']}
            if (meta['split'] != 'DEV_FIT' or meta['row_id'] != key
                    or str(meta['source_id']) != item['source_id']
                    or pins['S_FLOAT.wav'] != item['s_float_sha256']):
                raise ValueError('Reference and IAD-S conditioning differ for ' + key)
            off_paths = [root / item['off_path'] for root in renders if (root / item['off_path']).is_file()]
            if len(off_paths) != 1:
                raise ValueError('Expected one released off output for ' + key)
            off = read_native(off_paths[0], 'FLOAT')
            internal = read_native(record.parent / 'S_FLOAT.wav', 'FLOAT')
            author = read_native(record.parent / 'S.wav', 'PCM_16')
            rows.append(dict(row_id=key, source_id=item['source_id'], focus=item['focus'],
                differences=dict(off_vs_float=pcm_difference(off, internal),
                                 off_vs_pcm16=pcm_difference(off, author),
                                 float_vs_pcm16=pcm_difference(internal, author))))
        panels = dict(DEV_FIT32=summarize_differences(rows),
                      FOCUS=summarize_differences([r for r in rows if r['focus']]))
        if [(p['n_sources'], p['n_pairs']) for p in panels.values()] != [(32, 224), (28, 140)]:
            raise ValueError('Incomplete DEV_FIT32 or FOCUS coverage')
        result = dict(status='COMPLETE_W0_REFERENCE', n_sources=32, n_pairs=224, n_rows=len(rows),
                      support=[0, 1320960], channels=2, pcm16_lsb=1/32768, panels=panels, rows=rows,
                      quality_metrics_computed=0, wall_s=time.monotonic()-started)
    except Exception as exc:
        (out/'result.json').write_text(json.dumps(dict(status='ERROR', error=str(exc),
                                      wall_s=time.monotonic()-started), indent=2)+'\n')
        raise
    (out/'result.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(panels), flush=True)
