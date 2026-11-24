"""Independent C1-161 readback from FLOAT stems and the recorded vocal on Kaggle CPU."""
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

from ext_codec_effects_v35 import DRAWS, FRAMES, RATE, SEED, THRESHOLD, source_root, write_json, write_table

MODELS = {'htdemucs': 'HTDemucs', 'scnet_small': 'SCNet-small', 'melband_kj': 'Mel-Band RoFormer'}
TOL = 2e-12


def independent_distance(left, right):
    """Reduce stereo dot products in blocks, separately from the frozen v29 implementation."""
    import numpy as np
    if left.shape != right.shape or left.ndim != 2 or left.shape[1] != 2:
        raise ValueError('Waveform support differs')
    moment_left, moment_right, squared_error = [], [], []
    for start in range(0, len(left), 65536):
        a = np.asarray(left[start:start + 65536], dtype=np.float64).ravel()
        b = np.asarray(right[start:start + 65536], dtype=np.float64).ravel()
        diff = a - b
        moment_left.append(float(a @ a))
        moment_right.append(float(b @ b))
        squared_error.append(float(diff @ diff))
    ea = math.fsum(moment_left) / left.size
    eb = math.fsum(moment_right) / left.size
    if max(ea, eb) < THRESHOLD:
        return None
    return math.sqrt((math.fsum(squared_error) / left.size) / ((ea + eb) / 2 + 1e-12))


def nullable(value):
    return None if value in (None, '') else float(value)


def agrees(measured, reference):
    if measured is None or reference is None:
        return measured is reference
    return math.isfinite(measured) and math.isfinite(reference) and abs(measured - reference) <= TOL


def k4_interval(group_values):
    """Resample whole sorted groups. A group contains one song or all songs of an artist."""
    import numpy as np
    if not group_values:
        return (None, None, None)
    means = [math.fsum(group_values[k]) / len(group_values[k]) for k in sorted(group_values)]
    values = np.asarray(means)
    rng = np.random.default_rng(SEED)
    draws = []
    for start in range(0, DRAWS, 200):
        selections = rng.choice(len(means), size=(min(200, DRAWS - start), len(means)), replace=True)
        draws.extend(values[selections].sum(axis=1) / len(means))
    ci = np.percentile(draws, [2.5, 97.5])
    return math.fsum(means) / len(means), float(ci[0]), float(ci[1])


def read_table(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


def checked_table(path, keys, expected):
    rows = read_table(path)
    table = {tuple(r[k] for k in keys): r for r in rows}
    if len(rows) != len(table) or set(table) != expected:
        raise ValueError('Keys or coverage differ in ' + path.name)
    return table


def read_stem(folder, key, expected_sha):
    import numpy as np
    import soundfile as sf
    from localisation_metric_helpers import sha
    path = folder / (key + '.wav')
    if sha(path) != expected_sha:
        raise ValueError('Vocal estimate no longer matches its original output')
    info = sf.info(path)
    samples, rate = sf.read(path, dtype='float64', always_2d=True)
    if rate != RATE or info.subtype != 'FLOAT' or samples.shape != (FRAMES, 2) or not np.isfinite(samples).all():
        raise ValueError('Expected finite stereo FLOAT vocal estimate on the scored support')
    return samples


def confirmed_row(source, model, original, energy, folder, published, recipe):
    keys = ('d_clean_original', 'd_codec_original', 'delta_after_minus_before', 'd_codec_clean')
    note = ''
    if (folder / 'pair.json').is_file():
        pair = json.loads((folder / 'pair.json').read_text())
        if (pair['recipe'], pair['model'], pair['source_id'], pair['vocal_sha256']) != (
                recipe, model, source['source_id'], source['vocal_sha256']):
            raise ValueError('Private estimates belong to a different source or recipe')
        first, second = [read_stem(folder, k, pair['stem_sha256'][k]) for k in ('C', 'Cv')]
        before = independent_distance(first, original)
        after = independent_distance(second, original)
        movement = independent_distance(second, first)
        delta = after - before if after is not None and before is not None else None
        measured = True
        if movement is None:
            note = 'V29_BOTH_SEPARATED_STEMS_BELOW_THRESHOLD'
    else:
        before = after = movement = delta = None
        measured = False
    values = [before, after, delta, movement]
    eligible = energy >= THRESHOLD and delta is not None
    expected = [nullable(published[k]) for k in keys]
    diffs = [abs(x - y) for x, y in zip(values, expected) if x is not None and y is not None]
    passed = (all(agrees(a, b) for a, b in zip(values, expected))
              and all(published[k] == source[k] for k in ('source_id', 'track', 'credited_artist', 'upstream_stem_note'))
              and math.isclose(float(published['mean_v_squared']), energy, rel_tol=1e-13, abs_tol=0)
              and ('V_BELOW_THRESHOLD' in published['reason']) == (energy < THRESHOLD)
              and published['active'] == str(energy >= THRESHOLD)
              and published['measured'] == str(measured) and published['eligible'] == str(eligible)
              and bool(published['reason']) == (not eligible))
    row = {k: source[k] for k in ('source_id', 'credited_artist', 'track', 'upstream_stem_note')}
    return dict(row, model=model, mean_v_squared=energy, active=energy >= THRESHOLD, measured=measured,
                **dict(zip(keys, values)), eligible=eligible, reason=published['reason'], movement_reason=note,
                max_abs_difference=max(diffs, default=0.), match=passed)


def verified_effects(rows, published):
    results = []
    for model in MODELS:
        panel = [r for r in rows if r['model'] == model]
        pairs = [r for r in panel if r['eligible']]
        songs, artists = defaultdict(list), defaultdict(list)
        for row in pairs:
            songs[row['source_id']].append(row['delta_after_minus_before'])
            artists[row['credited_artist']].append(row['delta_after_minus_before'])
        song_values = k4_interval(songs)
        for key, values in [('song', song_values), ('artist', k4_interval(artists))]:
            base = published[model, key]
            names = ('mean_delta', 'ci95_low', 'ci95_high', 'difference_from_song_mean')
            change = values[0] - song_values[0] if pairs else None
            estimates = [*values, change]
            counts = dict(n_requested=len(panel), n_active=sum(r['active'] for r in panel),
                          n_measured=sum(r['measured'] for r in panel), n_paired_songs=len(pairs),
                          n_paired_artists=len(artists), draws=DRAWS, seed=SEED)
            passed = (all(int(base[k]) == v for k, v in counts.items())
                      and all(agrees(v, nullable(base[k])) for k, v in zip(names, estimates)))
            results.append(dict(model=model, weighting=key, **counts, **dict(zip(names, estimates)), match=passed))
    return results


def summary_md(rows, effects, gpu_slug, matched):
    def number(x):
        return '—' if x is None else f'{x:+.5f}'.replace('.', ',').replace('-', '−')

    primary = [r for r in effects if r['weighting'] == 'song']
    npos = sum(r['mean_delta'] is not None and r['mean_delta'] > 0 for r in primary)
    nneg = sum(r['mean_delta'] is not None and r['mean_delta'] < 0 for r in primary)
    if not matched:
        conclusion = 'Phép tính lại còn sai khác với kết quả GPU. Cần đối chiếu trước khi dùng số liệu trong Phần I.'
    elif npos == 3:
        conclusion = 'Với cả ba bộ tách, giọng tách sau vòng codec sạch của SonicMaster xa stem thu gốc hơn về trung bình.'
    elif nneg == 3:
        conclusion = 'Với cả ba bộ tách, giọng tách sau vòng codec sạch của SonicMaster gần stem thu gốc hơn về trung bình.'
    else:
        conclusion = f'Trong ba bộ tách, hiệu trung bình sau trừ trước dương ở {npos} bộ và âm ở {nneg} bộ.'
    lines = [conclusion, '', 'Mỗi hiệu lấy khoảng cách v29 tới stem giọng thu gốc sau codec trừ khoảng cách trước codec. '
             'Dấu dương nghĩa là xa stem gốc hơn. Mỗi bộ tách nhận cùng 1.320.960 khung stereo đầu ở 44,1 kHz của hai bản, tại cùng mốc thời gian và gain.', '',
             '| Bộ tách | Bài ghép / nghệ sĩ | Cân đều bài [CI95] | Cân đều nghệ sĩ [CI95] | Thay đổi do cân theo nghệ sĩ |',
             '|---|---:|---:|---:|---:|']
    for entry in primary:
        m = entry['model']
        a = next(r for r in effects if r['model'] == m and r['weighting'] == 'artist')
        def interval(r):
            return f"{number(r['mean_delta'])} [{number(r['ci95_low'])} đến {number(r['ci95_high'])}]"
        lines.append(f"| {MODELS[m]} | {entry['n_paired_songs']} / {entry['n_paired_artists']} | {interval(entry)} | {interval(a)} | {number(a['difference_from_song_mean'])} |")
    missing = sorted({r['track'] for r in rows if not r['active']})
    n_registered = len({r['source_id'] for r in rows})
    n_active = len({r['source_id'] for r in rows if r['active']})
    inactive = ' và '.join(missing)
    lines += ['', f'Trong {n_registered} đoạn đăng ký, {n_active}' +
              ' đoạn có năng lượng giọng đạt ngưỡng 10⁻¹⁰. Các đoạn dưới ngưỡng gồm ' + inactive +
              '. Stem giọng của Hop Along – Sister Cities có lẫn tiếng nhạc cụ. [Khoảng cách, độ phủ và lý do theo bài](distances_k4.csv)',
              '', 'CI95 mô tả dùng 10.000 lượt lấy lại bài ghép, seed 20261120. Phép nhạy tính trung bình trong từng tên ghi công rồi lấy lại các tên với xác suất bằng nhau, giữ cả nhóm bài. '
              'C3 tính lại khoảng cách từ các stem FLOAT đã lưu và V gốc trên Kaggle, rồi tính độc lập sáu trung bình và CI95. '
              '[Đối chiếu sáu hiệu](effects_k4.csv) · [Khoảng cách GPU](../' + gpu_slug + '/distances.csv)',
              '', 'Các đoạn thuộc phần train của MUSDB18-HQ. HTDemucs và SCNet-small có MUSDB trong dữ liệu huấn luyện được công bố. '
              'Kết quả mô tả vòng codec sạch trên panel MedleyDB này. [Ghi chú dữ liệu huấn luyện của từng bộ tách](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/19f392051bee87657b3957bb9a423aa85f899e12/docs/lanes/c1/learn/ext_original_vocal_v35.md)']
    return '\n'.join(lines) + '\n'


def verify(spec, root, stage, out):
    import numpy as np
    from localisation_metric_helpers import read
    gpu = source_root(root, spec['source'])
    report = json.loads((gpu / 'result.json').read_text())
    if (report['design'], report['recipe'], report['split'], report['stage']) != (
            spec['design'], spec['recipe'], 'EXT', 'FINISHED') or set(report['models']) != set(MODELS):
        raise ValueError('Expected the finished C1-161 source and frozen recipe')
    units = {(s['source_id'], m) for s in spec['rows'] for m in MODELS}
    distances = checked_table(gpu / 'distances.csv', ('source_id', 'model'), units)
    effects = checked_table(gpu / 'effects.csv', ('model', 'weighting'), {(m, w) for m in MODELS for w in ('song', 'artist')})
    verified = []
    for source in spec['rows']:
        sid = source['source_id']
        original = read(stage, dict(path=source['vocal_path'], sha256=source['vocal_sha256']))
        energy = float(np.mean(original * original))
        if not math.isclose(energy, spec['energies'][sid], rel_tol=1e-13, abs_tol=0):
            raise ValueError('Energy differs from the original reference coverage')
        for model in MODELS:
            row = confirmed_row(source, model, original, energy, gpu / 'stems' / sid / model,
                                distances[sid, model], spec['recipe'])
            verified.append(row)
    scores = verified_effects(verified, effects)
    matched = all(r['match'] for r in verified + scores)
    write_table(out / 'distances_k4.csv', verified)
    write_table(out / 'effects_k4.csv', scores)
    (out / 'SUMMARY.md').write_text(summary_md(verified, scores, spec['source'].split('/')[1], matched))
    write_json(out / 'result.json', dict(status='COMPLETE' if matched else 'MISMATCH', design=spec['design'],
               source=spec['source'], recipe=spec['recipe'], n_sources=len(spec['rows']), n_song_model_rows=len(verified),
               n_measured=sum(r['measured'] for r in verified), n_paired=sum(r['eligible'] for r in verified),
               n_distance_rows_match=sum(r['match'] for r in verified), n_effects_match=sum(r['match'] for r in scores),
               max_abs_distance_difference=max(r['max_abs_difference'] for r in verified), tolerance=TOL,
               stage='INDEPENDENT_READBACK', gpu_hours=0))
    if not matched:
        raise ValueError('K4 differs from one or more published measurements')
