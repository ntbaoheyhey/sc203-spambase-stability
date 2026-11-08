"""Check bounded progress and crash recovery using completed generated scores.

No official waveform is opened; no model, metric or transform may execute.
The inherited two-identity cache is only a software fixture, not research data.
"""
from common import *
import traceback
import torch
from threadpoolctl import threadpool_limits
from b1_streaming_render import StreamingFixedRender
from b1_streaming_scores import StreamingScores
from b1_streaming_campaign import StreamingCampaign
from recover_streaming_score_order import NeverPredict, never_embed


class CountedCampaign(StreamingCampaign):
    def __init__(self, *args, **kwargs):
        self.visits = []
        super().__init__(*args, **kwargs)

    def _sample(self, row, record):
        self.visits.append(row['sample_id'])
        return super()._sample(row, record)


def main():
    phase = 'campaign-batching-audit'
    ctx = launch(phase, __file__, parameters=dict(
        official_audio_reads=0, new_model_calls=0, new_metric_calls=0,
        new_gpu_hours=0, scope='completed_generated_fixture_only'))
    dest = OUT / phase
    dest.mkdir()
    local = OUT / 'local-only' / phase
    local.mkdir()
    pins = [artifact('scripts/v16/' + n + '.py') for n in (
        'b1_streaming_campaign', 'b1_official_controller', 'audit_campaign_batching')]
    fixture = read(OUT / 'b1-streaming-score-controls/fixture.json')
    rows = fixture['rows']
    old = read(OUT / 'local-only/b1-streaming-score-controls/scores/binding.json')
    put(dest / 'intent.json', dict(utc=now(), parameters=ctx['parameters'], sources=pins,
        inherited_cache=artifact(OUT / 'streaming-score-order-recovery/result.json')))
    checks, events = [], []
    renderer = engine = campaign = None
    result = {}
    limits = threadpool_limits(limits=2)
    torch.set_num_threads(2)

    def check(name, value):
        checks.append(dict(name=name, passed=bool(value)))
        if not value:
            raise AssertionError(name)

    def block_before(sid):
        events.append(('blocked_before', sid))
        raise InterruptedError('Controlled pre-sample interruption')

    def stop_after(sid):
        events.append(('stopped_after', sid))
        path = campaign.directory / 'samples' / (hash_value(sid) + '.json')
        check('record_durable_before_notification', path.exists())
        raise InterruptedError('Controlled post-publication interruption')

    try:
        # Preserve inherited provenance before the scheduling-only change.
        prior = read(OUT / 'official-controller-refusal-audit/intent.json')
        saved = OUT / 'official-controller-refusal-audit/controller_at_pass.py'
        check('inherited_controller_source_preserved', sha(saved) == prior['sources'][0]['sha256'])
        renderer = StreamingFixedRender(OUT / 'local-only/b1-streaming-score-controls/renders',
            manifest=rows, support_frames=1320960, scope='synthetic')
        engine = StreamingScores(OUT / 'local-only/b1-streaming-score-order-recovery/scores',
            renderer=renderer, predictor=NeverPredict(), pq_coverage=old['pq'],
            clap=never_embed, clap_coverage=old['clap'])
        campaign = CountedCampaign(local / 'campaign', engine=engine)
        try:
            campaign.advance(2, before_sample=block_before)
        except InterruptedError:
            pass
        check('pre_sample_interruption_has_no_durable_sample',
              not list((campaign.directory / 'samples').glob('*.json')))
        check('pre_sample_interruption_does_not_visit_lineage', campaign.visits == [])
        try:
            campaign.advance(2, before_sample=lambda sid: events.append(('before', sid)),
                             after_sample=stop_after)
        except InterruptedError:
            pass
        check('post_sample_interruption_retains_first_only',
              len(list((campaign.directory / 'samples').glob('*.json'))) == 1)
        first = campaign.directory / 'samples' / (hash_value(rows[0]['sample_id']) + '.json')
        original = first.read_bytes()
        campaign.close()
        campaign = CountedCampaign(local / 'campaign', engine=engine)
        callback_events = []
        advanced = campaign.advance(2,
            before_sample=lambda sid: callback_events.append(('before', sid)),
            after_sample=lambda sid: callback_events.append(('after', sid)))
        check('resume_only_advances_unfinished_sample', advanced == [rows[1]['sample_id']])
        check('resume_checks_each_record_once', campaign.visits == [r['sample_id'] for r in rows])
        check('resume_callbacks_exclude_already_completed_sample',
              callback_events == [('before', rows[1]['sample_id']), ('after', rows[1]['sample_id'])])
        check('durable_first_sample_unchanged', first.read_bytes() == original)
        tables = campaign.collect()
        previous = read(OUT / 'b1-streaming-campaign-controls/tables.json')
        check('scores_and_embeddings_bit_identical',
              tables['scores'] == previous['scores'] and tables['embeddings'] == previous['embeddings'])
        put(dest / 'table_comparison.json', dict(
            scores_sha256=hash_value(tables['scores']), embeddings_sha256=hash_value(tables['embeddings']),
            previous=artifact(OUT / 'b1-streaming-campaign-controls/tables.json'), values_unchanged=True))
        campaign.close()
        # A fresh full batch traverses N records once; callback order is durable.
        campaign = CountedCampaign(local / 'full-batch', engine=engine)
        order = []
        check('full_batch_visits_all_fixed_identities', campaign.advance(2,
            before_sample=lambda sid: order.append(('before', sid)),
            after_sample=lambda sid: order.append(('after', sid))) == [r['sample_id'] for r in rows])
        check('full_batch_lineage_count_is_linear', len(campaign.visits) == len(rows))
        check('per_sample_guards_and_progress_remain_ordered', order == [
            (kind, r['sample_id']) for r in rows for kind in ('before', 'after')])
        run = subprocess.run([sys.executable, 'scripts/v16/b1_official_controller.py'],
                             capture_output=True, text=True)
        refusal = json.loads(run.stdout)
        check('official_default_full_batch_refuses_before_execution', run.returncode == 3 and
              'B1_OFFICIAL_GATE_CLOSED' in refusal['error'])
        check('all_three_original_gate_failures_preserved', all(s in refusal['error'] for s in (
            'Step0', 'external_scalar_parity', 'external_PQ_parity')))
        check('no_official_run_directory_created', all(not p.exists() for p in (
            OUT / 'b1-official-fixed', OUT / 'local-only/b1-official-fixed')))
        check('no_transform_model_or_metric_repeated',
              renderer.renders == 0 and all(v == 0 for v in engine.calls.values()))
        check('source_pins_unchanged', all(artifact(p['path']) == p for p in pins))
        put(dest / 'cli-refusal.json', refusal)
        n = 1400
        redundant = n * (n - 1) // 2
        result = dict(status='PASS_SCHEDULING_AND_RECOVERY_ONLY', checks=checks,
            passed=len(checks), total=len(checks), new_model_calls=0, new_metric_calls=0,
            new_renders=0, official_audio_reads=0, official_scores=0, new_gpu_hours=0,
            eliminated_prior_sample_visits_full_batch=redundant,
            analytical_extra_pcm_hash_bytes_avoided=redundant * 10 * 1320960 * 2 * 2,
            limitation='Two generated identities verify scheduling/recovery, not full-music throughput or official scientific execution.')
    except BaseException as exc:
        result = dict(status='FAIL', checks=checks, passed=sum(c['passed'] for c in checks),
            total=len(checks), error=redact(str(exc)), traceback=redact(traceback.format_exc()),
            official_scores=0, new_gpu_hours=0)
    finally:
        for value in (campaign, engine, renderer):
            if value is not None:
                value.close()
        limits.restore_original_limits()
        result.update(utc=now(), wall_s=time.monotonic()-ctx['start'])
        put(dest / 'result.json', result)
        record(ctx, 'v16_campaign_batching_audit',
            [p for p in dest.iterdir() if p.is_file()], status=result['status'],
            split='generated_fixture_only')
    print(json.dumps({k:v for k,v in result.items() if k not in ('checks', 'traceback')}))
    if result['status'] == 'FAIL':
        raise RuntimeError('Batching audit failed; retain receipts')


if __name__ == '__main__':
    import sys
    from b1_score_cache import hash_value
    main()
