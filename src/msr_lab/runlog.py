"""Local, durable v4 run records. Standard library only; no model execution.

Registry schema is frozen by DEFAULT_CONFIG. Additions require a new schema,
never silently rewriting an existing registry. SIGKILL/power loss is recovered
explicitly from the write-ahead run record, because it cannot be caught.
"""
from __future__ import annotations

import contextlib
import copy
import csv
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import platform
import random
import signal
import socket
import subprocess
import sys
import threading
import time
import traceback

SCHEMA_VERSION = 1
AUDIO_DEFAULTS = {
    'sample_rate': 44100, 'channels': 2, 'device': 'cpu',
    'chunk_seconds': 10.0, 'overlap': 0.5, 'cache_size': 2,
    'amp': False, 'offline': False, 'threads': 4,
    'wpe_size': 2048, 'wpe_shift': 512, 'wpe_window': 'hann',
    'wpe_taps': 10, 'wpe_delay': 3, 'wpe_iterations': 3,
    'wpe_psd_context': 0, 'wpe_statistics_mode': 'full',
    'ola_window_floor': 1e-3, 'ola_norm_epsilon': 1e-8,
    'guard_epsilon': 1e-12, 'guard_drop_db': 10.0,
    'denoise_strength': 1.0, 'alpha_blend': 1.0,
    'gate_threshold': 0.5, 'tta': False, 'ensemble_weights': [1.0],
    'order': 'separate',
}
STUDY_AUDIO_OVERRIDES = {'device': 'cuda', 'chunk_seconds': 5.0, 'cache_size': 1, 'offline': True}
DEFAULT_CONFIG = {
    'dataset': 'synthetic_fixture', 'split': 'fixture', 'model': 'identity_fixture',
    'audio': AUDIO_DEFAULTS,
    'seeds': {'python': 203, 'numpy': 203, 'torch': 203, 'cuda': 203,
              'dataloader_workers': [203], 'degradation': 203, 'bootstrap': 203},
    'training': {'learning_rate': 1e-4, 'batch_size': 1, 'grad_accumulation': 4,
                 'steps': 1000, 'optimizer': 'AdamW', 'weight_decay': 0.01,
                 'betas': [0.9, 0.999], 'epsilon': 1e-8, 'grad_clip': 1.0,
                 'schedule': 'constant', 'loss_time_weight': 1.0,
                 'loss_stft_weight': 1.0, 'stft_fft_sizes': [512, 1024, 2048],
                 'stft_hops': [128, 256, 512], 'stft_window': 'hann',
                 'lora_rank': 8, 'lora_alpha': 16, 'lora_alpha_over_rank': 2, 'adapter_layers': ['q', 'v'],
                 'lora_dropout': 0.0, 'conditioning_hidden_dim': 64,
                 'conditioning_features': ['spectral_flatness', 'crest_factor', 'high_band_ratio'],
                 'conditioning_feature_version': 'v4-proposed-v1',
                 'conditioning': 'none', 'augmentation_probability': 0.5,
                 'chunk_seconds': 4.0, 'clean_loss_weight': 1.0},
    'degradation': {'snr_db': 20.0, 'rt60_seconds': 0.0, 'codec': 'none',
                    'bitrate_kbps': None, 'noise_type': 'white', 'clip_threshold': None,
                    'order': ['reverb', 'noise', 'codec'], 'version': 'fixture-v1'},
    'evaluation': {'primary_metric': 'fixture_mse', 'aggregation': 'song_mean',
                   'bootstrap_replicates': 2000, 'confidence': 0.95,
                   'silence_threshold_db': -60.0, 'museval_window_seconds': 1.0,
                   'museval_hop_seconds': 1.0, 'bss_eval_version': 4,
                   'compute_permutation': False},
    'runtime': {'deterministic_algorithms': True, 'cudnn_benchmark': False,
                'gradient_checkpointing': True,
                'precision': 'float32', 'workers': 1, 'seed_libraries': ['python'],
                'external_configs': [], 'checkpoint_revision': 'fixture-no-checkpoint',
                'checkpoint_archive_sha256': None,
                'checkpoint_sha256': None},
    'fixture': {'samples': 128, 'items': 4, 'frequency_hz': 440.0,
                'amplitude': 0.1, 'error_amplitude': 0.01},
}


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec='microseconds').replace('+00:00', 'Z')


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False)


def config_hash(config):
    return hashlib.sha256(canonical(config).encode()).hexdigest()


def flatten(value, prefix=''):
    result = {}
    for key, item in value.items():
        name = f'{prefix}.{key}' if prefix else key
        if isinstance(item, dict) and item:
            result.update(flatten(item, name))
        else:
            result[name] = item
    return result


def resolve_config(overrides=None):
    """Resolve all defaults, reject undeclared settings (including nested ones)."""
    def merge(default, supplied, prefix=''):
        if not isinstance(supplied, dict):
            raise TypeError(f'{prefix}: expected mapping')
        unknown = supplied.keys() - default.keys()
        if unknown:
            raise ValueError(f'Undeclared config keys at {prefix}: {sorted(unknown)}')
        out = copy.deepcopy(default)
        for key, value in supplied.items():
            if not isinstance(default[key], dict) and isinstance(value, dict):
                raise TypeError(f'{prefix}.{key}: dictionaries cannot replace schema leaves')
            out[key] = merge(default[key], value, prefix+'.'+key) if isinstance(default[key], dict) else value
        return out
    result = merge(DEFAULT_CONFIG, overrides or {})
    canonical(result)
    if not 0 <= result['audio']['overlap'] < 1:
        raise ValueError('overlap must be in [0,1)')
    if result['audio']['chunk_seconds'] <= 0 or result['audio']['sample_rate'] <= 0:
        raise ValueError('Positive chunk and sample rate required')
    return result


REGISTRY_BASE = ['run_id', 'parent_run_id', 'purpose', 'direction', 'git_sha',
                 'config_hash', 'seed', 'dataset', 'split', 'model']
REGISTRY_FIELDS = REGISTRY_BASE + ['cfg.'+key for key in sorted(flatten(DEFAULT_CONFIG))] + [
    'primary_metric', 'primary_value', 'secondary_metrics_json', 'status',
    'wall_seconds', 'gpu', 'started_utc', 'path']
STEP_FIELDS = ['step', 'epoch', 'train_loss', 'val_metric', 'learning_rate',
               'grad_norm', 'elapsed_seconds', 'gpu_memory_bytes', 'metrics_json']
ITEM_FIELDS = ['song_id', 'clip_id', 'stem', 'condition', 'method', 'seed',
               'duration_seconds', 'input_snr_db_actual', 'rt60_seconds_actual',
               'rt60_seconds_design', 'codec', 'codec_version', 'codec_bitrate_kbps',
               'processing_seconds', 'rtf', 'metrics_json', 'intermediates_json']


def write_json(path, data):
    temporary = path.with_suffix(path.suffix+'.tmp')
    with temporary.open('w') as handle:
        handle.write(canonical(data)+'\n')
        handle.flush()
        os.fsync(handle.fileno())
    temporary.replace(path)


def probe(argv, cwd=None):
    try:
        p = subprocess.run(argv, cwd=cwd, text=True, capture_output=True, timeout=8)
        return {'argv': argv, 'exit_code': p.returncode, 'stdout': p.stdout, 'stderr': p.stderr}
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {'argv': argv, 'exit_code': None, 'stdout': '', 'stderr': repr(exc)}


def environment(repo):
    sha = probe(['git', 'rev-parse', 'HEAD'], repo)
    status = probe(['git', 'status', '--porcelain', '--untracked-files=all'], repo)
    if sha['exit_code'] != 0 or status['exit_code'] != 0:
        raise RuntimeError('A readable Git checkout is required')
    gpu = probe(['nvidia-smi', '--query-gpu=name,driver_version,memory.total', '--format=csv,noheader'])
    ram = None
    try:
        ram = os.sysconf('SC_PHYS_PAGES') * os.sysconf('SC_PAGE_SIZE')
    except (ValueError, OSError):
        ram_probe = probe(['sysctl', '-n', 'hw.memsize'])
        if ram_probe['exit_code'] == 0:
            ram = int(ram_probe['stdout'])
    return {'git_sha': sha['stdout'].strip(), 'git_status_porcelain': status['stdout'],
            'git_probes': [sha, status], 'pip_freeze': probe([sys.executable, '-m', 'pip', 'freeze']),
            'hardware': {'gpu': gpu['stdout'].strip() or 'unavailable', 'gpu_probe': gpu,
                         'cuda_probe': probe(['nvcc', '--version']),
                         'cpu': platform.processor() or platform.machine(),
                         'cpu_count': os.cpu_count(), 'ram_bytes': ram,
                         'platform': platform.platform(), 'hostname': socket.gethostname()},
            'python': sys.version, 'executable': sys.executable}


def seed_runtime(config):
    """Seed only requested libraries; fixture does not import torch."""
    seeds, enabled = config['seeds'], config['runtime']['seed_libraries']
    applied = {}
    if 'python' in enabled:
        random.seed(seeds['python'])
        applied['python'] = seeds['python']
    if 'numpy' in enabled:
        import numpy as np
        np.random.seed(seeds['numpy'])
        applied['numpy'] = seeds['numpy']
    if 'torch' in enabled:
        import torch
        torch.manual_seed(seeds['torch'])
        torch.cuda.manual_seed_all(seeds['cuda'])
        torch.use_deterministic_algorithms(config['runtime']['deterministic_algorithms'])
        torch.backends.cudnn.benchmark = config['runtime']['cudnn_benchmark']
        applied.update(torch=seeds['torch'], cuda=seeds['cuda'], torch_cuda=torch.version.cuda)
    return {'applied': applied, 'declared': seeds,
            'worker_policy': 'Runner must seed each worker from declared dataloader_workers; no implicit reseeding',
            'degradation_policy': 'Runner must construct local RNG from degradation seed and record derived item seeds'}


@contextlib.contextmanager
def registry_lock(root):
    with (root/'.registry.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)


def append_registry(root, row):
    """Never rewrite earlier bytes. Lock protects concurrent processes."""
    with registry_lock(root):
        path = root/'registry.csv'
        exists = path.exists() and path.stat().st_size > 0
        if exists:
            with path.open(newline='') as handle:
                reader = csv.DictReader(handle)
                if reader.fieldnames != REGISTRY_FIELDS:
                    raise ValueError('Registry schema mismatch; migration must not rewrite history')
                for old in reader:
                    if old['run_id'] == row['run_id']:
                        if old['config_hash'] == row['config_hash'] and old['status'] == row['status']:
                            return  # Recovery after summary+append but before receipt marker.
                        raise ValueError('Conflicting duplicate run ID')
        with path.open('a', newline='') as handle:
            writer = csv.DictWriter(handle, fieldnames=REGISTRY_FIELDS)
            if not exists:
                writer.writeheader()
            writer.writerow(row)
            handle.flush()
            os.fsync(handle.fileno())


def registry_row(meta, summary, path):
    config = meta['config']
    return dict(run_id=meta['run_id'], parent_run_id=meta['parent_run_id'],
                purpose=meta['purpose'], direction=meta['direction'], git_sha=meta['git_sha'],
                config_hash=meta['config_sha256'], seed=config['seeds']['python'],
                dataset=config['dataset'], split=config['split'], model=config['model'],
                **{'cfg.'+k: canonical(v) for k, v in flatten(config).items()},
                primary_metric=summary.get('primary_metric'), primary_value=summary.get('primary_value'),
                secondary_metrics_json=canonical(summary.get('secondary_metrics', {})),
                status=summary['status'], wall_seconds=summary['wall_seconds'],
                gpu=meta['hardware']['gpu'], started_utc=meta['started_utc'], path=path.name)


def seal_receipt(path, run_id, status):
    files = ['run.json', 'summary.json', 'metrics_step.csv', 'per_item.csv',
             'intermediates.jsonl', 'data_manifest.json']
    hashes = {name: hashlib.sha256((path/name).read_bytes()).hexdigest()
              for name in files if (path/name).exists()}
    write_json(path/'registry_receipt.json', {'run_id': run_id, 'status': status, 'file_sha256': hashes})


class RunLog:
    def __init__(self, repo, config=None, *, purpose='smoke', direction='infrastructure',
                 parent_run_id='', manifest=None, allow_dirty=False, dirty_reason='',
                 argv=None, output_root=None):
        if purpose not in {'smoke', 'baseline', 'ablation', 'hpo', 'confirm'}:
            raise ValueError('Invalid run purpose')
        self.repo = Path(repo).resolve()
        self.root = Path(output_root) if output_root else self.repo/'results/v4'
        self.config = resolve_config(config)
        self.purpose, self.direction, self.parent_run_id = purpose, direction, parent_run_id
        self.manifest = Path(manifest) if manifest else None
        self.allow_dirty, self.dirty_reason = allow_dirty, dirty_reason
        self.argv = list(argv if argv is not None else [sys.executable, *sys.argv])
        self.summary = {}
        self._closed = False
        self._signals = {}

    def __enter__(self):
        self.t0 = time.monotonic()
        started_utc = utc_now()
        self.root.mkdir(parents=True, exist_ok=True)
        env = environment(self.repo)
        digest = config_hash(self.config)
        while True:
            stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
            self.run_id = f'{stamp}-{env["git_sha"][:8]}-{digest[:8]}'
            self.path = self.root/(self.run_id+('-smoke' if self.purpose == 'smoke' else ''))
            try:
                self.path.mkdir()
                break
            except FileExistsError:
                time.sleep(0.02)  # Wait for a real new UTC second; never overwrite.
        self.meta = dict(schema_version=SCHEMA_VERSION, run_id=self.run_id,
                         parent_run_id=self.parent_run_id, purpose=self.purpose,
                         direction=self.direction, started_utc=started_utc, pid=os.getpid(),
                         argv=self.argv, cwd=str(self.repo), config=self.config,
                         config_sha256=digest, allow_dirty=self.allow_dirty,
                         dirty_reason=self.dirty_reason, data_manifest_sha256=None,
                         checkpoint_revision=self.config['runtime']['checkpoint_revision'],
                         checkpoint_sha256=self.config['runtime']['checkpoint_sha256'], **env)
        write_json(self.path/'run.json', self.meta)
        for filename, fields in [('metrics_step.csv', STEP_FIELDS), ('per_item.csv', ITEM_FIELDS)]:
            self._csv(filename, fields, None)
        (self.path/'intermediates.jsonl').touch()
        try:
            if env['git_status_porcelain'] and not (self.allow_dirty and self.dirty_reason.strip()):
                raise RuntimeError('Dirty tree refused: use --allow-dirty with a nonempty reason')
            if self.allow_dirty and not self.dirty_reason.strip():
                raise ValueError('--allow-dirty requires a reason')
            if self.manifest is None:
                raise ValueError('A data manifest is mandatory, including for fixtures')
            body = self.manifest.read_bytes()
            self.meta['data_manifest_original_path'] = str(self.manifest.resolve())
            self.meta['data_manifest_sha256'] = hashlib.sha256(body).hexdigest()
            (self.path/'data_manifest.json').write_bytes(body)
            external = []
            for file in self.config['runtime']['external_configs']:
                file = Path(file)
                external.append({'path': str(file), 'sha256': hashlib.sha256(file.read_bytes()).hexdigest(),
                                 'content': file.read_text()})
            self.meta['external_configs_resolved'] = external
            if self.purpose != 'smoke':
                revision = self.meta['checkpoint_revision']
                if revision in {'main', 'latest', 'fixture-no-checkpoint', ''} or not self.meta['checkpoint_sha256']:
                    raise ValueError('Real runs require an immutable checkpoint revision and SHA256')
            self.meta['seed_application'] = seed_runtime(self.config)
            write_json(self.path/'run.json', self.meta)
            if threading.current_thread() is threading.main_thread():
                for sig in (signal.SIGTERM, signal.SIGINT):
                    self._signals[sig] = signal.signal(sig, self._signal)
            return self
        except BaseException:
            self.finish('failed', traceback.format_exc())
            raise

    def _signal(self, signum, frame):
        raise SystemExit(128 + signum)

    def _csv(self, filename, fields, row):
        with (self.path/filename).open('a', newline='') as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            if row is None:
                writer.writeheader()
            else:
                canonical(row)  # Forbid NaN/Inf before writing a partial record.
                writer.writerow(row)
            handle.flush()
            os.fsync(handle.fileno())

    def step(self, *, step, epoch, train_loss, val_metric, learning_rate,
             grad_norm, gpu_memory_bytes, metrics=None):
        self._csv('metrics_step.csv', STEP_FIELDS, dict(step=step, epoch=epoch,
                  train_loss=train_loss, val_metric=val_metric, learning_rate=learning_rate,
                  grad_norm=grad_norm, gpu_memory_bytes=gpu_memory_bytes,
                  elapsed_seconds=time.monotonic()-self.t0, metrics_json=canonical(metrics or {})))

    def item(self, *, song_id, clip_id, stem, condition, method, duration_seconds,
             processing_seconds, metrics, intermediates, seed=None,
             input_snr_db_actual=None, rt60_seconds_actual=None,
             rt60_seconds_design=None, codec='none', codec_version=None,
             codec_bitrate_kbps=None):
        if not all([song_id, clip_id, stem, condition, method]) or duration_seconds <= 0:
            raise ValueError('Item identity and positive duration are required')
        if processing_seconds < 0:
            raise ValueError('Nonnegative processing time required')
        row = {key: value for key, value in locals().items() if key in ITEM_FIELDS}
        row.update(metrics_json=canonical(metrics), intermediates_json=canonical(intermediates),
                   rtf=processing_seconds/duration_seconds)
        self._csv('per_item.csv', ITEM_FIELDS, row)

    def event(self, stage, *, parameters, values, item_id=None):
        row = dict(utc=utc_now(), stage=stage, item_id=item_id, parameters=parameters, values=values)
        with (self.path/'intermediates.jsonl').open('a') as handle:
            handle.write(canonical(row)+'\n')
            handle.flush()
            os.fsync(handle.fileno())

    def set_summary(self, *, primary_metric, primary_value, ci95, secondary_metrics=None,
                    aggregation, n_songs, evidence_status='VERIFIED'):
        self.summary = dict(primary_metric=primary_metric, primary_value=primary_value,
                            ci95=ci95, secondary_metrics=secondary_metrics or {},
                            aggregation=aggregation, n_songs=n_songs, evidence_status=evidence_status)
        canonical(self.summary)

    def finish(self, status, error=None):
        if self._closed:
            return
        if status not in {'ok', 'failed', 'killed'}:
            raise ValueError('Invalid terminal status')
        self.summary.update(status=status, traceback=error, ended_utc=utc_now(),
                            wall_seconds=time.monotonic()-self.t0)
        write_json(self.path/'summary.json', self.summary)
        append_registry(self.root, registry_row(self.meta, self.summary, self.path))
        seal_receipt(self.path, self.run_id, status)
        self._closed = True

    def __exit__(self, kind, value, tb):
        try:
            status = 'ok' if kind is None else ('killed' if issubclass(kind, (KeyboardInterrupt, SystemExit)) else 'failed')
            if status == 'ok' and 'primary_value' not in self.summary:
                self.finish('failed', 'Missing explicit summary: no silent empty successful run')
                raise ValueError('Successful runs must set an explicit summary')
            self.finish(status, ''.join(traceback.format_exception(kind, value, tb)) if kind else None)
        finally:
            for sig, previous in self._signals.items():
                signal.signal(sig, previous)
        return False


def recover_killed(root):
    """Recover local dead processes; never declare a running/remote PID killed."""
    root = Path(root)
    recovered = []
    for path in sorted(root.glob('*')):
        if not path.is_dir() or not (path/'run.json').exists() or (path/'registry_receipt.json').exists():
            continue
        meta = json.loads((path/'run.json').read_text())
        if meta['hardware']['hostname'] != socket.gethostname():
            continue
        try:
            os.kill(meta['pid'], 0)
            continue
        except ProcessLookupError:
            pass
        except PermissionError:
            continue
        if (path/'summary.json').exists():
            summary = json.loads((path/'summary.json').read_text())
        else:
            summary = {'status': 'killed', 'primary_value': None, 'wall_seconds': None,
                       'ended_utc': None, 'recovered_utc': utc_now(),
                       'traceback': 'Uncatchable interruption; exact end time and wall time unknown'}
            write_json(path/'summary.json', summary)
        append_registry(root, registry_row(meta, summary, path))
        seal_receipt(path, meta['run_id'], summary['status'])
        recovered.append(meta['run_id'])
    return recovered
