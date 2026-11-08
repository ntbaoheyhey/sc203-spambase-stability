"""File-backed B1 execution, currently restricted to generated synthetic audio.

Unlike the cache contract, receipts here are produced by waveform IO and actual
upstream metric calls. This does not establish external numerical parity. No
official-data adapter or gate override is provided.
"""
import copy
import fcntl
import importlib.metadata
import math
import os
import time
from dataclasses import asdict, replace
from pathlib import Path

import numpy as np
import soundfile as sf

from common import artifact, now, read, sha, stop
from b1_frozen_test import atomic_json
from b1_score_cache import hash_value, validate_bundle, RUNTIME_PINS
from b1_selection_cv import BRANCHES, validate_manifest
from b1_selection_transform import render
from b1_transfer import LOCK
from upstream_runtime import scalar


def write_pcm(path, wave):
    """Explicit PCM16 export with immutable destination and durable bytes."""
    path = Path(path)
    if path.exists():
        raise FileExistsError('Never replace a rendered waveform')
    pending = path.with_name('.pending-'+path.name)
    if pending.exists():
        raise RuntimeError('An interrupted render requires inspection')
    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(pending, np.clip(wave, -1., 1.), 44100, subtype='PCM_16', format='WAV')
    with pending.open('rb') as stream:
        os.fsync(stream.fileno())
    os.link(pending, path)
    fd = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)
    pending.unlink()


class SyntheticExecution:
    """One writer, immutable file/cache identity, no ambiguous metric retries.

    Only an explicit synthetic manifest is accepted. The integration driver
    builds it from deterministic generated signals; it never reads dataset audio.
    """
    def __init__(self, directory, *, rows, paths, input_pins, predictor, model_coverage,
                 support_frames, scope):
        if scope != 'synthetic':
            raise RuntimeError('Official-data execution is not connected')
        validate_manifest(rows, scope)
        if any(not r['sample_id'].startswith('synthetic-') or
               not r['source_id'].startswith('synthetic-') for r in rows):
            raise ValueError('Explicit synthetic identities required')
        stop()
        self.rows = copy.deepcopy(rows)
        self.paths = copy.deepcopy(paths)
        self.input_pins = copy.deepcopy(input_pins)
        if set(paths) != {r['sample_id'] for r in rows} or set(input_pins) != set(paths):
            raise ValueError('Exact synthetic manifest coverage required')
        self.predictor = predictor
        self.support_frames = support_frames
        self.metric_calls = 0
        self.source_pins = {p: sha(p) for p in (
            'scripts/v16/b1_execution.py', 'scripts/v16/b1_selection_transform.py',
            'scripts/v16/b1_transfer.py', 'scripts/v16/upstream_runtime.py',
            'scripts/v16/pq_baseline_audit.py', 'scripts/v16/b1_frozen_test.py',
            'scripts/v16/b1_score_cache.py', 'scripts/v16/b1_selection_cv.py',
            'scripts/v16/b1_trial_journal.py', 'scripts/v16/target_guard.py',
            'vendor/sonicmaster/evaluation/extract_kl_ssim_mass.py',
            'vendor/sonicmaster/evaluation/evaluate_control_multiple_degs_mass.py')}
        self.packages = {k: importlib.metadata.version(k) for k in (
            'numpy', 'scipy', 'librosa', 'soundfile', 'scikit-image', 'torch', 'torchaudio',
            'optuna', 'threadpoolctl')}
        self.runtime = dict(scorer_sha256=hash_value(dict(sources=self.source_pins, model=model_coverage)),
            transform_sha256=hash_value({k: v for k, v in self.source_pins.items() if 'transfer' in k or 'transform' in k}),
            pcm_export_sha256=self.source_pins['scripts/v16/b1_execution.py'],
            package_lock_sha256=hash_value(self.packages), stft_lock_sha256=hash_value(asdict(LOCK)),
            support_frames=support_frames, sample_rate=44100, channels=2, pcm_subtype='PCM_16')
        assert set(self.runtime) == RUNTIME_PINS | {'support_frames','sample_rate','channels','pcm_subtype'}
        self.binding = dict(scope=scope, manifest_sha256=hash_value(rows), paths=paths,
            input_pins=input_pins, runtime=self.runtime, sources=self.source_pins, packages=self.packages,
            model_coverage=model_coverage, kl_unit='raw KL; upstream kl_x1000 divided by1000')
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.lock = (self.directory/'.lock').open('a')
        try:
            fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            atomic_json(self.directory/'binding.json', self.binding)
            self.verify()
        except BaseException:
            self.close()
            raise

    def close(self):
        if hasattr(self, 'lock') and not self.lock.closed:
            fcntl.flock(self.lock, fcntl.LOCK_UN)
            self.lock.close()

    def verify(self):
        stop()
        if self.lock.closed:
            raise RuntimeError('Execution is closed')
        if read(self.directory/'binding.json') != self.binding:
            raise RuntimeError('Execution binding changed')
        if any(sha(p) != pin for p, pin in self.source_pins.items()):
            raise RuntimeError('Executing implementation changed')
        if any(importlib.metadata.version(k) != v for k, v in self.packages.items()):
            raise RuntimeError('Executing package version changed')
        for sid, branches in self.paths.items():
            if set(branches) != {'X','V','S','C'} or set(self.input_pins[sid]) != set(branches):
                raise ValueError('Four input waveform pins required')
            for branch, p in branches.items():
                if sha(p) != self.input_pins[sid][branch]:
                    raise RuntimeError('Synthetic input waveform hash mismatch')

    def load(self, sid, branch):
        path = self.paths[sid][branch]
        if sha(path) != self.input_pins[sid][branch]:
            raise RuntimeError('Input hash mismatch before read')
        wave, sr = sf.read(path, always_2d=True, dtype='float64')
        if sha(path) != self.input_pins[sid][branch]:
            raise RuntimeError('Input changed during read')
        if sr != 44100 or wave.shape != (self.support_frames, 2) or not np.isfinite(wave).all():
            raise ValueError('Synthetic audio format differs from common support')
        return wave

    def waveform(self, sid, branch, config):
        """C never enters the transform or its cache identity."""
        stop()
        inputs = {b: self.input_pins[sid][b] for b in ('X','V','S')}
        resolved = 'S' if branch != 'X' and config.alpha == 0 else branch
        specification = dict(inputs=inputs, branch=resolved, runtime=hash_value(self.runtime),
            config=None if resolved in ('X','S') else asdict(replace(config, transfer=resolved)))
        dest = self.directory/'renders'/hash_value(specification)
        dest.mkdir(parents=True, exist_ok=True)
        receipt = dest/'result.json'
        wav = dest/'audio.wav'
        if receipt.exists():
            saved = read(receipt)
            if saved['specification'] != specification or saved['audio'] != artifact(wav):
                raise RuntimeError('Stored render changed')
            return wav, saved
        if (dest/'intent.json').exists():
            raise RuntimeError('Ambiguous prior rendering; no automatic replacement')
        atomic_json(dest/'intent.json', dict(utc=now(), specification=specification))
        if resolved in ('X','S'):
            wave = self.load(sid, resolved)
            diagnostics = dict(baseline=resolved, exact_identity=True)
        else:
            wave, diagnostics = render(*(self.load(sid, b) for b in ('X','V','S')),
                replace(config, transfer=resolved), scope='synthetic')
        write_pcm(wav, wave)
        saved = dict(utc=now(), specification=specification, audio=artifact(wav), diagnostics=diagnostics,
            common_support_frames=self.support_frames, clipping_applied=True,
            pcm_subtype='PCM_16', clean_read_for_transform=False)
        atomic_json(receipt, saved)
        return wav, saved

    def metric(self, wav, clean, attrs):
        self.verify()
        request = dict(audio=sha(wav), clean=sha(clean), attributes=attrs, runtime=hash_value(self.runtime))
        dest = self.directory/'metrics'/hash_value(request)
        dest.mkdir(parents=True, exist_ok=True)
        result_path = dest/'result.json'
        done = dest/'complete.json'
        if result_path.exists():
            saved = read(result_path)
            if saved['request'] != request or saved['audio'] != artifact(wav) or saved['clean'] != artifact(clean):
                # Identical PCM exports can have different paths; accept only
                # exact bytes, never an arbitrary claimed score hash.
                if saved['request'] != request or saved['audio']['sha256'] != sha(wav) or saved['clean']['sha256'] != sha(clean):
                    raise RuntimeError('Stored metric input identity changed')
            completion = dict(result_sha256=sha(result_path))
            if done.exists() and read(done) != completion:
                raise RuntimeError('Stored metric values changed')
            atomic_json(done, completion)
            return saved['scores'], result_path, False
        if (dest/'intent.json').exists() or done.exists():
            raise RuntimeError('Ambiguous prior metric call; automatic rescoring refused')
        atomic_json(dest/'intent.json', dict(utc=now(), request=request))
        start = time.monotonic()
        wave, sr = sf.read(wav, dtype='float64', always_2d=True)
        ref, clean_sr = sf.read(clean, dtype='float64', always_2d=True)
        if sr != 44100 or clean_sr != sr or wave.shape != ref.shape or wave.shape != (self.support_frames,2):
            raise ValueError('Metric support or channels mismatch')
        self.metric_calls += 1
        values = scalar(wave, ref, attrs)
        pq = self.predictor.forward([dict(path=str(wav))])[0]
        scores = dict(ssim=float(values['ssim']), pq=float(pq['PQ']),
            kl=float(values['kl_x1000']/1000), errors={a: float(values[a]) for a in attrs})
        if not all(math.isfinite(v) for v in [scores['ssim'],scores['pq'],scores['kl'],*scores['errors'].values()]):
            raise ValueError('Nonfinite executed metric result')
        if request['audio'] != sha(wav) or request['clean'] != sha(clean):
            raise RuntimeError('Waveform changed during metric execution')
        self.verify()
        saved = dict(utc=now(), request=request, audio=artifact(wav), clean=artifact(clean),
            scores=scores, audiobox_axes=pq, seconds=time.monotonic()-start,
            execution='upstream scalar functions and released direct Audiobox file API; CPU')
        atomic_json(result_path, saved)
        atomic_json(done, dict(result_sha256=sha(result_path)))
        return scores, result_path, True

    def bundle(self, config):
        self.verify()
        config.validate()
        bundle = dict(schema=1, scope='synthetic', manifest_sha256=hash_value(self.rows),
            config=asdict(config), input_pins=copy.deepcopy(self.input_pins), runtime=copy.deepcopy(self.runtime),
            scores={b: {} for b in BRANCHES}, receipts={b: {} for b in BRANCHES})
        executions = []
        for row in self.rows:
            sid = row['sample_id']
            for branch in BRANCHES:
                self.verify()
                wav, render_record = self.waveform(sid, branch, config)
                scores, metric_path, called = self.metric(wav, Path(self.paths[sid]['C']), row['attributes'])
                configuration = dict(baseline=branch) if branch in ('X','S') else dict(config=asdict(config), resolved_variant=branch)
                render_receipt = dict(config_sha256=hash_value(configuration),
                    transform_inputs_sha256=hash_value({b: self.input_pins[sid][b] for b in ('X','V','S')}),
                    runtime_sha256=hash_value(self.runtime), pcm_sha256=sha(wav))
                metric_receipt = dict(render_receipt_sha256=hash_value(render_receipt), audio_pcm_sha256=sha(wav),
                    clean_input_sha256=self.input_pins[sid]['C'], runtime_sha256=hash_value(self.runtime), score_sha256=hash_value(scores))
                bundle['scores'][branch][sid] = copy.deepcopy(scores)
                bundle['receipts'][branch][sid] = dict(render=render_receipt, metric=metric_receipt)
                executions.append(dict(sample_id=sid, branch=branch, render=hash_value(render_record),
                    metric=artifact(metric_path), metric_called=called))
        _, validation = validate_bundle(bundle, rows=self.rows, config=config, input_pins=self.input_pins,
            runtime=self.runtime, scope='synthetic')
        return bundle, dict(validation=validation, executions=executions, actual_scalar_and_pq_execution=True,
            official_dataset_audio_read=False, external_parity_verified=False)
