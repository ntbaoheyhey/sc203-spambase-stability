"""Forty-source validation of frozen DSP ears and an independent quality family."""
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
    from artifact_features import pitch_profile, pitch_compare, basic_compare
    from detectors import comb_features
    from injections import inject, world_variants
    from ear_transport import HeadroomVisqol, pcm16_control, transport_fixtures
    from ear_validation import validate_ear, CONTROLS
    from runlog import append_run, FIELDS
    start = time.perf_counter()
    out = Path('ear-pair'); out.mkdir()
    for name, digest in spec['source_hashes'].items():
        assert sha(name) == digest
    fixture = transport_fixtures()
    (out/'transport-fixtures.json').write_text(json.dumps(fixture, indent=2)+'\n')
    roots = [p for p in Path('/kaggle/input').rglob('t5-assets/result.json') if sha(p) == spec['assets_sha256']]
    assert len(roots) == 1
    source = json.loads(roots[0].read_text())
    assert source['n_sources'] == 40 and source['cohort_sha256'] == spec['cohort_sha256']
    items = [r for r in source['rows'] if r['source_id'] in spec['source_ids']]
    assert len(items) == len(spec['source_ids']) and 0<len(items)<=40
    code = spec['code']
    assert code in [f'E{i}' for i in range(1, 10)]+['E2m']
    quality = HeadroomVisqol(spec['visqol'], out)
    muter=None
    if code=='E2m':
        from muted_stems import MutedEar
        muter=MutedEar(spec['demucs_checkpoints'],out)
    cfg = SimpleNamespace(mode='EAR_PAIR_GPU_E2M_V1' if code=='E2m' else 'EAR_PAIR_CPU_V2', persistent=True, two_gpu=False,
        vae_fp16=False, amp=False, skip_redundant=True, steps=0, solver='none', guidance=1.,
        seed=20261115, vae_mode='none', prompt_mode='none', input_gain='none', clamp=False, stitch='none')
    records, timings = [], []
    reused, completed = {}, set()
    if spec.get('resume'):
        from ear_pair_resume import key as measurement_key,load_resume,retained_matches
        records,reused,completed,timings=load_resume(spec,out)
    reference_profiles = {}

    def write(name, row):
        with (out/name).open('a') as stream:
            stream.write(json.dumps(row, allow_nan=False)+'\n')

    def measure(candidate, reference, order):
        n = min(len(candidate), len(reference))
        a, b = candidate[:n], reference[:n]
        if code == 'E1':
            # Separate caches for the two independent presentation passes.
            # Candidate analysis is always recomputed, including self/repeats.
            key = (order, hashlib.sha256(np.ascontiguousarray(b).tobytes()).hexdigest())
            if key not in reference_profiles:
                reference_profiles[key] = pitch_profile(b)
            dsp = pitch_compare(pitch_profile(a), reference_profiles[key])
        elif code == 'E2m':
            dsp=muter.compare(a,b,order)
        elif code == 'E9':
            value = comb_features(a, b)
            dsp = dict(available=bool(value['valid_windows']), score=value['summary']['target_excess'],
                       valid_windows=value['valid_windows'])
        else:
            dsp = basic_compare(a, b, codes=[code])[code]
        q = quality.compare(a, b)
        d = dsp.get('score') if dsp.get('available') else None
        if d is not None and not np.isfinite(d):
            d = None
        return dict(dsp=d, quality=q['score']), dict(dsp=dsp, quality=q)

    def pair(sid, substrate, case, candidate, reference, injection_code=None, level=None, transport=None):
        key = f'{sid}:{substrate}:{case}:{injection_code}:{level}'
        orders = [(candidate, reference, 'A'), (reference, candidate, 'B')]
        if int(hashlib.sha256(('20261115:pair-v2:'+key).encode()).hexdigest(), 16) % 2:
            orders.reverse()
        for swapped, (a, b, slot) in enumerate(orders):
            began = time.perf_counter()
            if reused:
                identity=dict(source_id=sid,substrate=substrate,case=case,injection_code=injection_code,
                              level=level,view='whole',swapped=bool(swapped))
                old=reused.get(measurement_key(identity))
                if old is not None:
                    retained_matches(old,slot,min(len(a),len(b)),transport)
                    continue
            scores, features = measure(a, b, swapped) if slot == 'A' else measure(b, a, swapped)
            row = dict(source_id=sid, substrate=substrate, case=case, injection_code=injection_code,
                level=level, view='whole', swapped=bool(swapped), candidate_slot=slot,
                scores=scores, features=features, transport=transport, common_frames=min(len(a), len(b)),
                wall_s=time.perf_counter()-began)
            records.append(row); write('records.jsonl', row)
            append_run(out/'RUN_REGISTRY.csv', spec, cfg,
                dict(id=key+':'+str(swapped), source_id=sid, official_split='train'), row['wall_s'],
                dict(operation='two_family_ear_validation', code=code, case=case, injection=injection_code,
                    level=level, substrate=substrate, swapped=bool(swapped), ears=['primary_DSP', 'ViSQOL_shared_headroom'],
                    cohort_sha256=spec['cohort_sha256'], protocol_sha256=spec['protocol_sha256']))

    append_run(out/'RUN_REGISTRY.csv', spec, cfg,
        dict(id='transport-fixtures', source_id='fixtures', official_split='synthetic'), time.perf_counter()-start,
        dict(operation='transport_known_answer_fixtures', tests=fixture['tests']))
    for item in items:
        if item['source_id'] in completed:continue
        reference_profiles.clear()
        began = time.perf_counter(); sid = item['source_id']; waves = {}
        for substrate in ['C', 'Cv']:
            path = roots[0].parent/item[substrate+'_file']
            assert sha(path) == item[substrate+'_sha256']
            wave, sr = sf.read(path, dtype='float64', always_2d=True)
            assert sr == 44100 and wave.shape == (1323000, 2) and np.isfinite(wave).all()
            if code in ['E1', 'E2']:
                p = roots[0].parent/item[substrate+'_stems_file']
                assert sha(p) == item[substrate+'_stems_sha256']
                with np.load(p, allow_pickle=False) as stems:
                    wave = stems['vocals' if code == 'E1' else 'drums'].T.astype(np.float64)
            waves[substrate] = wave[:1320960]
        if muter is not None:muter.begin_source(waves['C'])
        for substrate in ['C', 'Cv']:
            base, clean = waves[substrate], waves['C']
            pair(sid, substrate, 'identical', base, base)
            if substrate == 'Cv':
                pair(sid, substrate, 'baseline', base, clean)
            pcm, detail = pcm16_control(base)
            controls = [('gain_plus0.5', base*10**(.5/20)), ('gain_minus0.5', base*10**(-.5/20)),
                ('shift_plus1', np.pad(base, ((1,0),(0,0)))[:-1]), ('shift_minus1', base[1:]), ('PCM16', pcm)]
            for name, wave in controls:
                pair(sid, substrate, name, wave, base, transport=detail if name == 'PCM16' else None)
            if code == 'E1':
                sham, variants, world = world_variants(base)
                write('world.jsonl', dict(source_id=sid, substrate=substrate, **world))
                pair(sid, substrate, 'sham', sham, clean, injection_code=code)
                if not variants:
                    write('missing.jsonl', dict(source_id=sid, substrate=substrate, code=code, reason='WORLD_voicing_coverage'))
            elif code=='E2m':
                variants=[muter.inject(base,level) for level in range(3)] if muter.target is not None else []
                if not variants:
                    write('missing.jsonl',dict(source_id=sid,substrate=substrate,code=code,reason='no_active_nonvocal_C_stem'))
            else:
                variants = [inject(base, code, level, seed=20261115+int(sid)%100000) for level in range(3)]
            for level, wave in enumerate(variants):
                pair(sid, substrate, 'injected', wave, clean, injection_code=code, level=level)
            for other in [f'E{i}' for i in range(2, 10) if f'E{i}' != code]:
                wave = inject(base, other, 1, seed=20261115+int(sid)%100000)
                pair(sid, substrate, 'cross_artifact', wave, clean, injection_code=other, level=1)
        timings.append(dict(source_id=sid, wall_s=time.perf_counter()-began))
        (out/'checkpoint.json').write_text(json.dumps(dict(completed_sources=[r['source_id'] for r in timings],
            n_records=len(records), code=code, wall_s=time.perf_counter()-start), indent=2)+'\n')
        print('EAR_SOURCE', code, sid, len(timings), len(items), flush=True)
    if spec.get('resume'):
        assert len({measurement_key(r) for r in records})==len(records)
        current={measurement_key(r):r for r in records}
        assert all(current[k]==row for k,row in reused.items())
    ears = {}
    for ear, key in [('primary_DSP', 'dsp'), ('ViSQOL_shared_headroom', 'quality')]:
        v = validate_ear(records, {code:key}, ear, expected_sources=40, phase=spec.get('phase','validation'))
        threshold = v['calibration'][code]['threshold']
        confusion = []
        for substrate in ['C', 'Cv']:
            for other in [f'E{i}' for i in range(2, 10) if f'E{i}' != code]:
                selected = [r['scores'][key] for r in records if not r['swapped'] and r['case']=='cross_artifact'
                    and r['substrate']==substrate and r['injection_code']==other and r['scores'][key] is not None]
                confusion.append(dict(substrate=substrate, injection=other, level=1, n_valid=len(selected),
                    firing_rate=float(np.mean(np.array(selected)>threshold)) if selected and threshold is not None else None))
        v['cross_artifact_confusion'] = confusion
        ears[ear] = v
    (out/'validation.json').write_text(json.dumps(ears, indent=2, allow_nan=False)+'\n')
    with (out/'RUN_REGISTRY.csv').open() as stream:
        registry = list(csv.DictReader(stream))
    for row in registry:
        row['gpu_h'] = str(2*float(row['wall_s'])/3600) if code=='E2m' else '0'
        row['metrics_ref'] = spec['kernel_ref']+'/ear-pair/validation.json'
    with (out/'RUN_REGISTRY.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS); writer.writeheader(); writer.writerows(registry)
    passed = [name for name, v in ears.items() if code in v['accepted_codes']]
    result = dict(status='COMPLETE_EAR_PAIR_'+spec.get('phase','validation').upper(), code=code, n_sources=len(items), n_pairs=len(records),
        synthetic_gate_pass=passed, pair_eligible=(len(passed)==2 and code!='E7'), adopted_for_W2=False,
        domain='vocal_stem' if code=='E1' else 'drums_stem' if code=='E2' else 'mixture',
        source_timing=timings, wall_s=time.perf_counter()-start, gpu_h=2*(time.perf_counter()-start)/3600 if code=='E2m' else 0,
        cohort_sha256=spec['cohort_sha256'], protocol_sha256=spec['protocol_sha256'],
        cohort_kind=spec.get('cohort_kind','vocal'),
        records_sha256=sha(out/'records.jsonl'), validation_sha256=sha(out/'validation.json'),
        retained_pairs=len(reused),new_pairs=len(records)-len(reused),resume_origin=spec.get('resume',{}).get('origin_job'),
        resume_coverage_complete=(len(records)==280 and len(records)-len(reused)==167) if spec.get('resume') else None,
        official_split='train', fresh_test_accessed=False, training_steps=0,
        precision_policy=spec.get('precision_policy', 'CPU pinned evaluator'),
        limitations=['no human listening', 'calibration domain: '+spec.get('cohort_kind','vocal')+'; other domains require separate validation',
            'known injection stems; separator behavior on generated audio remains a coverage limitation',
            'quality-model sensitivity is not artifact specificity', 'E7 cannot pair with mono ViSQOL'])
    (out/'result.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='source_timing'}), flush=True)
