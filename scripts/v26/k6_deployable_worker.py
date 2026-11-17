"""Run only new input/self arms after verified TRAIN oracle headroom."""
import csv
import json
import multiprocessing as mp
import os
from pathlib import Path
import time
from k0_regeneration_worker import sha,save


def worker(rank,spec,stage_root,runtime,prior_root,rows,prior_rows,barrier):
    os.environ['CUDA_VISIBLE_DEVICES']=str(rank)
    import soundfile as sf
    import torch
    from core import Engine,Config
    from k6_reference import infer_reference
    torch.set_num_threads(2);out=Path('k6-deployable')
    engine=Engine(Path(runtime)/'runtime','configs/tangoflux_config.yaml',str(out/'RUN_REGISTRY.csv'),spec)
    engine.load();mine=rows[rank::2];prior={r['source_id']:r for r in prior_rows}
    first=mine[0];x,rate=sf.read(Path(stage_root)/first['X_file'],dtype='float32',always_2d=True)
    pin=prior[first['source_id']]['arms']['zero_g1'];saved,sr=sf.read(Path(prior_root)/pin['file'],dtype='float32',always_2d=True)
    assert x.shape==saved.shape==(1323000,2) and sr==rate==44100
    identity_start=time.perf_counter();original=engine.model.inference_flow
    neutral,record=infer_reference(engine,torch.from_numpy(x.T.copy()),first,Config.preset('EXACT'))
    reference=torch.from_numpy(saved.T.copy())[None]
    identity=dict(worker=rank,source_id=first['source_id'],all_pass=bool(torch.equal(neutral,reference)) and engine.model.inference_flow==original,
        max_abs_difference=float((neutral-reference).abs().max()),run_id=record['run_id'],baseline_sha256=pin['sha256'],
        wall_s=time.perf_counter()-identity_start,scope='None hook vs prior saved FLOAT zero_g1; method restored')
    save(out/f'identity-worker{rank}.json',identity);assert identity['all_pass']
    barrier.wait(timeout=600);results=[]
    for item in mine:
        folder=out/'audio'/item['id'];folder.mkdir(parents=True)
        x,rate=sf.read(Path(stage_root)/item['X_file'],dtype='float32',always_2d=True)
        pass1=prior[item['source_id']]['arms']['zero_g1']
        s,sr=sf.read(Path(prior_root)/pass1['file'],dtype='float32',always_2d=True)
        assert x.shape==s.shape==(1323000,2) and rate==sr==44100
        audio=torch.from_numpy(x.T.copy());arms={}
        for condition,guidance in [('input',1.),('input',2.),('self',1.),('self',2.)]:
            arm=condition+'_g'+str(int(guidance));waveform=x if condition=='input' else s
            reference=torch.from_numpy(waveform[:441000].T.copy())
            wave,record=infer_reference(engine,audio,item,Config.preset('EXACT',guidance=guidance),reference,condition)
            assert record['decoded_frames']==[1320960] and engine.model.inference_flow==original
            path=folder/(arm+'.wav');begin=time.perf_counter()
            sf.write(path,wave[0].T.numpy(),rate,subtype='FLOAT');record['export_s']=time.perf_counter()-begin
            record['pass2_pipeline_s_including_export']=record['pipeline_s_including_reference']+record['export_s']
            record['pass1_reused_runtime_s']=pass1['record']['pipeline_s_including_export'] if condition=='self' else 0.
            record['pipeline_s_including_export']=record['pass2_pipeline_s_including_export']+record['pass1_reused_runtime_s']
            record.update(arm=arm,source_id=item['source_id'],clean_reference_access=False,
                reference_waveform_sha256=item['X_sha256'] if condition=='input' else pass1['sha256'],
                reference_frames=[0,441000],parent_pass1_run_id=pass1['record']['run_id'] if condition=='self' else None,
                runtime_scope='Full end-to-end reference method; self includes recorded original zero_g1 pass1 and its export')
            save(out/'records'/(item['id']+'-'+arm+'.json'),record)
            arms[arm]=dict(file=str(path.relative_to(out)),sha256=sha(path),record=record)
        row=dict(item_id=item['id'],source_id=item['source_id'],vocal_class=item['vocal_class'],group=item['group'],
            arms=arms,common_frames=1320960,trim_frames=2040)
        results.append(row);save(out/'records'/(item['id']+'-exports.json'),row)
        print('K6_DEPLOYABLE_INFERRED',item['id'],len(results),flush=True)
    save(out/f'worker{rank}.json',dict(rows=results,model_load_s=engine.load_seconds))


def main(spec):
    assert Path('/kaggle/input').exists() and spec['oracle_next_action']=='RUN_INPUT_SELF_REF_PILOT'
    started=time.perf_counter();out=Path('k6-deployable');out.mkdir()
    def find(relative,digest):
        hits=[p for p in Path('/kaggle/input').rglob(relative) if sha(p)==digest]
        assert len(hits)==1;return hits[0]
    stage=find('fresh-stage/result.json',spec['stage_sha256']);staged=json.loads(stage.read_text())
    runtime=find('k0-stage/result.json',spec['runtime_sha256'])
    oracle=find('k6-oracle/result.json',spec['oracle_sha256']);prior=json.loads(oracle.read_text())
    assert staged['status']=='COMPLETE_FRESH_TRAIN_STAGING' and staged['item']=='k6'
    assert staged['phase']=='pilot' and staged['cohort_sha256']==spec['cohort_sha256']
    assert [r['source_id'] for r in staged['rows']]==spec['source_ids']
    assert prior['status']=='COMPLETE_K6_ORACLE_PILOT_INFERENCE' and prior['n_sources']==16
    assert prior['cohort_sha256']==spec['cohort_sha256'] and prior['source_ids']==spec['source_ids']
    assert len(prior['identity_checks'])==2 and all(r['all_pass'] for r in prior['identity_checks'])
    for row in staged['rows']:assert row['official_split']=='train' and sha(stage.parent/row['X_file'])==row['X_sha256']
    for row in prior['rows']:
        pin=row['arms']['zero_g1'];assert sha(oracle.parent/pin['file'])==pin['sha256']
    for pin in json.loads(runtime.read_text())['assets']:assert sha(runtime.parent/pin['path'])==pin['sha256']
    ctx=mp.get_context('spawn');barrier=ctx.Barrier(2)
    processes=[ctx.Process(target=worker,args=(rank,spec,str(stage.parent),str(runtime.parent),str(oracle.parent),staged['rows'],prior['rows'],barrier)) for rank in range(2)]
    for process in processes:process.start()
    for process in processes:process.join()
    assert all(p.exitcode==0 for p in processes),'Retain partial evidence; no automatic retry'
    workers=[json.loads((out/f'worker{rank}.json').read_text()) for rank in range(2)]
    rows=[row for w in workers for row in w['rows']]
    assert len(rows)==16 and {r['source_id'] for r in rows}==set(spec['source_ids'])
    identities=[json.loads((out/f'identity-worker{rank}.json').read_text()) for rank in range(2)]
    annotations={p['record']['run_id']:dict(operation='K6_deployable_reference',source_id=r['source_id'],arm=a,
        parent_pass1_run_id=p['record']['parent_pass1_run_id'],reference_waveform_sha256=p['record']['reference_waveform_sha256'])
        for r in rows for a,p in r['arms'].items()}
    annotations.update({r['run_id']:dict(operation='K6_deployable_identity',source_id=r['source_id']) for r in identities})
    with (out/'RUN_REGISTRY.csv').open() as stream:
        reader=csv.DictReader(stream);fields=reader.fieldnames;registry=list(reader)
    assert len(registry)==len(annotations)==66
    for row in registry:
        extra=json.loads(row['other_params_json']);extra.update(annotations[row['run_id']]);row['other_params_json']=json.dumps(extra,sort_keys=True)
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(registry)
    elapsed=time.perf_counter()-started
    save(out/'result.json',dict(status='COMPLETE_K6_DEPLOYABLE_PILOT_INFERENCE',item='k6',phase='deployable-pilot',
        rows=rows,n_sources=16,n_items=16,source_ids=spec['source_ids'],arms_per_source=4,identity_checks=identities,
        model_load_s_by_worker=[w['model_load_s'] for w in workers],wall_s=elapsed,gpu_h=2*elapsed/3600,
        cohort_sha256=spec['cohort_sha256'],stage_sha256=spec['stage_sha256'],oracle_sha256=spec['oracle_sha256'],
        oracle_gate_sha256=spec['oracle_gate_sha256'],registry_sha256=sha(out/'RUN_REGISTRY.csv'),
        training_steps=0,official_split='train',clean_reference_access=False,quality_verdict='NOT_SCORED'))
