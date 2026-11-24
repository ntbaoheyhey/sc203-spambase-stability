"""K7a private TRAIN proxy interventions after both GPU identity checks pass."""
import csv,json,multiprocessing as mp,os,time
from pathlib import Path
from k0_regeneration_worker import sha,save


def worker(rank,spec,stage_root,runtime,rows,barrier):
    os.environ['CUDA_VISIBLE_DEVICES']=str(rank)
    import numpy as np
    import soundfile as sf
    import torch
    from core import Engine,Config,tensor_stats
    from runlog import append_run
    from stitch_adapter import infer_geometry,equal_power_stitch
    torch.set_num_threads(2)
    out=Path('stitch-inference');indexed={r['id']:r for r in rows}
    engine=Engine(Path(runtime)/'runtime','configs/tangoflux_config.yaml',str(out/'RUN_REGISTRY.csv'),spec)
    engine.load();mine=spec['source_ids'][rank::2]
    arms_to_run=spec['plan']['arms'] if spec.get('phase')=='scale' else ['O','L10','L5','L15','N10','E10']
    def assemble(sid):
        pins=[r for r in spec['cohort']['long_proxy_rows'] if r['source_id']==sid]
        assert len(pins)==3 and len({r['id'] for r in pins})==3
        seq={}
        for role in ['C','X']:
            pieces=[]
            for pin in pins:
                item=indexed[pin['id']];path=Path(stage_root)/item[role+'_file']
                assert sha(path)==item[role+'_sha256']
                wave,rate=sf.read(path,dtype='float32',always_2d=True)
                assert wave.shape==(1323000,2) and rate==44100 and np.isfinite(wave).all()
                pieces.append(wave)
            seq[role]=np.concatenate(pieces)
        return dict(indexed[pins[0]['id']],id=sid+'-long-proxy'),pins,seq
    identity_start=time.perf_counter();first,_,seq=assemble(mine[0]);audio=torch.from_numpy(seq['X'].T.copy())
    config=Config.preset('EXACT',stitch='fix',vae_batch_size=1)
    direct,base=engine.infer(audio,first,config)
    adapted,trace=infer_geometry(engine,audio,first,config,'L10')
    identity=dict(worker=rank,source_id=mine[0],all_pass=bool(torch.equal(direct,adapted)) and trace['method_restored'] and trace['geometry_restored'],
        max_abs_difference=float((direct-adapted).abs().max()),run_ids=[base['run_id'],trace['run_id']],
        wall_s=time.perf_counter()-identity_start,scope='Pristine corrected engine versus L10 adapter, same assembled 90 s input')
    save(out/f'identity-worker{rank}.json',identity);assert identity['all_pass']
    del direct,adapted,audio,seq
    barrier.wait(timeout=1200);results=[]
    for sid in mine:
        begin=time.perf_counter();item,pins,seq=assemble(sid)
        folder=out/'audio'/sid;folder.mkdir(parents=True)
        for role in ['C','X']:sf.write(folder/(role+'.wav'),seq[role],44100,subtype='FLOAT')
        assembly_s=time.perf_counter()-begin;audio=torch.from_numpy(seq['X'].T.copy());arms={}
        for arm in [a for a in arms_to_run if a!='E10']:
            config=Config.preset('OFFICIAL' if arm=='O' else 'EXACT',stitch='official' if arm=='O' else 'fix',save_chunks=arm=='L10',vae_batch_size=1)
            if arm=='O':wave,record=engine.infer(audio,item,config)
            else:wave,record=infer_geometry(engine,audio,item,config,arm,folder/'L10-chunks' if arm=='L10' else None)
            assert record['decoded_frames']==[1320960]*record['n_chunks']
            assert wave.shape==(1,2,3969000) and torch.isfinite(wave).all()
            assert all(b<=a+n for a,b,n in zip(record['starts'],record['starts'][1:],record['decoded_frames']))
            valid_stop=min(3969000,record['stitched_frames'] if arm=='O' else record['starts'][-1]+record['decoded_frames'][-1])
            path=folder/(arm+'.wav');export=time.perf_counter();sf.write(path,wave[0].T.numpy(),44100,subtype='FLOAT')
            record.update(export_s=time.perf_counter()-export,arm=arm,source_id=sid,valid_support=[0,valid_stop],output_stats=tensor_stats(wave))
            record['pipeline_s_including_export']=record['wall_s']+record['export_s']
            record['runtime_scope']='Inference, carry, stitch, optional L10 chunk IO, final export; model load and common input assembly reported separately'
            arms[arm]=dict(file=str(path.relative_to(out)),sha256=sha(path),record=record)
        if 'E10' in arms_to_run:
            begin=time.perf_counter();chunks=[]
            for i in range(arms['L10']['record']['n_chunks']):
                wave,rate=sf.read(folder/'L10-chunks'/f'chunk_{i}.wav',dtype='float32',always_2d=True)
                assert wave.shape==(1320960,2) and rate==44100
                chunks.append(torch.from_numpy(wave.T.copy())[None])
            equal=equal_power_stitch(chunks,arms['L10']['record']['starts'],3969000)
            assert torch.isfinite(equal).all()
            path=folder/'E10.wav';sf.write(path,equal[0].T.numpy(),44100,subtype='FLOAT');elapsed=time.perf_counter()-begin
            rid=append_run(out/'RUN_REGISTRY.csv',spec,Config.preset('EXACT',stitch='fix',vae_batch_size=1),item,elapsed,
                dict(operation='K7_equal_power_same_chunks',source_id=sid,arm='E10',parent_run_id=arms['L10']['record']['run_id'],extra_inference_calls=0))
            arms['E10']=dict(file=str(path.relative_to(out)),sha256=sha(path),record=dict(run_id=rid,arm='E10',source_id=sid,
                parent_run_id=arms['L10']['record']['run_id'],restitch_io_s=elapsed,extra_inference_calls=0,
                pipeline_s_including_export=arms['L10']['record']['pipeline_s_including_export']+elapsed,
                valid_support=arms['L10']['record']['valid_support'],starts=arms['L10']['record']['starts'],
                decoded_frames=arms['L10']['record']['decoded_frames'],n_chunks=arms['L10']['record']['n_chunks'],
                output_stats=tensor_stats(equal),runtime_scope='Full L10 pipeline plus saved-chunk read, equal-power stitch and export'))
        assert set(arms)==set(arms_to_run)
        support=min(r['record']['valid_support'][1] for r in arms.values());assert support==3966960
        record=dict(source_id=sid,item_id=item['id'],item_ids=[p['id'] for p in pins],vocal_class=item['vocal_class'],
            input_groups=[p['group'] for p in pins],prompt=item['prompt'],arms=arms,input_assembly_s=assembly_s,
            common_frames=support,original_frames=3969000,natural_contiguous_90s=False,
            artificial_splices_s=[30,60],excluded_splice_intervals_s=[[29,31],[59,61]],
            files=[dict(path=str(p.relative_to(out)),sha256=sha(p),bytes=p.stat().st_size) for p in sorted(folder.rglob('*.wav'))])
        results.append(record);save(out/'records'/(sid+'.json'),record)
        print('K7_WAVEFORM_PROXY_INFERRED',sid,flush=True)
    save(out/f'worker{rank}.json',dict(rows=results,model_load_s=engine.load_seconds))


def main(spec):
    assert Path('/kaggle/input').exists() and spec['item']=='k7'
    scale=spec.get('phase')=='scale'
    if scale:
        from k7_scale_plan import scale_plan
        assert scale_plan(spec['cohort'],spec['pilot_gate'],spec['scale_part'])==spec['plan']
        assert spec['source_ids']==spec['plan']['source_ids']
    started=time.perf_counter();out=Path('stitch-inference');out.mkdir()
    def find(relative,digest):
        hits=[p for p in Path('/kaggle/input').rglob(relative) if sha(p)==digest]
        assert len(hits)==1;return hits[0]
    stage=find('fresh-stage/result.json',spec['stage_sha256']);staged=json.loads(stage.read_text())
    runtime=find('k0-stage/result.json',spec['runtime_sha256'])
    assert staged['status']=='COMPLETE_FRESH_TRAIN_STAGING' and staged['item']=='k7'
    assert staged['phase']==('scale_proxy' if scale else 'long_proxy')
    if scale:assert staged['scale_part']==spec['scale_part']
    assert staged['n_sources']==16 and staged['n_items']==48 and staged['cohort_sha256']==spec['cohort_sha256']
    assert {r['source_id'] for r in staged['rows']}==set(spec['source_ids'])
    if not scale:assert spec['source_ids']==spec['cohort']['pilot_source_ids']
    for row in staged['rows']:assert row['official_split']=='train'
    for pin in json.loads(runtime.read_text())['assets']:assert sha(runtime.parent/pin['path'])==pin['sha256']
    ctx=mp.get_context('spawn');barrier=ctx.Barrier(2)
    processes=[ctx.Process(target=worker,args=(rank,spec,str(stage.parent),str(runtime.parent),staged['rows'],barrier)) for rank in range(2)]
    for process in processes:process.start()
    for process in processes:process.join()
    assert all(p.exitcode==0 for p in processes),'Retain partial evidence; no automatic retry'
    workers=[json.loads((out/f'worker{rank}.json').read_text()) for rank in range(2)]
    rows=[r for w in workers for r in w['rows']];identities=[json.loads((out/f'identity-worker{rank}.json').read_text()) for rank in range(2)]
    assert len(rows)==16 and {r['source_id'] for r in rows}==set(spec['source_ids'])
    annotations={pin['record']['run_id']:dict(operation='K7_waveform_proxy',source_id=r['source_id'],arm=arm,natural_contiguous_90s=False) for r in rows for arm,pin in r['arms'].items()}
    annotations.update({rid:dict(operation='K7_identity',source_id=r['source_id']) for r in identities for rid in r['run_ids']})
    with (out/'RUN_REGISTRY.csv').open() as stream:
        reader=csv.DictReader(stream);fields=reader.fieldnames;registry=list(reader)
    assert len(registry)==len(annotations)==(36 if scale else 100)
    for row in registry:
        extra=json.loads(row['other_params_json']);extra.update(annotations[row['run_id']]);row['other_params_json']=json.dumps(extra,sort_keys=True)
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(registry)
    elapsed=time.perf_counter()-started
    save(out/'result.json',dict(status='COMPLETE_K7_WAVEFORM_SCALE_PART_INFERENCE' if scale else 'COMPLETE_K7_WAVEFORM_PILOT_INFERENCE',item='k7',phase='scale' if scale else 'pilot',rows=rows,
        n_sources=16,source_ids=spec['source_ids'],identity_checks=identities,model_load_s_by_worker=[w['model_load_s'] for w in workers],
        wall_s=elapsed,gpu_h=2*elapsed/3600,cohort_sha256=spec['cohort_sha256'],stage_sha256=spec['stage_sha256'],
        prerequisite_results=spec['prerequisite_results'],registry_sha256=sha(out/'RUN_REGISTRY.csv'),
        plan=spec.get('plan'),scale_part=spec.get('scale_part'),pilot_gate_sha256=spec.get('pilot_gate_sha256'),
        training_steps=0,official_split='train',quality_verdict='NOT_SCORED',natural_contiguous_90s=False,
        limitation='Three degraded variants of the same interval; not a natural 90 s song'))
