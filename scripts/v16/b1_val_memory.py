"""Official-validation adapter; inherited arithmetic retained without modifying live WS3 dependencies.

The original synthetic implementation remains unchanged and separately archived by Git.
"""
import copy
import fcntl
import hashlib
import importlib.metadata
import io
import math
import platform
import shutil
import time
from dataclasses import asdict, replace
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
from threadpoolctl import threadpool_info

from common import artifact, now, read, sha, stop
from b1_execution import write_pcm
from b1_frozen_test import atomic_json
from b1_val_score_cache import hash_value, valid_hash, validate_bundle
from b1_selection_cv import BRANCHES, validate_manifest
from b1_selection_transform import render
from b1_transfer import LOCK
from lossless_float_archive import raw_array_bytes, write_archive
from upstream_runtime import scalar


def pcm_buffer(wave):
    """Same libsndfile WAV/PCM16 export as write_pcm, held in memory."""
    stream = io.BytesIO()
    sf.write(stream, np.clip(wave, -1., 1.), 44100, subtype='PCM_16', format='WAV')
    raw = stream.getvalue()
    decoded, sr = sf.read(io.BytesIO(raw), dtype='float64', always_2d=True)
    if sr != 44100 or decoded.shape != wave.shape:
        raise RuntimeError('In-memory PCM export changed support')
    return raw, decoded


class MemorySelection:
    def __init__(self, directory, *, rows, paths, input_pins, predictor,
                 model_coverage, support_frames, scope):
        if scope != 'official_val':
            raise RuntimeError('Official validation memory scorer requires official_val scope')
        from b1_val_protocol import require_plan, verify_rows
        plan = require_plan()
        verify_rows(rows, input_pins, complete=True)
        if paths != plan['paths'] or support_frames != plan['support_frames']:
            raise ValueError('Exact original validation inputs/common prefix required')
        self.scope = scope
        self.original_frames = {'X':1323000,'C':1323000,'V':1320960,'S':1320960}
        stop()
        validate_manifest(rows, scope)
        if type(support_frames) is not int or support_frames < 2048:
            raise ValueError('Integer common support required')
        if set(paths) != {r['sample_id'] for r in rows} or set(input_pins) != set(paths):
            raise ValueError('Exact input coverage required')
        for sid, branches in paths.items():
            if set(branches) != {'X', 'V', 'S', 'C'} or set(input_pins[sid]) != set(branches):
                raise ValueError('Four pinned inputs required')
            for branch, name in branches.items():
                path = Path(name)
                if (path.is_absolute() or '..' in path.parts or path.is_symlink() or
                    not path.resolve().is_relative_to(Path.cwd().resolve()) or
                    not valid_hash(input_pins[sid][branch])):
                    raise ValueError('Portable regular inputs and SHA256 required')
        self.rows = copy.deepcopy(rows)
        self.paths = copy.deepcopy(paths)
        self.input_pins = copy.deepcopy(input_pins)
        self.support = support_frames
        self.predictor = predictor
        self.renders = self.metric_calls = 0
        sources = ('b1_val_memory.py', 'b1_selection_transform.py', 'b1_transfer.py',
                   'b1_execution.py', 'b1_val_score_cache.py', 'b1_selection_cv.py',
                   'b1_frozen_test.py', 'b1_val_trial_journal.py', 'upstream_runtime.py',
                   'lossless_float_archive.py', 'pq_baseline_audit.py', 'target_guard.py',
                   'common.py')
        self.sources = {str(Path('scripts/v16')/p): sha(Path('scripts/v16')/p) for p in sources}
        for p in ('extract_kl_ssim_mass.py', 'evaluate_control_multiple_degs_mass.py'):
            path = str(Path('vendor/sonicmaster/evaluation')/p)
            self.sources[path] = sha(path)
        self.packages = {p: importlib.metadata.version(p) for p in (
            'numpy', 'scipy', 'librosa', 'soundfile', 'scikit-image', 'torch',
            'torchaudio', 'threadpoolctl', 'optuna')}
        self.execution = self.execution_identity()
        self.model = copy.deepcopy(model_coverage)
        self.runtime = dict(
            scorer_sha256=hash_value(dict(sources=self.sources, model=self.model,
                                         execution=self.execution)),
            transform_sha256=hash_value({k: v for k, v in self.sources.items()
                                        if 'transform' in k or 'transfer' in k}),
            pcm_export_sha256=self.sources['scripts/v16/b1_val_memory.py'],
            package_lock_sha256=hash_value(self.packages),
            stft_lock_sha256=hash_value(asdict(LOCK)), support_frames=self.support,
            sample_rate=44100, channels=2, pcm_subtype='PCM_16')
        self.binding = dict(scope=scope, manifest_sha256=hash_value(rows), paths=self.paths,
            input_pins=self.input_pins, sources=self.sources, packages=self.packages,
            runtime=self.runtime, model=self.model, execution=self.execution,
            retention='intermediate float/PCM hashes only; selected artifacts retained',
            policy=artifact('docs/v16/WS5_STREAMING_RETENTION.md'))
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.lock = (self.directory/'.lock').open('a')
        try:
            fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.write(self.directory/'binding.json', self.binding)
            self.verify()
        except BaseException:
            self.close()
            raise

    @staticmethod
    def execution_identity():
        return dict(python=platform.python_version(), architecture=platform.machine(),
            torch_threads=torch.get_num_threads(), interop_threads=torch.get_num_interop_threads(),
            libsndfile=sf.__libsndfile_version__, pools=[
                {k: v for k, v in p.items() if k != 'filepath'} for p in threadpool_info()])

    def close(self):
        if not self.lock.closed:
            fcntl.flock(self.lock, fcntl.LOCK_UN)
            self.lock.close()

    def write(self, path, value):
        stop()
        # A controller must additionally enforce the whole-study envelope.
        if shutil.disk_usage(self.directory).free < 15*2**30 + 2**20:
            raise RuntimeError('Retained 15 GiB headroom would be exhausted')
        atomic_json(path, value)

    def verify(self):
        stop()
        if self.lock.closed or read(self.directory/'binding.json') != self.binding:
            raise RuntimeError('Execution closed or binding changed')
        if any(sha(p) != v for p, v in self.sources.items()):
            raise RuntimeError('Execution implementation changed')
        if any(importlib.metadata.version(p) != v for p, v in self.packages.items()):
            raise RuntimeError('Execution package changed')
        if self.execution_identity() != self.execution or self.model != self.binding['model']:
            raise RuntimeError('Execution settings/model provenance changed')
        if artifact(self.binding['policy']['path']) != self.binding['policy']:
            raise RuntimeError('Retention policy changed during run')

    def check_inputs(self, sid):
        self.verify()
        for branch, name in self.paths[sid].items():
            path = Path(name)
            if path.is_symlink() or sha(path) != self.input_pins[sid][branch]:
                raise RuntimeError('Input identity changed')

    def load(self, sid, branch):
        path = Path(self.paths[sid][branch])
        if sha(path) != self.input_pins[sid][branch]:
            raise RuntimeError('Input changed before reading')
        wave, sr = sf.read(path, dtype='float64', always_2d=True)
        if (sr != 44100 or wave.shape != (self.original_frames[branch], 2) or
            sf.info(path).subtype != 'PCM_16' or not np.isfinite(wave).all() or
            sha(path) != self.input_pins[sid][branch]):
            raise RuntimeError('Input format, support or identity changed')
        return wave[:self.support].copy()

    def specification(self, sid, branch, config):
        config.validate()
        if branch not in BRANCHES:
            raise ValueError('Unknown selection branch')
        resolved = 'S' if branch != 'X' and config.alpha == 0 else branch
        return dict(inputs={b: self.input_pins[sid][b] for b in ('X', 'V', 'S')},
            branch=resolved, runtime=hash_value(self.runtime),
            config=None if resolved in ('X', 'S') else asdict(replace(config, transfer=resolved)))

    def materialize(self, sid, branch, config):
        """Reconstruction must match any previous receipt before it is usable."""
        self.check_inputs(sid)
        spec = self.specification(sid, branch, config)
        resolved = spec['branch']
        if resolved in ('X', 'S'):
            wave = self.load(sid, resolved)
            diagnostics = dict(baseline=resolved)
        else:
            wave, diagnostics = render(*(self.load(sid, b) for b in ('X', 'V', 'S')),
                replace(config, transfer=resolved), scope=self.scope)
            self.renders += 1
        float_raw = raw_array_bytes(wave)
        pcm_raw, decoded = pcm_buffer(wave)
        record = dict(specification=spec,
            float_sha256=hashlib.sha256(float_raw).hexdigest(), float_bytes=len(float_raw),
            shape=list(wave.shape), dtype=wave.dtype.str,
            pcm_sha256=hashlib.sha256(pcm_raw).hexdigest(), pcm_bytes=len(pcm_raw),
            peak=float(np.abs(wave).max()), out_of_range_count=int(np.count_nonzero(np.abs(wave) > 1)),
            out_of_range_fraction=float(np.mean(np.abs(wave) > 1)), diagnostics=diagnostics,
            clean_used_in_transform=False, intermediate_float_bytes_retained=False)
        root = self.directory/'renders'
        root.mkdir(exist_ok=True)
        path = root/(hash_value(spec)+'.json')
        self.check_inputs(sid)
        self.write(path, record)
        return wave, pcm_raw, decoded, record, path

    def evaluate(self, row, branch, config):
        sid = row['sample_id']
        self.check_inputs(sid)
        spec = self.specification(sid, branch, config)
        render_path = self.directory/'renders'/(hash_value(spec)+'.json')
        decoded = None
        if render_path.exists():
            rendered = read(render_path)
            if rendered['specification'] != spec:
                raise RuntimeError('Render recipe changed')
        else:
            _, _, decoded, rendered, render_path = self.materialize(sid, branch, config)
        request = dict(audio=rendered['pcm_sha256'], clean=self.input_pins[sid]['C'],
            attributes=row['attributes'], runtime=hash_value(self.runtime))
        dest = self.directory/'metrics'/hash_value(request)
        dest.mkdir(parents=True, exist_ok=True)
        result_path, done = dest/'result.json', dest/'complete.json'
        if result_path.exists():
            saved = read(result_path)
            if (saved['request'] != request or
                artifact(saved['render']['path']) != saved['render']):
                raise RuntimeError('Cached score identity changed')
            self.write(done, dict(result_sha256=sha(result_path)))
            return saved['scores'], rendered, result_path, False
        if (dest/'intent.json').exists() or done.exists():
            raise RuntimeError('Ambiguous metric invocation; automatic repetition refused')
        if decoded is None:
            _, _, decoded, checked, _ = self.materialize(sid, branch, config)
            if checked != rendered:
                raise RuntimeError('Reconstructed trial audio changed')
        clean = self.load(sid, 'C')
        self.write(dest/'intent.json', dict(utc=now(), request=request,
            render=artifact(render_path)))
        start = time.monotonic()
        self.metric_calls += 1
        values = scalar(decoded, clean, row['attributes'])
        mono = torch.from_numpy(decoded.astype(np.float32).T.copy()).mean(0, keepdim=True)
        pq = self.predictor.forward([dict(path=mono, sample_rate=44100)])[0]
        scores = dict(ssim=float(values['ssim']), pq=float(pq['PQ']),
            kl=float(values['kl_x1000']/1000),
            errors={a: float(values[a]) for a in row['attributes']})
        if not all(math.isfinite(v) for v in [scores['ssim'], scores['pq'], scores['kl'], *scores['errors'].values()]):
            raise ValueError('Nonfinite executed metric')
        self.check_inputs(sid)
        saved = dict(utc=now(), request=request, scores=scores, audiobox_axes=pq,
            elapsed_s=time.monotonic()-start, render=artifact(render_path))
        self.write(result_path, saved)
        self.write(done, dict(result_sha256=sha(result_path)))
        return scores, rendered, result_path, True

    def bundle(self, config):
        self.verify()
        bundle = dict(schema=1, scope=self.scope, manifest_sha256=hash_value(self.rows),
            config=asdict(config), input_pins=copy.deepcopy(self.input_pins),
            runtime=copy.deepcopy(self.runtime), scores={b: {} for b in BRANCHES},
            receipts={b: {} for b in BRANCHES})
        executions = []
        for row in self.rows:
            sid = row['sample_id']
            for branch in BRANCHES:
                scores, rendered, metric_path, called = self.evaluate(row, branch, config)
                configuration = (dict(baseline=branch) if branch in ('X', 'S') else
                                 dict(config=asdict(config), resolved_variant=branch))
                rp = dict(config_sha256=hash_value(configuration),
                    transform_inputs_sha256=hash_value({b: self.input_pins[sid][b] for b in ('X', 'V', 'S')}),
                    runtime_sha256=hash_value(self.runtime), pcm_sha256=rendered['pcm_sha256'])
                mp = dict(render_receipt_sha256=hash_value(rp), audio_pcm_sha256=rp['pcm_sha256'],
                    clean_input_sha256=self.input_pins[sid]['C'], runtime_sha256=hash_value(self.runtime),
                    score_sha256=hash_value(scores))
                bundle['scores'][branch][sid] = copy.deepcopy(scores)
                bundle['receipts'][branch][sid] = dict(render=rp, metric=mp)
                executions.append(dict(sample_id=sid, branch=branch, metric=artifact(metric_path),
                    render_sha256=hash_value(rendered), metric_called=called))
        _, audit = validate_bundle(bundle, rows=self.rows, config=config,
            input_pins=self.input_pins, runtime=self.runtime, scope=self.scope)
        return bundle, dict(validation=audit, executions=executions,
            external_parity_verified=False, intermediate_audio_files_created=0)

    def retain(self, directory, sid, branch, config):
        """Retain a chosen recipe exactly; no ranking, freeze or scoring here."""
        path = self.directory/'renders'/(hash_value(self.specification(sid, branch, config))+'.json')
        if not path.exists():
            raise RuntimeError('A prior trial render receipt is required')
        before = read(path)
        wave, raw, _, after, _ = self.materialize(sid, branch, config)
        if before != after:
            raise RuntimeError('Selected reconstruction does not match trial')
        dest = Path(directory)
        dest.mkdir()
        self.write(dest/'intent.json', dict(utc=now(), original_render=artifact(path)))
        _, _ = write_archive(dest/'floats', wave)
        write_pcm(dest/'audio.wav', wave)
        if sha(dest/'audio.wav') != hashlib.sha256(raw).hexdigest():
            raise RuntimeError('Retained file and in-memory PCM bytes differ')
        saved = dict(original_render=artifact(path), audio=artifact(dest/'audio.wav'),
            floats=artifact(dest/'floats/result.json'), rescored=False,
            selection_claim=False, all_float_and_pcm_hashes_match=True)
        self.write(dest/'result.json', saved)
        return saved
