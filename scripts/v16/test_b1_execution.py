"""Generated-audio integration: actual WAV renders and upstream scalar/PQ calls."""
from common import *
import copy
import traceback
import numpy as np
import torch
from threadpoolctl import threadpool_limits
from b1_execution import SyntheticExecution, write_pcm
from b1_frozen_test import atomic_json
from b1_score_cache import hash_value
from b1_selection_transform import SelectionConfig
from pq_baseline_audit import prepare_model
from upstream_runtime import MEL


def main():
    ctx = launch('b1-file-execution-controls', __file__, parameters=dict(
        seed=20261108, samples=2, frames=131072, threads=2, scope='synthetic_only',
        actual_upstream_metrics=True, actual_Audiobox_PQ=True,
        official_audio_read=False, real_trials=0, external_parity_claim=False))
    dest = OUT/'b1-file-execution-controls'
    dest.mkdir()
    local = OUT/'local-only/b1-file-execution-controls'
    local.mkdir()
    guard = mutex('b1-file-execution-controls')
    limits = threadpool_limits(limits=2)
    torch.set_num_threads(2)
    torch.manual_seed(20261108)
    os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1')
    put(dest/'intent.json', dict(utc=now(), parameters=ctx['parameters'],
        implementation=artifact('scripts/v16/b1_execution.py'),
        score_contract=artifact('scripts/v16/b1_score_cache.py'),
        fixture_origin='Deterministic tones, noise and envelopes; no dataset, VAE or SonicMaster inference'))
    checks = []
    engine = None
    result = {}
    def check(name, condition):
        checks.append(dict(name=name, passed=bool(condition)))
    def reject(name, fn):
        try:
            fn()
            ok = False
        except (ValueError, RuntimeError, BlockingIOError, FileExistsError):
            ok = True
        check(name, ok)
    try:
        rows, paths, pins = [], {}, {}
        rng = np.random.default_rng(20261108)
        frames = ctx['parameters']['frames']
        t = np.arange(frames)/44100
        for i, label in enumerate(['dark','comp']):
            sid = 'synthetic-audio-'+str(i)
            rows.append(dict(sample_id=sid, source_id='synthetic-source-'+str(i),
                official_split='synthetic', attributes=[label]))
            envelope = .6+.3*np.sin(2*np.pi*(2+i)*t)
            x = np.stack([envelope*(.2*np.sin(2*np.pi*(240+50*i)*t+phase)+
                .07*np.sin(2*np.pi*(3000+250*i)*t)) for phase in (0., .27)], axis=1)
            x += rng.normal(0,.006,x.shape)
            v = .45*x+.1*np.roll(x,1,axis=0)
            s = .8*np.roll(v,3,axis=0)+.01*np.tanh(5*x)
            c = .9*x+np.stack([.025*np.sin(2*np.pi*6000*t+phase) for phase in (0.,.4)],axis=1)
            paths[sid], pins[sid] = {}, {}
            for branch, wave in dict(X=x,V=v,S=s,C=c).items():
                path = local/'inputs'/(sid+'-'+branch+'.wav')
                write_pcm(path, wave)
                paths[sid][branch] = str(path)
                pins[sid][branch] = sha(path)
        put(dest/'fixture.json', dict(rows=rows, paths=paths, input_pins=pins, generator=artifact(__file__)))
        predictor, coverage = prepare_model()
        put(dest/'model-coverage.json', coverage)
        kwargs = dict(rows=rows, paths=paths, input_pins=pins, predictor=predictor,
            model_coverage=coverage, support_frames=frames, scope='synthetic')
        reject('official_scope_rejected_before_directory_creation',
            lambda: SyntheticExecution(local/'never-official', **dict(kwargs,scope='official_val')))
        check('official_rejection_created_nothing', not (local/'never-official').exists())
        engine = SyntheticExecution(local/'execution', **kwargs)
        reject('second_writer_rejected', lambda: SyntheticExecution(local/'execution', **kwargs))
        config0 = SelectionConfig('route',0.,1,1,30)
        identity, identity_evidence = engine.bundle(config0)
        check('identity_uses_four_actual_calls', engine.metric_calls == 4)
        check('alpha_zero_scores_equal_S', all(identity['scores'][b] == identity['scores']['S'] for b in ('B1-0','B1-C')))
        check('alpha_zero_PCM_hashes_equal_S', all(identity['receipts'][b][r['sample_id']]['render']['pcm_sha256'] ==
            identity['receipts']['S'][r['sample_id']]['render']['pcm_sha256'] for b in ('B1-0','B1-C') for r in rows))
        config = SelectionConfig('route',.5,3,5,10)
        bundle, execution = engine.bundle(config)
        check('two_transfers_add_four_actual_calls', engine.metric_calls == 8)
        check('all_cache_rows_bind_executed_files', len(execution['executions']) == 8 and
            all(artifact(e['metric']['path']) == e['metric'] for e in execution['executions']))
        check('external_parity_not_claimed', execution['external_parity_verified'] is False and
            execution['validation']['external_execution_verified'] is False)
        put(dest/'identity-bundle.json', identity)
        put(dest/'candidate-bundle.json', bundle)
        put(dest/'execution-index.json', execution)
        put(dest/'runtime-binding.json', engine.binding)
        # Independently use the unchanged upstream file-reader path for one
        # newly rendered candidate; no fake score callback is involved.
        sid = rows[0]['sample_id']
        wav, _ = engine.waveform(sid,'B1-C',config)
        a, b = MEL['get_log_mel'](str(wav)), MEL['get_log_mel'](paths[sid]['C'])
        expected = dict(ssim=float(MEL['compute_ssim'](a,b)), kl=float(MEL['compute_kl'](a,b)))
        check('rendered_file_upstream_scalar_matches_receipt',
            all(bundle['scores']['B1-C'][sid][k] == value for k,value in expected.items()))
        direct = predictor.forward([dict(path=str(wav))])[0]
        check('rendered_file_PQ_repeat_matches_receipt', bundle['scores']['B1-C'][sid]['pq'] == direct['PQ'])
        # Simulate a process exit after a durable score but before completion.
        metric_path = Path(execution['executions'][-1]['metric']['path'])
        completion = metric_path.with_name('complete.json')
        completion.unlink()
        engine.close()
        engine = SyntheticExecution(local/'execution', **kwargs)
        resumed, resumed_evidence = engine.bundle(config)
        check('resume_reuses_all_scores', resumed == bundle and engine.metric_calls == 0)
        check('durable_result_completes_without_scorer', completion.exists() and
            all(not e['metric_called'] for e in resumed_evidence['executions']))
        original = metric_path.read_bytes()
        modified = read(metric_path)
        modified['scores']['pq'] += 1
        metric_path.write_text(json.dumps(modified))
        reject('completed_metric_tamper_rejected', lambda: engine.bundle(config))
        check('tamper_does_not_rescore', engine.metric_calls == 0)
        metric_path.write_bytes(original)
        original_input = Path(paths[sid]['X']).read_bytes()
        Path(paths[sid]['X']).write_bytes(original_input+b'fixture-tamper')
        reject('input_hash_tamper_rejected', lambda: engine.bundle(config))
        Path(paths[sid]['X']).write_bytes(original_input)
        # A declared but unsaved metric is ambiguous even with deterministic
        # CPU settings. The engine must refuse a second invocation.
        other = SelectionConfig('route',.75,3,5,10)
        pending_wav, _ = engine.waveform(sid,'B1-0',other)
        request = dict(audio=sha(pending_wav),clean=pins[sid]['C'],attributes=rows[0]['attributes'],
            runtime=hash_value(engine.runtime))
        pending = engine.directory/'metrics'/hash_value(request)
        pending.mkdir()
        atomic_json(pending/'intent.json',dict(utc=now(),request=request,synthetic_interruption_fixture=True))
        reject('ambiguous_metric_intent_rejected',lambda: engine.bundle(other))
        check('ambiguous_metric_never_reinvoked',engine.metric_calls == 0 and not (pending/'result.json').exists())
        result = dict(status='PASS' if all(c['passed'] for c in checks) else 'FAIL',
            total=len(checks),passed=sum(c['passed'] for c in checks),checks=checks,
            unique_scalar_and_PQ_calls=8,additional_direct_PQ_repeat_calls=1,
            synthetic_sources=2,synthetic_configurations=2,actual_rendering_and_metrics=True,
            real_trials=0,official_audio_read=False,new_inference_GPU_hours=0,external_parity_verified=False,
            limitation='Generated short signals verify execution and recovery only; no scientific method score or official-data authorization.')
    except BaseException as exc:
        result = dict(status='FAIL',total=len(checks),passed=sum(c['passed'] for c in checks),checks=checks,
            error_type=type(exc).__name__,message=redact(str(exc)),traceback=redact(traceback.format_exc()),
            real_trials=0,official_audio_read=False,external_parity_verified=False)
    finally:
        if engine is not None:
            engine.close()
        result.update(utc=now(),wall_s=time.monotonic()-ctx['start'])
        put(dest/'result.json',result)
        record(ctx,'v16_b1_file_execution_controls',[p for p in sorted(dest.iterdir()) if p.is_file()],
            status=result['status'],split='synthetic_generated_audio',seed=20261108)
    print(json.dumps({k:v for k,v in result.items() if k not in ('checks','traceback')}),flush=True)
    assert result['status']=='PASS'


if __name__ == '__main__':
    main()
