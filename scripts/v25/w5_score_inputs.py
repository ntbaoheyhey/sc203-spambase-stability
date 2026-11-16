"""Strict W5 source blocks and frozen two-family calibration contracts."""
from collections import Counter
import hashlib
from pathlib import Path

ARMS = ('C', 'X', 'V', 'Cv', 'S')
EARS = ('primary_DSP', 'ViSQOL_shared_headroom')
CODES = ('E3', 'E4', 'E5', 'E6', 'E8', 'E9')
HELPERS = ('artifact_features.py', 'detectors.py', 'ear_transport.py', 'align.py')
COMMON_FRAMES = 1320960


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(262144), b''):
            digest.update(chunk)
    return digest.hexdigest()


def validate_entries(entries, source_ids, forbidden_sources):
    assert entries and source_ids and len(source_ids) == len(set(source_ids))
    assert not set(source_ids) & set(forbidden_sources), 'Protected TRAIN source'
    keys = [(r['cohort'], r['item_id']) for r in entries]
    assert len(keys) == len(set(keys)), 'Duplicate W5 variant'
    counts = Counter(r['source_id'] for r in entries)
    assert set(counts) == set(source_ids) and set(counts.values()) == {7}
    clean, domains, cohorts, cv = {}, {}, {}, {}
    for row in entries:
        sid = row['source_id']
        assert row['official_split'] == 'train'
        assert row['cohort'] in ('phase_r', 'fgd_dev')
        assert row['domain'] in ('vocal', 'no_vocal', 'ambiguous')
        assert cohorts.setdefault(sid, row['cohort']) == row['cohort']
        assert domains.setdefault(sid, row['domain']) == row['domain']
        assert set(row['arms']) == set(ARMS)
        for arm, pin in row['arms'].items():
            rel = Path(pin['path'])
            assert not rel.is_absolute() and '..' not in rel.parts
            assert pin['source_id'] == sid
            assert pin['frames'] == (1323000 if arm in ('C', 'X') else COMMON_FRAMES)
            assert len(pin['sha256']) == 64 and set(pin['sha256']) <= set('0123456789abcdef')
        assert clean.setdefault(sid, row['arms']['C']['sha256']) == row['arms']['C']['sha256']
        assert cv.setdefault(sid, row['arms']['Cv']['sha256']) == row['arms']['Cv']['sha256']
        assert row['clean_sha256'] == row['arms']['C']['sha256']
    return counts


def validate_calibrations(code, domains, helper_hashes):
    assert code in CODES and domains, 'Mixture pair must be validated first'
    for domain, payload in domains.items():
        assert domain in ('vocal', 'no_vocal')
        result = payload['result']
        assert result['n_sources'] == 40 and result['pair_eligible']
        assert result['code'] == code and result['cohort_kind'] == domain
        assert result['official_split'] == 'train' and not result['fresh_test_accessed']
        assert result['status'] == 'COMPLETE_EAR_PAIR_VALIDATION'
        assert payload['validation_sha256'] == result['validation_sha256']
        for name in HELPERS:
            assert helper_hashes[name] == payload['source_hashes'][name], 'Measurement drift'
        assert set(payload['ears']) == set(EARS)
        for ear in EARS:
            validation = payload['ears'][ear]
            assert validation['phase'] == 'validation' and code in validation['accepted_codes']
            calibration = validation['calibration'][code]
            assert calibration['complete'] and not calibration['provisional']
            assert calibration['fit_split'] == 'official_train_C_harmless_controls_only'
            from w2_w4_stats import ear_decision
            ear_decision(calibration['threshold'], calibration, True, True)


def resolve(pin, root):
    rel = Path(pin['path'])
    assert not rel.is_absolute() and '..' not in rel.parts
    hits = [p for p in Path(root).rglob(rel.as_posix()) if p.is_file() and sha(p) == pin['sha256']]
    assert len(hits) == 1, 'Missing, ambiguous or mismatched W5 waveform'
    return hits[0]


def read_wave(pin, root):
    import numpy as np
    import soundfile as sf
    path = resolve(pin, root)
    wave, sr = sf.read(path, dtype='float64', always_2d=True)
    assert sr == 44100 and wave.shape == (pin['frames'], 2)
    assert pin['frames'] >= COMMON_FRAMES and np.isfinite(wave).all()
    return wave[:COMMON_FRAMES]
