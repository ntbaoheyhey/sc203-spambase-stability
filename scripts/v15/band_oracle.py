"""Exploratory validation-only STFT-MSE oracle, never a deployable method."""
import sys
import importlib.util
from pathlib import Path
sys.path.insert(0, str(Path('scripts/v12').resolve()))
import independent_learned as old
spec = importlib.util.spec_from_file_location('v15_common', 'scripts/v15/common.py')
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
import numpy as np
import librosa
import torch
from scipy.ndimage import uniform_filter1d
from threadpoolctl import threadpool_limits
sys.path.insert(0, str(Path('src').resolve()))
from sonic_panel.metrics import paired_metrics

GRID = np.array([0, .25, .5, .75, 1, 1.25], dtype=np.float64)


def partition(k):
    erb = 21.4*np.log10(1+.00437*np.fft.rfftfreq(2048, 1/44100))
    centers = np.linspace(erb[0], erb[-1], k)
    step = centers[1]-centers[0]
    weights = np.maximum(0, 1-np.abs(erb[None, :]-centers[:, None])/step)
    return weights/weights.sum(0, keepdims=True)


def transform(inp, model, target, k, audit=False):
    weights = partition(k)
    x, y, t = [librosa.stft(z, n_fft=2048, hop_length=512, window='hann', center=True, pad_mode='reflect') for z in (inp, model, target)]
    delta, residual = y-x, x-t
    b = np.einsum('kf,cft->kt', weights, (residual.conj()*delta).real.astype(np.float64))
    d = np.einsum('kf,cft->kt', weights, np.abs(delta).astype(np.float64)**2)
    # Constant term is common to all alpha and omitted without changing argmin.
    loss = 2*GRID[:, None, None]*b + GRID[:, None, None]**2*d
    choice = np.argmin(loss, axis=0)
    checks = []
    if audit:
        rng = np.random.default_rng(15007+k)
        count = k*choice.shape[1]
        for flat in rng.choice(count, int(np.ceil(.05*count)), replace=False):
            band, frame = np.unravel_index(flat, choice.shape)
            direct = [float(np.sum(weights[band][None, :]*np.abs(residual[:, :, frame].astype(np.complex128)+a*delta[:, :, frame].astype(np.complex128))**2)) for a in GRID]
            selected = int(np.argmin(direct))
            # Compare selected loss, allowing only roundoff-equivalent ties.
            error = direct[int(choice[band, frame])]-direct[selected]
            tolerance = 1e-6*max(1, max(direct))
            assert error <= tolerance
            checks.append({'band': int(band), 'frame': int(frame), 'loss_excess': error, 'tolerance': tolerance})
    alpha = uniform_filter1d(GRID[choice], size=5, axis=1, mode='nearest')
    mask = weights.T @ alpha
    result = librosa.istft(x+mask[None, :, :]*delta, hop_length=512, window='hann', center=True, length=inp.shape[-1]).astype(np.float32)
    return result, checks, choice


def synthetic_tests():
    rng = np.random.default_rng(15007)
    x = rng.normal(0, .1, (2, 8192)).astype(np.float32)
    checks = []
    for k in (4, 8, 16):
        assert np.max(np.abs(partition(k).sum(0)-1)) < 1e-12
        out, _, _ = transform(x, x, x, k)
        error = float(np.max(np.abs(out-x)))
        assert error < 1e-6
        # Target exactly input must select zero and reconstruct identity.
        out2, audits, selected = transform(x, x*.2, x, k, True)
        assert np.all(selected == 0) and np.max(np.abs(out2-x)) < 1e-6
        checks.append({'K': k, 'identity_max_abs': error, 'scalar_checks': len(audits), 'pass': True})
    return checks


def main():
    ctx = c.launch('band-oracle', 'scripts/v15/band_oracle.py', parameters={'K': [4,8,16], 'seed': 15007, 'validation_sources':64})
    guard = c.mutex('band-oracle')
    slot = c.mutex('heavy-cpu-slot-1')
    limits = threadpool_limits(limits=1)
    torch.set_num_threads(2)
    dest = c.OUT/'band-oracle'
    dest.mkdir()
    c.put(dest/'synthetic-tests.json', {'checks': synthetic_tests(), 'synthetic_only': True})
    pin = next(x for x in c.read(old.CONT/'metric-download-complete.json')['models'] if 'audiobox' in x['repo'])
    assert c.sha(pin['data']['path']) == pin['expected_sha256']
    pq, coverage = old.load_pq(Path(pin['data']['path']))
    c.put(dest/'plan.json', {'utc': c.now(), 'prereg': c.artifact(c.DOCS/'PREREG_v15.md'), 'checkpoint': pin['data'], 'coverage':coverage,
                           'label':'exploratory, selection-biased validation64; target-dependent STFT-MSE oracle; not P1-full', 'no_test_scoring':True})
    receipts = []
    for row in sorted(c.read(c.V12/'pilot-rows.json'), key=lambda r:str(r['source_id'])):
        c.stop()
        inp, model, target = old.waves(row)
        for k in (4,8,16):
            c.stop()
            wave, audits, choice = transform(inp, model, target, k, True)
            metrics = paired_metrics(wave, target)
            metrics['pq'] = pq(librosa.resample(wave.mean(0), orig_sr=44100, target_sr=48000, res_type='soxr_hq'))
            folder = c.OUT/'local-only/band-oracle'/row['id']
            folder.mkdir(parents=True, exist_ok=True)
            path = folder/('K'+str(k)+'.npy')
            with path.open('xb') as stream: np.save(stream, wave, allow_pickle=False)
            rp = dest/(row['id']+'-K'+str(k)+'.json')
            c.put(rp, {'utc': c.now(), 'source_id':row['source_id'],'K':k,'metrics':metrics,'waveform':c.artifact(path),
                       'scalar_loss_checks':len(audits),'max_scalar_loss_excess':max(x['loss_excess'] for x in audits),
                       'choice_grid_counts':np.bincount(choice.ravel(),minlength=6).tolist(),'label':'exploratory target-dependent'})
            receipts.append(c.artifact(rp))
        print('band source',len(receipts)//3,'/64',row['id'],flush=True)
    c.put(dest/'result.json', {'utc':c.now(),'status':'complete','sources':64,'waveforms':192,'receipts':receipts,'test_scored':False})
    c.record(ctx,'v15_band_oracle',[dest/'result.json',dest/'plan.json',dest/'synthetic-tests.json'])


if __name__ == '__main__': main()
