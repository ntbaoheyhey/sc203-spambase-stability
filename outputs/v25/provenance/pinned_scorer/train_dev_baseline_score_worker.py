"""Fixed M1/B1-0 on the precommitted train-dev support; no model selection."""
import collections
import json
from pathlib import Path
import time

BRANCHES = ('input', 'vae', 'sonicmaster', 'M1', 'B1-0')
FIXED_M1 = dict(steps=40, loudness_weight=0.1, envelope_weight=0.1)


def validate_generated(rows, result, manifest_sha256):
    assert result['status'] == 'COMPLETE_FIXED_BASELINE_GENERATION'
    assert result['manifest_sha256'] == manifest_sha256
    assert result['metric_calls'] == result['training_steps'] == 0
    assert result['official_split'] == 'train' and result['fresh_test_accessed'] is False
    expected = {r['id']: r for r in rows}
    assert len(expected) == len(rows) and all(r['role'] == 'fgd-dev' and r['official_split'] == 'train' for r in rows)
    assert all(n == 7 for n in collections.Counter(r['source_id'] for r in rows).values())
    actual = {r['id']: r for r in result['rows']}
    assert len(actual) == len(result['rows']) == result['samples']
    assert len({r['source_id'] for r in result['rows']}) == result['sources']
    assert set(expected) <= set(actual)
    for sid, metadata in expected.items():
        record = actual[sid]
        assert record['source_id'] == metadata['source_id'] and record['role'] == 'fgd-dev'
        assert record['official_split'] == 'train' and record['manifest_sha256'] == manifest_sha256
        assert record['metric_calls'] == record['training_steps'] == 0
        assert record['input_result_sha256'] == result['input_result_sha256']
        assert {'V.wav', 'S.wav', 'EX.npy', 'EX-float32.npy', 'Zhat.npy', 'Zhat-float32.npy'} <= set(record['hashes'])
    return {sid: actual[sid] for sid in expected}


def render_baselines(x, v, s, labels, config, fit_fn, transfer_fn):
    """Clean is deliberately absent from this fit/render interface."""
    assert config == FIXED_M1
    m1, fit = fit_fn(x, v, s, labels, **config)
    b1, transfer = transfer_fn(x, v, s, 'B1-0')
    return {'M1': m1, 'B1-0': b1}, {'M1': fit, 'B1-0': transfer}


def main(spec):
    import numpy as np
    import soundfile as sf
    from metric_runtime import Metrics, FRAMES, sha, write
    from dev_worker import imported_cache
    from ablation_metrics import Extras, all_metrics, import_extra
    from audit_metric_cache import snapshot, closeout
    from m1 import fit_apply
    from b1_transfer import transfer
    from fgd_baseline_generate_worker import validate_support
    from sonic_panel.fgd_contracts import decoded_audio_digest

    start = time.monotonic()
    assert spec['m1_config'] == FIXED_M1 and spec['descriptive_only'] is True
    assert spec['selection'] is False and spec['training'] is False and spec['fresh_test'] is False
    assert {name: sha(name) for name in spec['source_hashes']} == spec['source_hashes']
    assert sha('fgd-dev.json') == spec['manifest_sha256']
    manifest = json.loads(Path('fgd-dev.json').read_text())
    assert manifest['role'] == 'fgd-dev' and manifest['sources'] == 64
    expected = {r['id']: r for r in manifest['rows']}
    rows = spec['rows']
    assert all(expected[r['id']] == r for r in rows)
    assert len({r['id'] for r in rows}) == len(rows)
    grouped = collections.defaultdict(list)
    for row in rows:
        grouped[row['source_id']].append(row)
    assert grouped and all(len(v) == 7 for v in grouped.values())
    assert spec['prior_research_metric_owners'] == [], 'No prior owner may be omitted from cache inheritance'

    def locate(pattern, wanted):
        candidates = [p for p in Path('/kaggle/input').rglob(pattern) if sha(p) == wanted]
        assert len(candidates) == 1, 'Expected one exact mounted original result'
        p = candidates[0]
        return p, json.loads(p.read_text())

    audio = {}
    for pin in spec['audio_results']:
        path, summary = locate('fgd-audio/result.json', pin['sha256'])
        ids = {r['id'] for r in summary['rows']}
        subset = [r for r in rows if r['id'] in ids]
        assert subset
        checked = validate_support(subset, summary, spec['manifest_sha256'], spec['lfs_sha256'])
        for sid, record in checked.items():
            assert sid not in audio, 'Duplicate audio owner'
            folder = path.parent/sid
            assert json.loads((folder/'receipt.json').read_text()) == record
            assert record['revision'] == spec['dataset_revision']
            for branch in ['X', 'C']:
                item = record['hashes'][branch]
                assert sha(folder/(branch+'.flac')) == item['original_flac_sha256']
                assert sha(folder/(branch+'-pcm16.wav')) == item['pcm16_wav_sha256']
                first = path.parent.parent/item['first_seen_receipt']['path']
                assert sha(first) == item['first_seen_receipt']['sha256']
                wave, rate = sf.read(folder/(branch+'.flac'), dtype='float32', always_2d=True)
                assert decoded_audio_digest(wave, rate) == item['decoded'] == json.loads(first.read_text())['decoded']
            audio[sid] = (folder, record, pin['sha256'])
    generated = {}
    for pin in spec['generated_results']:
        path, summary = locate('fgd-baseline-generated/result.json', pin['sha256'])
        ids = {r['id'] for r in summary['rows']}
        subset = [r for r in rows if r['id'] in ids]
        assert subset
        for sid, record in validate_generated(subset, summary, spec['manifest_sha256']).items():
            assert sid not in generated, 'Duplicate generation owner'
            folder = path.parent/sid
            assert json.loads((folder/'receipt.json').read_text()) == record
            assert record['input_result_sha256'] == audio[sid][2]
            for name, digest in record['hashes'].items():
                assert sha(folder/name) == digest
            for branch in ['X', 'C']:
                assert record[branch+'_pcm16_sha256'] == audio[sid][1]['hashes'][branch]['pcm16_wav_sha256']
            clean_pin = record['clean_receipt']
            clean_path = path.parent.parent/clean_pin['path']
            assert sha(clean_path) == clean_pin['sha256']
            clean = json.loads(clean_path.read_text())
            assert clean['source_id'] == record['source_id'] and clean['C_pcm16_sha256'] == record['C_pcm16_sha256']
            for name, digest in clean['hashes'].items():
                assert sha(clean_path.parent/name) == digest
            generated[sid] = (folder, record, clean_path.parent)
    assert set(audio) == set(generated) == {r['id'] for r in rows}
    out = Path('fgd-baseline-scored')
    out.mkdir(exist_ok=False)
    imported = imported_cache()
    extra_imported = import_extra()
    prior_seals = snapshot()
    engine = Metrics(spec)
    extra = Extras(engine, spec)
    write(out/'run-lock.json', dict(manifest_sha256=spec['manifest_sha256'], metric_binding=engine.binding,
        visqol=spec['visqol'], m1_config=spec['m1_config'], official_split='train', role='fgd-dev',
        selection=False, training=False, descriptive_only=True, source_hashes=spec['source_hashes'],
        audio_results=spec['audio_results'], generated_results=spec['generated_results']))
    records, clean_records = [], []
    for source, selected in sorted(grouped.items()):
        assert not Path('STOP').exists()
        selected.sort(key=lambda r: r['id'])
        source_dir = out/source
        source_dir.mkdir()
        clean_hashes = {audio[r['id']][1]['hashes']['C']['pcm16_wav_sha256'] for r in selected}
        assert len(clean_hashes) == 1
        first = selected[0]['id']
        c, sr = sf.read(audio[first][0]/'C-pcm16.wav', dtype='float64', always_2d=True)
        assert sr == 44100 and c.shape == (1323000, 2)
        ref = source_dir/'C.wav'
        sf.write(ref, c[:FRAMES], 44100, subtype='PCM_16')
        cv = generated[first][2]/'Cv.wav'
        clean_record = dict(source_id=source, official_split='train', scores={
            'clean': all_metrics(engine, extra, ref, ref, []),
            'Cv': all_metrics(engine, extra, cv, ref, [])}, audio_hashes={'clean': sha(ref), 'Cv': sha(cv)})
        write(source_dir/'result.json', clean_record)
        clean_records.append(clean_record)
        for row in selected:
            sid = row['id']
            folder = out/sid
            folder.mkdir()
            waves = {}
            for name, path in [('input', audio[sid][0]/'X-pcm16.wav'), ('vae', generated[sid][0]/'V.wav'), ('sonicmaster', generated[sid][0]/'S.wav')]:
                wave, rate = sf.read(path, dtype='float64', always_2d=True)
                assert rate == 44100 and wave.ndim == 2 and wave.shape[1] == 2 and len(wave) >= FRAMES
                assert np.isfinite(wave).all()
                waves[name] = wave[:FRAMES]
            write(folder/'render-intent.json', dict(sample_id=sid, source_id=source, m1_config=FIXED_M1,
                input_receipt_sha256=sha(audio[sid][0]/'receipt.json'), generated_receipt_sha256=sha(generated[sid][0]/'receipt.json'), clean_used_for_fit=False))
            rendered, fits = render_baselines(waves['input'], waves['vae'], waves['sonicmaster'], row['specifics'], spec['m1_config'], fit_apply, transfer)
            waves.update(rendered)
            paths = {}
            for branch in BRANCHES:
                paths[branch] = folder/(branch+'.wav')
                assert waves[branch].shape == (FRAMES, 2) and np.isfinite(waves[branch]).all()
                sf.write(paths[branch], np.clip(waves[branch], -1, 1), 44100, subtype='PCM_16')
            scores = {branch: all_metrics(engine, extra, paths[branch], ref, row['specifics']) for branch in BRANCHES}
            record = dict(sample_id=sid, source_id=source, role='fgd-dev', official_split='train', attributes=row['specifics'],
                scores=scores, fits=fits, audio_hashes={b: sha(p) for b,p in paths.items()}, clean_sha256=sha(ref),
                manifest_sha256=spec['manifest_sha256'], selection=False, clean_used_for_fit=False)
            write(folder/'result.json', record)
            records.append(record)
            print(json.dumps(dict(completed=len(records), expected=len(rows), phase='FIXED_TRAIN_DEV_BASELINES')), flush=True)
    audit = closeout(prior_seals)
    write(out/'metric-audit.json', audit)
    write(out/'result.json', dict(status='COMPLETE_FIXED_TRAIN_DEV_BASELINES', rows=records, clean_rows=clean_records,
        sources=len(grouped), samples=len(records), manifest_sha256=spec['manifest_sha256'], metric_audit_sha256=sha(out/'metric-audit.json'),
        imported_metric_results=imported, imported_extra_results=extra_imported, official_split='train', role='fgd-dev',
        selection=False, descriptive_only=True, training=False, fresh_test_accessed=False, wall_s=time.monotonic()-start))
