"""C1 scalar definitions on exact saved mixture/pseudo-vocal support; Kaggle only."""
import hashlib
import math
from pathlib import Path
import tempfile

SR = 44100
FRAMES = 1320960
MODELS = ('htdemucs', 'scnet_small', 'melband_kj')
REGIONS = ('whole', 'head', 'tail')
SCALARS = ('pq', 'visqol', 'mel_ssim', 'kl')


def valid_wave(wave):
    import numpy as np
    if wave.shape != (FRAMES, 2) or not np.isfinite(wave).all():
        raise ValueError('Expected exact finite1320960-frame stereo support; no padding')


def record_key(row):
    return tuple(row[k] for k in ('source_id', 'arm', 'stream', 'aligned', 'region'))


def coverage(rows, source_ids, arms=('C', 'X')):
    if not source_ids or len(source_ids) != len(set(source_ids)) or len(arms) != len(set(arms)):
        raise ValueError('Source and arm identities must be unique')
    expected = {(sid, arm, stream, aligned, region) for sid in source_ids for arm in arms
                for stream in ('mixture', *MODELS) for aligned in (False, True) for region in REGIONS}
    seen = {}
    for row in rows:
        key = record_key(row)
        if key in seen or key not in expected:
            raise ValueError('Duplicate or unexpected source record')
        seen[key] = row
    missing = []
    for key in sorted(expected):
        row = seen.get(key)
        if row is None or row.get('status') != 'VALID':
            missing.append(dict(key=list(key), reason='absent' if row is None else row.get('reason', 'invalid')))
    return dict(expected_records=len(expected), observed_records=len(seen),
                valid_records=len(expected)-len(missing), missing=missing,
                status='COMPLETE' if not missing else 'INCOMPLETE')


def source_endpoints(rows, source_ids, arms=('C', 'X')):
    coverage(rows, source_ids, arms)  # Reject duplicates before indexing.
    index = {record_key(row): row for row in rows}
    endpoints = []
    for sid in source_ids:
        for arm in arms:
            needed = [index.get((sid, arm, stream, False, 'whole')) for stream in ('mixture', *MODELS)]
            valid = all(row is not None and row.get('status') == 'VALID' and
                        all(isinstance(row.get(k), (int, float)) and math.isfinite(row[k])
                            for k in ('pq', 'visqol')) for row in needed)
            row = dict(source_id=sid, arm=arm, status='VALID' if valid else 'INCOMPLETE',
                       mixture_pq=None, mixture_visqol=None, mean_three_vocal_pq=None,
                       mean_three_vocal_visqol=None, required_extractors=list(MODELS))
            if valid:
                row.update(mixture_pq=needed[0]['pq'], mixture_visqol=needed[0]['visqol'],
                           mean_three_vocal_pq=sum(r['pq'] for r in needed[1:])/3,
                           mean_three_vocal_visqol=sum(r['visqol'] for r in needed[1:])/3)
            endpoints.append(row)
    return endpoints


class SourceScorer:
    def __init__(self, spec):
        assert (Path('/')/'kaggle/input').is_dir(), 'Scientific computation stays on Kaggle'
        from metric_runtime import Metrics, checkpoint, load_pq
        from ablation_metrics import Extras
        from segments import WindowVisqol
        self.engine = Metrics(spec, learned=False)
        self.engine.pq = load_pq(checkpoint(next(p for p in spec['metric_pins'] if 'audiobox' in p['repo'])))
        extra = Extras(self.engine, spec)
        self.vis = WindowVisqol(extra.binary, extra.model)
        self.pq_cache = {}

    def pq(self, wave):
        import numpy as np
        import soundfile as sf
        key = hashlib.sha256(np.ascontiguousarray(wave, dtype='<f4').tobytes()).hexdigest()
        if key not in self.pq_cache:
            with tempfile.TemporaryDirectory(prefix='c4-source-pq-') as folder:
                path = Path(folder)/'wave.wav'
                sf.write(path, wave, SR, subtype='FLOAT')
                self.pq_cache[key] = float(self.engine.pq.forward([dict(path=str(path))])[0]['PQ'])
        return self.pq_cache[key]

    def stream(self, source_id, stream, waves, input_pins):
        import numpy as np
        from align import estimate_lag
        from k4_contract import windows, common_limits, crop
        if set(waves) != {'C', 'X'} or set(input_pins) != set(waves):
            raise ValueError('Fixed TRAIN smoke requires exactly C/X')
        for wave in waves.values():
            valid_wave(wave)
        regions = [r for r in windows(FRAMES) if r['region'] in REGIONS]
        lags = {arm: {method: estimate_lag(wave, waves['C'], 4410, method, SR)
                      for method in ('xcorr', 'gcc_phat')} for arm, wave in waves.items()}
        limits = common_limits([row['xcorr']['lag_samples'] for row in lags.values()], FRAMES)
        rows = []
        for arm, wave in waves.items():
            for aligned in (False, True):
                for region in regions:
                    identity = dict(source_id=source_id, arm=arm, stream=stream, aligned=aligned,
                        **region, input=input_pins[arm], reference_input=input_pins['C'],
                        evaluator_binding=self.engine.binding, lag_xcorr=lags[arm]['xcorr']['lag_samples'],
                        lag_gcc=lags[arm]['gcc_phat']['lag_samples'],
                        alignment_arm_set=list(waves), support_id='common', evaluated_frames=FRAMES,
                        pseudo_reference=stream != 'mixture')
                    if aligned and limits is None:
                        rows.append(dict(identity, status='MISSING', reason='one_or_more_undefined_global_lags'))
                        continue
                    a, b, support = crop(wave, waves['C'], region,
                        lags[arm]['xcorr']['lag_samples'] if aligned else 0, limits if aligned else (0, FRAMES))
                    if a is None:
                        rows.append(dict(identity, status='MISSING', reason='empty_common_support', support=support))
                        continue
                    ma, mb = self.engine.ns['logmel'](a), self.engine.ns['logmel'](b)
                    kl = float(self.engine.ns['compute_kl'](ma, mb))
                    values = dict(pq=self.pq(a), reference_pq=self.pq(b), kl=kl, kl_x1000=kl*1000,
                                  mel_ssim=float(self.engine.ns['compute_ssim'](ma, mb)))
                    if region['kind'] == 'whole':
                        values['visqol_crops'] = [self.vis(x, y, SR) for x, y in zip(np.array_split(a, 3), np.array_split(b, 3))]
                        values['visqol'] = float(np.mean(values['visqol_crops']))
                    else:
                        values['visqol'] = self.vis(a, b, SR)
                    if not all(math.isfinite(values[k]) for k in (*SCALARS, 'reference_pq')):
                        rows.append(dict(identity, status='MISSING', reason='nonfinite_metric', support=support))
                    else:
                        rows.append(dict(identity, status='VALID', support=support, **values))
        return rows
