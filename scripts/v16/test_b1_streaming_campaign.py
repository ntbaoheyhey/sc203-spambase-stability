"""Campaign assembly uses completed generated scores only; no model calls."""
from common import *
import copy
import traceback
import torch
from threadpoolctl import threadpool_limits
from b1_streaming_render import StreamingFixedRender
from b1_streaming_scores import StreamingScores
from b1_streaming_campaign import StreamingCampaign
from b1_analysis_contract import index_scores
from b1_score_cache import hash_value
from recover_streaming_score_order import NeverPredict,never_embed


def main():
    ctx=launch('b1-streaming-campaign-controls',__file__,parameters=dict(
        new_model_calls=0,new_gpu_hours=0,official_audio_read=False,synthetic_only=True))
    dest=OUT/'b1-streaming-campaign-controls';dest.mkdir()
    local=OUT/'local-only/b1-streaming-campaign-controls';local.mkdir()
    checks=[];renderer=engine=campaign=None;result={}
    def check(name,v):checks.append(dict(name=name,passed=bool(v)))
    def reject(name,fn):
        try:fn();ok=False
        except (ValueError,RuntimeError,BlockingIOError):ok=True
        check(name,ok)
    limits=threadpool_limits(limits=2);torch.set_num_threads(2)
    fixture=read(OUT/'b1-streaming-score-controls/fixture.json');rows=fixture['rows']
    old=read(OUT/'local-only/b1-streaming-score-controls/scores/binding.json')
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],
        implementation=artifact('scripts/v16/b1_streaming_campaign.py'),
        prior=artifact(OUT/'streaming-score-order-recovery/result.json')))
    try:
        renderer=StreamingFixedRender(OUT/'local-only/b1-streaming-score-controls/renders',manifest=rows,
            support_frames=1320960,scope='synthetic')
        engine=StreamingScores(OUT/'local-only/b1-streaming-score-order-recovery/scores',renderer=renderer,
            predictor=NeverPredict(),pq_coverage=old['pq'],clap=never_embed,clap_coverage=old['clap'])
        campaign=StreamingCampaign(local/'campaign',engine=engine)
        reject('second_campaign_writer_refused',lambda:StreamingCampaign(local/'campaign',engine=engine))
        reject('empty_campaign_cannot_be_reported',campaign.collect)
        check('first_advance_visits_one_sample',campaign.advance()==[rows[0]['sample_id']])
        reject('partial_campaign_cannot_be_reported',campaign.collect)
        check('second_advance_visits_remaining_only',campaign.advance()==[rows[1]['sample_id']])
        tables=campaign.collect();check('complete_tables',len(tables['scores'])==108 and len(tables['embeddings'])==20)
        old_samples=read(OUT/'streaming-score-order-recovery/samples.json')
        check('all_scores_unchanged',index_scores(rows,tables['scores'])==index_scores(rows,[r for s in old_samples for r in s['scores']]))
        check('full_advance_does_not_revisit',campaign.advance(5)==[])
        check('collector_retains_scope_and_no_verdict',tables['scope']=='synthetic' and not tables['method_evidence'])
        campaign.close();campaign=StreamingCampaign(local/'campaign',engine=engine)
        check('reopen_tables_immutable',campaign.collect()==tables and campaign.advance()==[])
        pin=tables['receipts'][0]['scalar'];p=Path(pin['path']);raw=p.read_bytes();changed=read(p);changed['value']['pq']+=1
        p.write_text(json.dumps(changed))
        try:reject('changed_execution_lineage_refused',campaign.collect)
        finally:p.write_bytes(raw)
        path=local/'campaign/samples'/(hash_value(rows[0]['sample_id'])+'.json');raw=path.read_bytes()
        changed=read(path);changed['source_id']='synthetic-wrong';path.write_text(json.dumps(changed))
        try:reject('source_identity_mutation_refused',campaign.collect)
        finally:path.write_bytes(raw)
        # Interrupted outer publication: granular scorer already has durable data.
        backup=local/'retained_campaign_record.json';backup.write_bytes(path.read_bytes());path.unlink()
        check('granular_completed_sample_republishes_without_scorer',campaign.advance()==[rows[0]['sample_id']] and path.read_bytes()==backup.read_bytes())
        check('recovered_full_table_unchanged',campaign.collect()==tables)
        reject('invalid_sample_limit_refused',lambda:campaign.advance(True))
        check('zero_actual_calls_or_renders',all(v==0 for v in engine.calls.values()) and renderer.renders==0)
        put(dest/'tables.json',tables)
        result=dict(status='PASS' if all(c['passed'] for c in checks) else 'FAIL',checks=checks,
            total=len(checks),passed=sum(c['passed'] for c in checks),scalar_rows=108,embedding_vectors=20,
            new_model_calls=0,new_metric_calls=0,new_renders=0,official_audio_read=False,new_gpu_hours=0)
    except BaseException as exc:
        result=dict(status='FAIL',checks=checks,total=len(checks),passed=sum(c['passed'] for c in checks),
            message=redact(str(exc)),traceback=redact(traceback.format_exc()),official_audio_read=False,new_gpu_hours=0)
    finally:
        if campaign is not None:campaign.close()
        if engine is not None:engine.close()
        if renderer is not None:renderer.close()
        result.update(utc=now(),wall_s=time.monotonic()-ctx['start']);put(dest/'result.json',result)
        record(ctx,'v16_b1_streaming_campaign_controls',[p for p in sorted(dest.iterdir()) if p.is_file()],
            status=result['status'],split='generated_synthetic_audio')
    print(json.dumps({k:v for k,v in result.items() if k not in ('checks','traceback')}));assert result['status']=='PASS'


if __name__=='__main__':main()
