"""TRAIN-only ear transport v2; does not change the pinned mentor evaluator."""
import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile


def pcm16_control(wave):
    import numpy as np
    x = np.asarray(wave, dtype=np.float64)
    assert np.isfinite(x).all()
    gain = max(1., float(np.max(np.abs(x))) / (1. - 1. / 32768))
    encoded = np.floor(x / gain * 32768)
    assert encoded.min() >= -32768 and encoded.max() <= 32767
    decoded = encoded / 32768 * gain
    error = float(np.max(np.abs(decoded - x)))
    assert error <= gain / 32768 + 1e-12
    return decoded, dict(gain=gain, maximum_error=error, clipping_samples=0,
                         recipe='shared_headroom_floor_PCM16_inverse_gain_v2')


def transport_fixtures():
    import numpy as np
    rows = []
    for values in [[-3., -1., 0., 1., 3.], [-1., 0., 1.], [0., 0.], [-.2317, .7913]]:
        x = np.repeat(np.array(values)[:, None], 2, axis=1)
        y, info = pcm16_control(x)
        assert y.shape == x.shape and np.isfinite(y).all()
        assert np.max(np.abs(y-x)) <= info['gain']/32768 + 1e-12
        assert np.all(y <= x + 1e-12)
        rows.append(info)
    return dict(status='PASS', tests=len(rows), cases=rows)


class HeadroomVisqol:
    def __init__(self, pin, out):
        self.pin = pin
        matches = []
        for p in Path('/kaggle/input').rglob('visqol-build/result.json'):
            r = json.loads(p.read_text())
            if r['status'] != 'PASS' or r['source_commit'] != pin['source_commit']:
                continue
            for filename, key in [('visqol', 'binary_sha256'), ('libsvm_nu_svr_model.txt', 'model_sha256')]:
                assert hashlib.sha256((p.parent/filename).read_bytes()).hexdigest() == pin[key] == r[key]
            matches.append(p.parent)
        assert len(matches) == 1
        self.binary = out/'visqol'
        shutil.copy2(matches[0]/'visqol', self.binary)
        self.binary.chmod(0o755)
        self.binary = self.binary.resolve()
        self.model = matches[0]/'libsvm_nu_svr_model.txt'
        self.out = out

    def compare(self, candidate, reference):
        import librosa
        import numpy as np
        import soundfile as sf
        n = min(len(candidate), len(reference))
        assert n >= 9*44100
        paths, gains = [], []
        with tempfile.TemporaryDirectory(prefix='ear-visqol-', dir=self.out) as tmp:
            folder = Path(tmp).resolve()
            for i, (a, b) in enumerate(zip(np.array_split(candidate[:n], 3), np.array_split(reference[:n], 3))):
                waves = [librosa.resample(z.mean(1), orig_sr=44100, target_sr=48000, res_type='soxr_hq') for z in [b, a]]
                gain = max(1., max(float(np.max(np.abs(z))) for z in waves)/(1.-1./32768))
                pair = []
                for label, z in zip(['reference', 'candidate'], waves):
                    p = folder/f'{i}-{label}.wav'
                    sf.write(p, z/gain, 48000, subtype='PCM_16')
                    pair.append(p)
                paths.append(pair); gains.append(gain)
            with (folder/'pairs.csv').open('w') as stream:
                writer = csv.writer(stream); writer.writerow(['reference', 'degraded']); writer.writerows(paths)
            run = subprocess.run([str(self.binary), '--batch_input_csv', str(folder/'pairs.csv'),
                '--results_csv', str(folder/'scores.csv'), '--similarity_to_quality_model', str(self.model)],
                capture_output=True, text=True, timeout=180)
            if run.returncode:
                return dict(score=None, mos=None, crops=None, common_transport_gain=gains,
                            metric='ViSQOL_shared_headroom_v2', unavailable_reason='binary_nonzero',
                            binary_exit_code=run.returncode, diagnostic=run.stderr[-400:])
            with (folder/'scores.csv').open() as stream:
                scores = [float(r['moslqo']) for r in csv.DictReader(stream)]
            assert len(scores) == 3
            if not np.isfinite(scores).all():
                return dict(score=None, mos=None, crops=[v if np.isfinite(v) else None for v in scores],
                    common_transport_gain=gains, metric='ViSQOL_shared_headroom_v2',
                    unavailable_reason='nonfinite_crop; no crop omitted or replaced')
            return dict(score=5.-float(np.mean(scores)), mos=float(np.mean(scores)), crops=scores,
                        common_transport_gain=gains, metric='ViSQOL_shared_headroom_v2')
