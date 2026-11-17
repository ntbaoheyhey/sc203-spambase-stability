"""Pinned mix and pseudo-vocal evaluation of V0; all waveform work on Kaggle."""
import csv
from datetime import datetime, timezone
import hashlib
import inspect
import json
from pathlib import Path
import tempfile
import time
import uuid
from v0_contract import ARMS, BRANCHES, SPACES, SR, N


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def append(path, record):
    with Path(path).open('a') as stream:
        stream.write(json.dumps(record, allow_nan=False) + '\n')


def main(spec):
    assert Path('/kaggle/input').exists(), 'Scientific computation is Kaggle-only'
    import importlib.metadata as md
    import numpy as np
    import soundfile as sf
    import torch
    from metric_runtime import Metrics
    from ablation_metrics import Extras
    from segments import WindowVisqol, local_pair
    from align import estimate_lag
    from k4_contract import common_limits, crop
    from runlog import FIELDS

    started = time.perf_counter()
    out = Path('v0-score'); out.mkdir(exist_ok=False)
    torch.set_num_threads(2)
    assert spec['phase'] == 'diagnostic'
    assert len(spec['source_ids']) == len(set(spec['source_ids'])) == len(spec['entries'])
    assert [e['source_id'] for e in spec['entries']] == spec['source_ids']
    assert set(spec['source_ids']) <= set(spec['diagnostic_source_ids'])
    for name, digest in spec['source_hashes'].items():
        assert sha(name) == digest, 'Scoring source bytes differ from package'
    evaluator = Metrics(spec, learned=True)
    extra = Extras(evaluator, spec)
    vis = WindowVisqol(extra.binary, extra.model)
    import audiobox_aesthetics.infer as pq_module
    assert md.version('audiobox-aesthetics') == '0.0.4'
    (out / 'audiobox-infer-source.txt').write_text(inspect.getsource(pq_module))
    environment = dict(evaluator_binding=evaluator.binding, pq_version=md.version('audiobox-aesthetics'),
        pq_source_sha256=sha(out / 'audiobox-infer-source.txt'), device='cpu', dtype='float32',
        source_hashes=spec['source_hashes'], vocal_reference='fixed Sep(clean common support).vocals; pseudo-reference')
    (out / 'runtime.json').write_text(json.dumps(environment, indent=2) + '\n')
    regions = [dict(region='whole', start=0, stop=N),
               dict(region='0_10', start=0, stop=10*SR),
               dict(region='10_20', start=10*SR, stop=20*SR),
               dict(region='20_end', start=20*SR, stop=N)]
    files = {}

    def load(pin):
        key = (pin['path'], pin['sha256'])
        if key not in files:
            hits = [p for p in Path('/kaggle/input').rglob(pin['path']) if p.is_file() and sha(p) == pin['sha256']]
            assert len(hits) == 1, 'Pinned V0 audio missing or ambiguous'
            files[key] = hits[0]
        wave, rate = sf.read(files[key], dtype='float64', always_2d=True)
        assert rate == SR and wave.shape == (pin['frames'], 2) and pin['frames'] >= N
        assert np.isfinite(wave).all()
        return wave[:N]

    completed = []
    registry = []
    missing = []
    for item in spec['entries']:
        source_started = time.perf_counter()
        sid = item['source_id']
        assert item['official_split'] == 'train' and item['group'] in ('EQ', 'Reverb')
        assert set(item['references']) == set(SPACES) and set(item['branches']) == set(BRANCHES)
        for b in BRANCHES:
            assert set(item['branches'][b]) == set(ARMS)
            assert all(set(item['branches'][b][a]) == set(SPACES) for a in ARMS)
        for space in SPACES:
            reference = load(item['references'][space])
            waves = {(b, a): load(item['branches'][b][a][space]) for b in BRANCHES for a in ARMS}
            assert np.array_equal(waves['C', 'identity'], reference), 'Clean identity/reference samples differ'
            lag_rows = {f'{b}/{a}': {mode: estimate_lag(w, reference, 4410, mode, SR)
                         for mode in ('xcorr', 'gcc_phat')} for (b, a), w in waves.items()}
            lags = {(b, a): lag_rows[f'{b}/{a}']['xcorr']['lag_samples'] for b, a in waves}
            limits = common_limits(list(lags.values()), N)
            append(out / 'alignment.jsonl', dict(source_id=sid, space=space, lags=lag_rows,
                aligned_common_limits=limits, support_frames=N, gain_match=False,
                reference=item['references'][space]))
            for aligned in (False, True):
                if aligned and limits is None:
                    problem = dict(source_id=sid, space=space, aligned=True, reason='undefined lag')
                    missing.append(problem); append(out / 'missing.jsonl', problem)
                    continue
                lim = limits if aligned else (0, N)
                # All branches and arms use one reference clock and common support.
                reference_crop = reference[lim[0]:lim[1]]
                append(out / 'embeddings.jsonl', dict(source_id=sid, space=space, aligned=aligned,
                    branch='reference', arm='reference', embedding=evaluator.clap(reference_crop)))
                pq_cache = {}
                for branch in BRANCHES:
                    for arm in ARMS:
                        wave = waves[branch, arm]
                        lag = lags[branch, arm] if aligned else 0
                        for region in regions:
                            candidate, target, support = crop(wave, reference, region, lag, lim)
                            identity = dict(source_id=sid, item_id=item['item_id'], group=item['group'],
                                official_split='train', branch=branch, space=space, arm=arm,
                                aligned=aligned, **region, support=support,
                                reference_kind='pseudo_vocal' if space == 'vocal' else 'clean_mix')
                            if candidate is None or len(candidate) < 3*SR:
                                problem = dict(identity, reason='insufficient valid support')
                                missing.append(problem); append(out / 'missing.jsonl', problem)
                                continue
                            ma, mb = evaluator.ns['logmel'](candidate), evaluator.ns['logmel'](target)
                            values = dict(mel_ssim=float(evaluator.ns['compute_ssim'](ma, mb)),
                                kl=float(evaluator.ns['compute_kl'](ma, mb)), **local_pair(candidate, target),
                                mse=float(np.mean((candidate-target)**2)),
                                rms=float(np.sqrt(np.mean(candidate*candidate))),
                                reference_rms=float(np.sqrt(np.mean(target*target))),
                                peak=float(np.max(np.abs(candidate))),
                                overrange_fraction=float(np.mean(np.abs(candidate)>1)))
                            digest = hashlib.sha256(candidate.tobytes()).hexdigest()
                            if digest not in pq_cache:
                                with tempfile.TemporaryDirectory(prefix='v0-pq-') as td:
                                    p = Path(td) / 'candidate.wav'
                                    sf.write(p, candidate, SR, subtype='FLOAT')
                                    pq_cache[digest] = float(evaluator.pq.forward([dict(path=str(p))])[0]['PQ'])
                            values['pq'] = pq_cache[digest]
                            if region['region'] == 'whole':
                                scores = [vis(x, y, SR) for x, y in zip(np.array_split(candidate, 3), np.array_split(target, 3))]
                                values['visqol'] = float(np.mean(scores)); values['visqol_crops'] = scores
                                append(out / 'embeddings.jsonl', dict(source_id=sid, branch=branch,
                                    space=space, aligned=aligned, arm=arm, embedding=evaluator.clap(candidate)))
                            else:
                                values['visqol'] = vis(candidate, target, SR)
                            if space == 'mix':
                                stereo = evaluator.ns['stereo_energy_ratio']
                                values['stereo_ratio'] = float(stereo(candidate))
                                values['reference_stereo_ratio'] = float(stereo(target))
                                values['stereo_abs_error'] = abs(values['stereo_ratio']-values['reference_stereo_ratio'])
                            assert all(v is None or not isinstance(v, (float, int)) or np.isfinite(v) for v in values.values())
                            append(out / 'scores.jsonl', dict(identity, **values))
                        print('V0_SCORE_ARM', sid, space, aligned, branch, arm, flush=True)
        completed.append(sid)
        seconds = time.perf_counter()-source_started
        row = {key: '' for key in FIELDS}
        row.update(run_id=uuid.uuid4().hex, date_utc=datetime.now(timezone.utc).isoformat(),
            job=spec['job'], account=spec['account'], code_commit=spec['code_commit'],
            engine_mode='V0_PINNED_CPU_SCORE', split='train', n_items=1,
            item_list_sha256=hashlib.sha256(item['item_id'].encode()).hexdigest(), seed=20261117,
            other_params_json=json.dumps(dict(operation='v0_mix_and_pseudo_vocal_scoring',
                source_id=sid, cohort_sha256=spec['cohort_sha256'], evaluator_binding=evaluator.binding)),
            outputs_ref=spec['kernel_ref']+'/v0-score/scores.jsonl',
            metrics_ref=spec['kernel_ref']+'/v0-score/scores.jsonl', wall_s=seconds,
            s_per_item=seconds, gpu_h=0, backfilled=0)
        registry.append(row)
    with (out/'RUN_REGISTRY.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS); writer.writeheader(); writer.writerows(registry)
    pins = [dict(path=str(p.relative_to(out)), sha256=sha(p), bytes=p.stat().st_size)
            for p in sorted(out.rglob('*')) if p.is_file()]
    result = dict(status='COMPLETE_V0_SCORE_PART', phase='diagnostic', part=spec['part'],
        source_ids=completed, n_sources=len(completed), cohort_sha256=spec['cohort_sha256'],
        inference_sha256=spec['inference_sha256'], evaluator_binding=evaluator.binding,
        files=pins, missing=missing, wall_s=time.perf_counter()-started, gpu_h=0,
        new_inference_calls=0, official_split='train', fresh_test_accessed=False,
        support_frames=N, arms=list(ARMS), source_hashes=spec['source_hashes'])
    (out / 'result.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
