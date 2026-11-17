"""Two-arm scale inference, frozen pilot choice, fresh TRAIN sources only."""
import csv,json,multiprocessing as mp,os,time
from pathlib import Path
from k0_regeneration_worker import sha,save


def worker(rank,spec,stage_root,runtime,rows,barrier):
    os.environ['CUDA_VISIBLE_DEVICES']=str(rank)
    import soundfile as sf
    import torch
    from core import Engine,Config
    torch.set_num_threads(2)
    out=Path('heldout-inference');item_name=spec['item'];plan=spec['plan']
    engine=Engine(Path(runtime)/'runtime','configs/tangoflux_config.yaml',str(out/'RUN_REGISTRY.csv'),spec)
    engine.load();mine=rows[rank::2]
    # Match the completed pilot config exactly; K6 used the default batch/stitch fields.
    config=Config.preset('EXACT') if item_name=='k6' else Config.preset('EXACT',stitch='fix',vae_batch_size=1)
    ffmpeg=None
    if item_name in ['k2','k3']:
        from boundary_adapters import infer_clamp_policy,infer_padded,ffmpeg_provenance
        if item_name=='k2':
            ffmpeg=ffmpeg_provenance();assert ffmpeg['sha256']==spec['ffmpeg_sha256']
            save(out/f'ffmpeg-worker{rank}.json',ffmpeg)
    if item_name=='k5':
        from schedule_adapter import infer_scheduled
        patch=Path('scheduled_flow_source.txt').read_text()
        assert sha('scheduled_flow_source.txt')==spec['patch_sha256']
    if item_name=='k6':from k6_reference import infer_reference

    def load(item):
        x,rate=sf.read(Path(stage_root)/item['X_file'],dtype='float32',always_2d=True)
        assert x.shape==(1323000,2) and rate==44100
        return torch.from_numpy(x.T.copy())

    def run(audio,item,arm,reference=None):
        if item_name=='k2':return infer_clamp_policy(engine,audio,item,config,arm,ffmpeg)
        if item_name=='k3':return infer_padded(engine,audio,item,config,{'B645':'none','Z646':'zero','R646':'reflect'}[arm])
        if item_name=='k5':return infer_scheduled(engine,audio,item,config,arm,patch)
        if arm=='zero_g1':return infer_reference(engine,audio,item,config)
        condition,guidance=arm.split('_g')
        return infer_reference(engine,audio,item,Config.preset('EXACT',guidance=float(guidance)),reference,condition)

    audio=load(mine[0]);started=time.perf_counter()
    base,base_record=engine.infer(audio,mine[0],config)
    neutral,neutral_record=run(audio,mine[0],plan['baseline'])
    identity=dict(worker=rank,source_id=mine[0]['source_id'],all_pass=bool(torch.equal(base,neutral)),
        max_abs_difference=float((base-neutral).abs().max()),baseline_run_id=base_record['run_id'],
        neutral_run_id=neutral_record['run_id'],wall_s=time.perf_counter()-started,
        scope='Unchanged pilot baseline versus neutral adapter before selected arm on either GPU')
    save(out/f'identity-worker{rank}.json',identity);assert identity['all_pass']
    barrier.wait(timeout=900);results=[]
    for index,item in enumerate(mine):
        audio=load(item);folder=out/'audio'/item['id'];folder.mkdir(parents=True)
        arms={}
        for arm in plan['arms']:
            reference=None
            if item_name=='k6' and arm!=plan['baseline']:
                if arm.startswith('input_'):reference=audio[:,:441000].clone()
                else:
                    prior=arms['zero_g1'];saved,rate=sf.read(out/prior['file'],dtype='float32',always_2d=True)
                    assert rate==44100 and saved.shape==(1323000,2)
                    reference=torch.from_numpy(saved[:441000].T.copy())
            if index==0 and arm==plan['baseline']:wave,record=neutral,neutral_record
            else:wave,record=run(audio,item,arm,reference)
            assert wave.shape==(1,2,1323000) and torch.isfinite(wave).all()
            if item_name=='k3' and arm!='B645':
                assert record['decoded_frames']==[1323008] and record['original_audio_ids_restored']
            else:assert record['decoded_frames']==[1320960]
            if item_name=='k2':assert all(t['post_policy']['whole']['peak']<=1. for t in record['raw_decoder_ranges'])
            path=folder/(arm+'.wav');begin=time.perf_counter();sf.write(path,wave[0].T.numpy(),44100,subtype='FLOAT')
            record.update(export_s=time.perf_counter()-begin,arm=arm,source_id=item['source_id'],selection_half=False)
            pipeline=record.get('pipeline_s_including_reference',record['wall_s'])+record['export_s']
            record['pass1_reused_runtime_s']=0.
            if item_name=='k6' and arm.startswith('self_'):
                prior=arms['zero_g1'];record['pass1_reused_runtime_s']=prior['record']['pipeline_s_including_export']
                record['parent_pass1_run_id']=prior['record']['run_id'];record['reference_waveform_sha256']=prior['sha256']
            elif item_name=='k6' and arm.startswith('input_'):record['reference_waveform_sha256']=item['X_sha256']
            record['pipeline_s_including_export']=pipeline+record['pass1_reused_runtime_s']
            record.update(clean_reference_access=False,pilot_gate_sha256=spec['pilot_gate_sha256'],
                          runtime_scope='Same pilot pipeline; self reference includes full zero_g1 pass1 and export')
            save(out/'records'/(item['id']+'-'+arm+'.json'),record)
            arms[arm]=dict(file=str(path.relative_to(out)),sha256=sha(path),record=record)
        row=dict(item_id=item['id'],source_id=item['source_id'],vocal_class=item['vocal_class'],
                 group=item['group'],stratum=item['stratum'],arms=arms)
        results.append(row);save(out/'records'/(item['id']+'-exports.json'),row)
        print('HELDOUT_SCALE_INFERRED',item_name,spec['scale_part'],item['id'],flush=True)
    save(out/f'worker{rank}.json',dict(rows=results,model_load_s=engine.load_seconds))


def main(spec):
    assert Path('/kaggle/input').exists() and spec['item'] in ['k2','k3','k5','k6']
    from heldout_plan import scale_plan
    plan=scale_plan(spec['cohort'],spec['pilot_gate'],spec['scale_part']);assert plan==spec['plan']
    assert plan['source_ids']==spec['source_ids']
    started=time.perf_counter();out=Path('heldout-inference');out.mkdir()
    def find(relative,digest):
        hits=[p for p in Path('/kaggle/input').rglob(relative) if sha(p)==digest]
        assert len(hits)==1;return hits[0]
    stage=find('fresh-stage/result.json',spec['stage_sha256']);staged=json.loads(stage.read_text())
    runtime=find('k0-stage/result.json',spec['runtime_sha256'])
    assert staged['phase']=='scale' and staged['item']==spec['item'] and staged['scale_part']==spec['scale_part']
    assert staged['cohort_sha256']==spec['cohort_sha256'] and staged['pilot_gate_sha256']==spec['pilot_gate_sha256']
    assert [r['source_id'] for r in staged['rows']]==spec['source_ids'] and staged['n_sources']==16
    for row in staged['rows']:
        assert row['official_split']=='train'
        for role in ['C','X']:assert sha(stage.parent/row[role+'_file'])==row[role+'_sha256']
    for pin in json.loads(runtime.read_text())['assets']:assert sha(runtime.parent/pin['path'])==pin['sha256']
    ctx=mp.get_context('spawn');barrier=ctx.Barrier(2)
    processes=[ctx.Process(target=worker,args=(rank,spec,str(stage.parent),str(runtime.parent),staged['rows'],barrier)) for rank in range(2)]
    for process in processes:process.start()
    for process in processes:process.join()
    assert all(p.exitcode==0 for p in processes),'Retain partial evidence; no automatic retry'
    workers=[json.loads((out/f'worker{rank}.json').read_text()) for rank in range(2)]
    rows=[r for w in workers for r in w['rows']]
    identities=[json.loads((out/f'identity-worker{rank}.json').read_text()) for rank in range(2)]
    assert len(rows)==16 and {r['source_id'] for r in rows}==set(spec['source_ids']) and all(r['all_pass'] for r in identities)
    annotations={a['record']['run_id']:dict(operation='heldout_scale_science',source_id=r['source_id'],arm=arm,
        pilot_gate_sha256=spec['pilot_gate_sha256'],selected_arm=plan['chosen']) for r in rows for arm,a in r['arms'].items()}
    annotations.update({r['baseline_run_id']:dict(operation='heldout_scale_identity',source_id=r['source_id']) for r in identities})
    registry=out/'RUN_REGISTRY.csv'
    with registry.open() as stream:reader=csv.DictReader(stream);fields=reader.fieldnames;logs=list(reader)
    assert len(logs)==len(annotations)==34 and {r['run_id'] for r in logs}==set(annotations)
    for row in logs:
        extra=json.loads(row['other_params_json']);extra.update(annotations[row['run_id']]);row['other_params_json']=json.dumps(extra,sort_keys=True)
    with registry.open('w',newline='') as stream:writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(logs)
    elapsed=time.perf_counter()-started
    save(out/'result.json',dict(status='COMPLETE_HELDOUT_SCALE_PART_INFERENCE',item=spec['item'],phase='scale',
        scale_part=spec['scale_part'],plan=plan,rows=rows,n_sources=16,source_ids=spec['source_ids'],
        arms_per_source=2,identity_checks=identities,model_load_s_by_worker=[w['model_load_s'] for w in workers],
        cohort_sha256=spec['cohort_sha256'],pilot_gate_sha256=spec['pilot_gate_sha256'],stage_sha256=spec['stage_sha256'],
        registry_sha256=sha(registry),wall_s=elapsed,gpu_h=2*elapsed/3600,official_split='train',
        training_steps=0,clean_reference_access=False,verdict='NOT_SCORED'))
