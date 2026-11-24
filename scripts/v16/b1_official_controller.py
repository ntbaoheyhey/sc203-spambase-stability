"""Prospective fixed-test controller. Real gate failure precedes every side effect.

There are no synthetic aliases, alternate cohorts, model overrides or bypass
flags. This entry point is not an authorization to amend the scientific protocol.
The original closed gates currently prevent its numerical path from executing.
"""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import traceback

from common import OUT, artifact, now, put, read, record, redact, sha, stop
from b1_official_plan import require_execution_plan
from b1_authorized_protocol import execution_gate_report

RUN_ROOT = OUT / 'b1-official-fixed'
LOCAL_ROOT = OUT / 'local-only/b1-official-fixed'
THREADS = 2
SEED = 20261108
FIXED_LIMIT = 188341739144
VALIDATION_RESERVE = 16 * 2**30
HEADROOM = 15 * 2**30


def atomic_document(path, value):
    """Durable exclusive JSON, including after a completed pending write."""
    raw = (json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'),
                      allow_nan=False) + '\n').encode()
    if path.exists():
        if path.read_bytes() != raw:
            raise RuntimeError('Immutable controller document differs')
        return
    pending = path.with_name('.pending-' + path.name)
    if pending.exists() and pending.read_bytes() != raw:
        raise RuntimeError('Ambiguous controller document; inspect before retry')
    if not pending.exists():
        with pending.open('xb') as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
    os.link(pending, path)
    fd = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)
    pending.unlink()


def capacity():
    """Retain the committed whole-test bound and validation/headroom reserves."""
    stop()
    used, seen = 0, set()
    for root in (RUN_ROOT, LOCAL_ROOT):
        if root.is_symlink() or not root.resolve().is_relative_to(Path.cwd().resolve()):
            raise RuntimeError('Official output path must stay within the worktree')
        if not root.exists():
            continue
        for path in (root, *root.rglob('*')):
            if path.is_symlink():
                raise RuntimeError('Official output symlink is not allowed')
            st = path.stat()
            identity = (st.st_dev, st.st_ino)
            if identity not in seen:
                used += max(st.st_size, st.st_blocks * 512)
                seen.add(identity)
    free = shutil.disk_usage(Path.cwd()).free
    required = max(0, FIXED_LIMIT-used) + VALIDATION_RESERVE + HEADROOM
    if used > FIXED_LIMIT or free < required:
        raise RuntimeError('Whole fixed-test/validation storage envelope no longer fits')
    return dict(used_fixed_bytes=used, fixed_limit_bytes=FIXED_LIMIT,
                validation_reserve_bytes=VALIDATION_RESERVE, headroom_bytes=HEADROOM,
                free_bytes=free, required_free_bytes=required, cooperative_budget=True)


def committed_source(path):
    path = Path(path)
    raw = path.read_bytes()
    if (raw != subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) or
            raw != subprocess.check_output(['git', 'show', ':' + str(path)])):
        raise RuntimeError('Uncommitted controller dependency: ' + str(path))
    return artifact(path)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     allow_nan=False).encode()).hexdigest()


def prepare():
    """No model import, audio payload, lock, output directory or model download."""
    plan = require_execution_plan('fixed_test')
    if (plan['kind'] != 'fixed_test' or plan['scope'] != 'official_test'
            or plan['aliases_allowed'] or plan['gates']['status'] not in ('PASS', 'PASS_WITH_DISCLOSED_DEVIATIONS')):
        raise RuntimeError('Exact original fixed-test plan and passing gates required')
    branch = subprocess.check_output(['git', 'branch', '--show-current'], text=True).strip()
    if branch != 'research-v5-panel':
        raise RuntimeError('Official work is restricted to research-v5-panel')
    sources = [committed_source('scripts/v16/' + name + '.py') for name in (
        'b1_official_controller', 'b1_official_plan', 'b1_authorized_protocol', 'b1_streaming_render',
        'b1_streaming_scores', 'b1_streaming_campaign', 'b1_clap_runtime',
        'pq_baseline_audit', 'upstream_runtime', 'b1_transfer', 'common')]
    return dict(plan=plan, identity_sha256=plan['identity_sha256'], sources=sources,
                seed=SEED, threads=THREADS, kind='fixed_test', selection=False,
                gates_amended=plan['gates'].get('amendment_accepted', False), paths=dict(receipts=str(RUN_ROOT), audio=str(LOCAL_ROOT)))


def verify_binding(binding):
    stop()
    gates = execution_gate_report()
    if gates['status'] not in ('PASS', 'PASS_WITH_DISCLOSED_DEVIATIONS') or gates != binding['plan']['gates']:
        raise RuntimeError('Scientific gate evidence changed during the run')
    for pin in binding['sources']:
        if artifact(pin['path']) != pin:
            raise RuntimeError('Controller source changed during the run')
    for pin in binding['plan']['manifests']:
        if artifact(pin['path']) != pin:
            raise RuntimeError('Official metadata changed during the run')


def _numeric_run(binding, maximum_samples):
    """Called only after committed actual gates/identities; no injectable runtime."""
    verify_binding(binding)
    # Torch-first matches the pinned scorer runtime's pool loading order.
    import torch
    from threadpoolctl import threadpool_limits
    from b1_frozen_test import atomic_json
    from b1_streaming_render import StreamingFixedRender
    from b1_streaming_scores import StreamingScores
    from b1_streaming_campaign import StreamingCampaign
    from b1_clap_runtime import load_clap_v2
    from pq_baseline_audit import prepare_model

    limits = threadpool_limits(limits=THREADS)
    torch.set_num_threads(THREADS)
    torch.manual_seed(SEED)
    os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1')
    renderer = engine = campaign = None
    try:
        plan = binding['plan']
        renderer = StreamingFixedRender(LOCAL_ROOT / 'renders', manifest=plan['rows'],
            support_frames=plan['support_frames'], scope='official_test')
        verify_binding(binding)
        predictor, pq = prepare_model()
        clap, clap_pin = load_clap_v2()
        engine = StreamingScores(LOCAL_ROOT / 'scores', renderer=renderer,
            predictor=predictor, pq_coverage=pq, clap=clap, clap_coverage=clap_pin)
        if binding['gates_amended']:
            audited = read(OUT / 'canonical-runtime-audit-v2/runtime.json')
            if (engine.binding['numeric_runtime'] != audited['numeric'] or
                    engine.binding['pq'] != audited['pq'] or engine.binding['clap'] != audited['clap']):
                raise RuntimeError('Scoring runtime differs from canonical pre-experiment audit')
        campaign = StreamingCampaign(LOCAL_ROOT / 'campaign', engine=engine)
        atomic_json(RUN_ROOT / 'runtime.json', dict(scorer=engine.binding,
            renderer=renderer.binding, campaign=campaign.binding, controller_sha256=digest(binding)))
        advanced = []
        def before_sample(sample_id):
            verify_binding(binding)
            capacity()
        def after_sample(sample_id):
            advanced.append(sample_id)
            print(json.dumps(dict(phase='fixed_test', completed_sample=sample_id,
                                  new_completed_this_attempt=len(advanced))), flush=True)
        # Re-entering advance(1) N times rehashed every earlier audio lineage
        # N(N-1)/2 times. One batch is linear, with the same per-sample guards.
        campaign.advance(maximum_samples=maximum_samples,
                         before_sample=before_sample, after_sample=after_sample)
        receipts = list((campaign.directory / 'samples').glob('*.json'))
        complete = len(receipts) == len(plan['rows'])
        tables = None
        if complete:
            verify_binding(binding)
            collected = campaign.collect()
            if collected['samples'] != 1400 or collected['sources'] != 200:
                raise RuntimeError('Full cohort collection changed')
            tables = artifact(campaign.directory / 'tables.json')
        return dict(status='SCORES_COMPLETE_ANALYSIS_PENDING' if complete else 'PARTIAL',
            new_completed_samples=advanced, completed_samples=len(receipts), expected_samples=1400,
            tables=tables, metric_calls=engine.calls, waveform_reads=renderer.audio_reads,
            renders=renderer.renders, scientific_verdict=None, selection_performed=False,
            output_identity=digest(binding), new_gpu_hours=0)
    finally:
        for value in (campaign, engine, renderer):
            if value is not None:
                value.close()
        limits.restore_original_limits()


def run(maximum_samples=1400):
    if type(maximum_samples) is not int or not 1 <= maximum_samples <= 1400:
        raise ValueError('A batch must advance between 1 and 1400 samples in fixed manifest order')
    binding = prepare()  # Must precede every output, numerical import and model load.
    verify_binding(binding)
    storage = capacity()
    RUN_ROOT.mkdir(parents=True, exist_ok=True)
    lock = (RUN_ROOT / '.controller.lock').open('a')
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        pin = RUN_ROOT / 'binding.json'
        if pin.exists():
            if read(pin) != binding:
                raise RuntimeError('Existing fixed-test identity differs; no alternate run allowed')
        else:
            # Atomic receipts are available from stdlib here; no model imported.
            atomic_document(pin, binding)
        attempts = RUN_ROOT / 'attempts'
        attempts.mkdir(exist_ok=True)
        number = len(list(attempts.glob('*/intent.json')))
        dest = attempts / f'{number:04d}'
        dest.mkdir()  # Ambiguous/incomplete attempt allocation cannot be replaced.
        head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
        parameters = dict(maximum_samples=maximum_samples, seed=SEED, threads=THREADS,
                          scope='official_test', fixed_order=True, new_gpu_hours=0)
        ctx = dict(commit_sha=head, script_sha256_at_launch=sha(__file__),
                   phase='official_fixed_attempt_' + str(number), device='cpu', pid=os.getpid(),
                   start=time.monotonic(), cpu_start=time.process_time(), parameters=parameters,
                   receipt=str(dest / 'intent.json'))
        atomic_document(dest / 'intent.json', dict(utc=now(), **{k:ctx[k] for k in (
            'commit_sha', 'script_sha256_at_launch', 'phase', 'device', 'pid', 'parameters')},
            controller=artifact(__file__), binding=artifact(pin), storage=storage,
            resume_policy='Reuse durable granular results; unresolved metric/render intents refuse retries'))
        result = None
        try:
            result = _numeric_run(binding, maximum_samples)
        except BaseException as exc:
            result = dict(status='STOPPED' if isinstance(exc, InterruptedError) else 'FAIL',
                error_type=type(exc).__name__, error=redact(str(exc)),
                traceback=redact(traceback.format_exc()), new_gpu_hours=0,
                scientific_verdict=None, automatic_retry=False)
            raise
        finally:
            result.update(utc=now(), wall_s=time.monotonic()-ctx['start'])
            atomic_document(dest / 'result.json', result)
            record(ctx, 'v16_official_fixed_attempt_' + str(number),
                   [pin, dest / 'result.json'], status=result['status'],
                   split='official_test', seed=SEED)
        return result
    finally:
        fcntl.flock(lock, fcntl.LOCK_UN)
        lock.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--maximum-samples', type=int, default=1400)
    args = parser.parse_args()
    try:
        result = run(args.maximum_samples)
    except (RuntimeError, ValueError, InterruptedError) as exc:
        print(json.dumps(dict(status='REFUSED_OR_FAILED', error=redact(str(exc)),
                              error_type=type(exc).__name__, scientific_verdict=None)), flush=True)
        return 3
    print(json.dumps(result), flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
