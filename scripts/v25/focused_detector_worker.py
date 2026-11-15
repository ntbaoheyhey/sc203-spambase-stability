"""TRAIN E9 validation / E1 feasibility with the existing v25g calibration gates."""
import csv
import hashlib
import json
from pathlib import Path
import time
from types import SimpleNamespace


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists(), 'Kaggle-only scientific execution'
    import numpy as np
    import soundfile as sf
    from artifact_features import pitch_profile, pitch_compare
    from detectors import comb_features
    from injections import inject, world_variants
    from ear_validation import validate_ear
    from runlog import append_run, FIELDS
    start = time.perf_counter()
    out = Path('focused-detector'); out.mkdir()
    for name, digest in spec['source_hashes'].items():
        assert sha(name) == digest
    assets = [p for p in Path('/kaggle/input').rglob('t5-assets/result.json')
              if sha(p) == spec['assets_sha256']]
    assert len(assets) == 1
    source = json.loads(assets[0].read_text())
    assert source['status'] == 'COMPLETE_T5_C_CV_STEMS' and source['n_sources'] == 40
    assert source['cohort_sha256'] == spec['cohort_sha256']
    selected = [r for r in source['rows'] if r['source_id'] in spec['source_ids']]
    assert len(selected) == len(set(spec['source_ids']))
    code = spec['code']; assert code in ['E1', 'E9']
    assert (code == 'E1' and spec['phase'] == 'pilot' and len(selected) == 4) or (
        code == 'E9' and spec['phase'] == 'validation' and len(selected) == 40)
    cfg = SimpleNamespace(mode='FOCUSED_DETECTOR_CPU', persistent=True, two_gpu=False,
        vae_fp16=False, amp=False, skip_redundant=True, steps=0, solver='none', guidance=1.,
        seed=20261115, vae_mode='none', prompt_mode='none', input_gain='none', clamp=False, stitch='none')
    records = []; timings = []

    def write(name, value):
        with (out / name).open('a') as f:
            f.write(json.dumps(value, allow_nan=False) + '\n')

    def measure(candidate, reference):
        n = min(len(candidate), len(reference)); candidate, reference = candidate[:n], reference[:n]
        if code == 'E1':
            return pitch_compare(pitch_profile(candidate), pitch_profile(reference))
        result = comb_features(candidate, reference)
        return dict(available=bool(result['valid_windows']), score=result['summary']['target_excess'],
                    valid_windows=result['valid_windows'], settings=result['settings'])

    def pair(sid, substrate, case, candidate, reference, level=None):
        identity = f'{sid}:{substrate}:{case}:{code}:{level}'
        candidate_first = int(hashlib.sha256(('20261115:focus:' + identity).encode()).hexdigest(), 16) % 2 == 0
        orders = [(candidate, reference, 'A'), (reference, candidate, 'B')]
        if not candidate_first:
            orders.reverse()
        for swapped, (a, b, slot) in enumerate(orders):
            began = time.perf_counter()
            # A directional reference metric knows the reference role. Recompute
            # from both presentation orders; this audits routing, not perception.
            value = measure(a, b) if slot == 'A' else measure(b, a)
            score = value.get('score') if value.get('available') else None
            assert score is None or np.isfinite(score)
            row = dict(source_id=sid, substrate=substrate, case=case,
                injection_code=code if case in ['injected', 'sham'] else None, level=level,
                view='whole', swapped=bool(swapped), candidate_slot=slot, scores={'score': score},
                features=value, common_frames=min(len(candidate), len(reference)),
                wall_s=time.perf_counter() - began)
            records.append(row); write('records.jsonl', row)
            append_run(out / 'RUN_REGISTRY.csv', spec, cfg,
                dict(id=identity + ':' + str(swapped), source_id=sid, official_split='train'), row['wall_s'],
                dict(operation='detector_validation_pair', code=code, case=case, level=level,
                     substrate=substrate, swapped=bool(swapped), phase=spec['phase'],
                     cohort_sha256=spec['cohort_sha256']))

    for item in selected:
        began = time.perf_counter(); sid = item['source_id']; waves = {}
        for substrate in ['C', 'Cv']:
            path = assets[0].parent / item[substrate + '_file']
            assert sha(path) == item[substrate + '_sha256']
            wave, sr = sf.read(path, dtype='float64', always_2d=True)
            assert sr == 44100 and wave.shape == (1323000, 2) and np.isfinite(wave).all()
            if code == 'E1':
                path = assets[0].parent / item[substrate + '_stems_file']
                assert sha(path) == item[substrate + '_stems_sha256']
                with np.load(path, allow_pickle=False) as stem:
                    wave = stem['vocals'].T.astype(np.float64)
                assert wave.shape == (1323000, 2) and np.isfinite(wave).all()
            waves[substrate] = wave[:1320960]
        for substrate in ['C', 'Cv']:
            base, clean = waves[substrate], waves['C']
            pair(sid, substrate, 'identical', base, base)
            if substrate == 'Cv':
                pair(sid, substrate, 'baseline', base, clean)
            controls = [('gain_plus0.5', base * 10 ** (.5 / 20)),
                        ('gain_minus0.5', base * 10 ** (-.5 / 20)),
                        ('shift_plus1', np.pad(base, ((1, 0), (0, 0)))[:-1]),
                        ('shift_minus1', base[1:])]
            if np.max(np.abs(base)) <= 1:
                controls.append(('PCM16', np.clip(np.floor(base * 32768), -32768, 32767) / 32768))
            else:
                write('missing.jsonl', dict(source_id=sid, substrate=substrate,
                    case='PCM16', reason='overload_not_harmless'))
            for name, candidate in controls:
                pair(sid, substrate, name, candidate, base)
            if code == 'E1':
                sham, variants, info = world_variants(base)
                write('world.jsonl', dict(source_id=sid, substrate=substrate, **info))
                pair(sid, substrate, 'sham', sham, clean)
                if not variants:
                    write('missing.jsonl', dict(source_id=sid, substrate=substrate,
                        case='injected', reason='WORLD_voicing_coverage'))
            else:
                variants = [inject(base, 'E9', level) for level in range(3)]
            for level, candidate in enumerate(variants):
                pair(sid, substrate, 'injected', candidate, clean, level)
        timings.append(dict(source_id=sid, wall_s=time.perf_counter() - began))
        print('FOCUSED_SOURCE', code, sid, len(timings), len(selected), flush=True)
    validation = validate_ear(records, {code: 'score'}, 'pYIN_microvariation' if code == 'E1' else 'cepstrum_2040',
                              expected_sources=40, phase=spec['phase'])
    assert spec['phase'] != 'pilot' or validation['accepted_codes'] == []
    (out / 'validation.json').write_text(json.dumps(validation, indent=2, allow_nan=False) + '\n')
    with (out / 'RUN_REGISTRY.csv').open() as f:
        registry = list(csv.DictReader(f))
    for row in registry:
        row['gpu_h'] = '0'; row['metrics_ref'] = spec['kernel_ref'] + '/focused-detector/validation.json'
    with (out / 'RUN_REGISTRY.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS); writer.writeheader(); writer.writerows(registry)
    result = dict(status='COMPLETE_FOCUSED_DETECTOR', code=code, phase=spec['phase'],
        n_sources=len(selected), n_pairs=len(records), wall_s=time.perf_counter() - start, gpu_h=0,
        source_timing=timings, synthetic_gate_pass=validation['accepted_codes'], adopted_ears=[],
        cohort_sha256=spec['cohort_sha256'], assets_sha256=spec['assets_sha256'],
        records_sha256=sha(out / 'records.jsonl'), validation_sha256=sha(out / 'validation.json'),
        official_split='train', fresh_test_accessed=False, training_steps=0,
        limitations=['vocal TRAIN sources only', 'E1 uses known injected vocal stems',
            'canonical order audit is routing/repeatability, not independent feature agreement',
            'synthetic pass is not adoption without independent agreement', 'no human listening'])
    (out / 'result.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')


if __name__ == '__main__':
    raise SystemExit('Use a committed Kaggle package')
