"""v14-locked identity audit for fresh listening sources, no quality scoring."""
from common import *
import numpy as np
import soundfile as sf
import librosa
from scipy.signal import correlate, correlation_lags
from threadpoolctl import threadpool_limits


def fingerprint(path, dest, ident):
    audio, sr = sf.read(path, dtype='float32', always_2d=True)
    assert sr == 44100 and audio.shape[1] == 2
    mono = audio.mean(1)
    x = librosa.resample(mono, orig_sr=sr, target_sr=11025, res_type='soxr_hq')
    zero = bool(np.var(x) == 0)
    assert not zero, 'silent listening or historical source requires review'
    x = x / np.sqrt(np.mean(x*x))
    low = librosa.resample(mono, orig_sr=sr, target_sr=4000, res_type='soxr_hq')
    cache = dest / (ident + '.npy')
    with cache.open('xb') as stream:
        np.save(stream, low, allow_pickle=False)
    return {'file': artifact(path), 'pcm_sha256': hashlib.sha256(audio.tobytes()).hexdigest(),
            'chroma': librosa.feature.chroma_stft(y=x, sr=11025, n_fft=2048, hop_length=512).mean(1).tolist(),
            'mfcc': librosa.feature.mfcc(y=x, sr=11025, n_mfcc=20, n_fft=2048, hop_length=512).mean(1).tolist(),
            'low': artifact(cache)}


def cosine(a, b):
    a, b = np.asarray(a), np.asarray(b)
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))


def compare(a, b):
    exact = a['pcm_sha256'] == b['pcm_sha256']
    chroma, mfcc = cosine(a['chroma'], b['chroma']), cosine(a['mfcc'], b['mfcc'])
    if not exact and (chroma < .995 or 1-mfcc > .01):
        return None
    x, y = [np.load(v['low']['path'], allow_pickle=False).astype(float) for v in (a, b)]
    cross = correlate(x, y, mode='full', method='fft')
    lags = correlation_lags(len(x), len(y), mode='full')
    keep = np.flatnonzero(np.abs(lags) <= 8000)
    lag = lags[keep]
    sx, sy = np.maximum(lag, 0), np.maximum(-lag, 0)
    n = np.minimum(len(x)-sx, len(y)-sy)
    cx, cy = np.r_[0, np.cumsum(x*x)], np.r_[0, np.cumsum(y*y)]
    ex, ey = cx[sx+n]-cx[sx], cy[sy+n]-cy[sy]
    valid = (n >= 80000) & (ex > 0) & (ey > 0)
    choices = np.flatnonzero(valid)
    rho = cross[keep] / np.sqrt(np.maximum(ex*ey, 1e-300))
    k = min(choices, key=lambda i: (-abs(rho[i]), abs(lag[i]), lag[i]))
    gain = cross[keep[k]]/ex[k]
    residual = float(np.linalg.norm(gain*x[sx[k]:sx[k]+n[k]]-y[sy[k]:sy[k]+n[k]])/np.sqrt(ey[k]))
    return {'left': a['source_id'], 'right': b['source_id'], 'exact': exact,
            'chroma_cosine': chroma, 'mfcc_cosine_distance': 1-mfcc, 'rho': float(rho[k]),
            'lag_samples_4000': int(lag[k]), 'gain': float(gain), 'residual': residual,
            'flag': bool(exact or (abs(rho[k]) >= .98 and residual <= .20))}


def main():
    ctx = launch('listening-identity', 'scripts/v15/listening_identity.py')
    guard = mutex('listening-preparation')
    slot = mutex('heavy-cpu-slot-1')
    limits = threadpool_limits(limits=1)
    assert read(OUT/'listening/download-parquet-repair1/result.json')['status'] == 'complete'
    selection = read(OUT/'listening/selection.json')
    dest = OUT/'listening/identity'
    cache = OUT/'local-only/listening-identity'
    dest.mkdir()
    cache.mkdir()
    previous = Path('outputs/v14_20261107T161546Z')
    known = {}
    for path in (previous/'near-duplicates').glob('*-fingerprint.json'):
        item = read(path)
        low = previous/'local-only/neardup'/(str(item['index'])+'.npy')
        if low.exists():
            known[item['file']['sha256']] = dict(item, low=artifact(low))
    historical, seen = [], set()
    for h in selection['historical_target_files']:
        stop()
        assert sha(h['path']) == h['sha256']
        if h['sha256'] in seen:
            continue
        seen.add(h['sha256'])
        item = known.get(h['sha256'])
        if item is None:
            item = fingerprint(h['path'], cache, 'history-%04d' % len(historical))
        historical.append(dict(item, source_id=h['source_id']))
    fresh = []
    for row in selection['rows']:
        stop()
        path = OUT/'local-only/listening-inputs'/row['id']/'target.flac'
        item = dict(fingerprint(path, cache, row['id']), source_id=row['source_id'], id=row['id'])
        fresh.append(item)
        put(dest/(row['id']+'.json'), item)
    pairs = []
    for i, a in enumerate(fresh):
        stop()
        for b in historical + fresh[:i]:
            candidate = compare(a, b)
            if candidate is not None:
                pairs.append(candidate)
        print('identity', i+1, '/26', flush=True)
    flags = [p for p in pairs if p['flag']]
    result = {'utc': now(), 'status': 'PASS' if not flags else 'BLOCKED_DUPLICATE',
              'fresh_count': len(fresh), 'historical_unique_targets': len(historical),
              'historical_sources': len({h['source_id'] for h in historical}),
              'id_overlap': sorted(set(r['source_id'] for r in selection['rows']) & set(selection['excluded_source_ids'])),
              'candidate_pairs': pairs, 'flags': flags, 'new_source_ids': [r['source_id'] for r in selection['rows']],
              'limitation': 'v14 fingerprint prefilter can miss remixes, pitch/tempo variants and shifts outside two seconds; source IDs checked for all exclusions; PCM checks use stored historical targets only',
              'test_scored': False}
    assert not result['id_overlap']
    put(dest/'result.json', result)
    record(ctx, 'v15_listening_identity', [dest/'result.json'], status=result['status'])


if __name__ == '__main__':
    main()
