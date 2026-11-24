"""Prospectively registered CPU FAD-CLAP v2 embeddings; no GPU/network/test."""
import sys,importlib.util,importlib.metadata,csv,gc,time
from pathlib import Path
sys.path.insert(0,str(Path('scripts/v12').resolve()))
import independent_learned as old
import numpy as np
import torch
import librosa
spec=importlib.util.spec_from_file_location('v15_common','scripts/v15/common.py');c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)

def main():
    ctx=c.launch('clap-core-repair1','scripts/v15/clap_core_repair1.py',parameters={'threads':2,'seed':15007})
    guard=c.mutex('clap-cpu');slot=c.mutex('heavy-cpu-slot-1');c.stop()
    assert c.read(c.OUT/'prereg-commit.json')['file']['sha256']==c.sha(c.DOCS/'PREREG_v15.md')
    torch.set_num_threads(2);torch.manual_seed(15007);np.random.seed(15007)
    dest=c.OUT/'clap-v2';dest.mkdir(exist_ok=True)
    pin=next(r for r in c.read(old.CONT/'metric-download-complete.json')['models'] if 'clap' in r['repo'])
    checkpoint=Path(pin['data']['path']);assert c.sha(checkpoint)==pin['expected_sha256']
    rows=sorted(c.read(old.OUT/'pilot-rows.json'),key=lambda r:str(r['source_id']))
    previous=list(csv.DictReader((old.OUT/'m4-per-source.csv').open()))
    m3={r['source_id']:float(r['alpha']) for r in previous if r['method']=='M3_selected_OOF'}
    assert set(m3)=={r['source_id'] for r in rows}
    alphas=[0,.25,.5,.75,1,1.25];names=['Copy','alpha_0.25','alpha_0.5','alpha_0.75','SonicMaster','alpha_1.25','M3_selected_OOF','Target']
    subset=sorted(rows,key=lambda r:c.hashlib.sha256((str(r['source_id'])+'v15-clap-independent').encode()).hexdigest())[:7]
    plan={'utc':c.now(),'prereg':c.artifact(c.DOCS/'PREREG_v15.md'),'checkpoint':c.artifact(checkpoint),'sources':[r['source_id'] for r in rows],'methods':names,'independent_sources':[r['source_id'] for r in subset],'dtype':'float32 model; float64 final normalization/mean','crop_samples':480000,'crop_count':3,'batch_size':3,'versions':{n:importlib.metadata.version(n) for n in ['torch','numpy','librosa','soxr','scipy','transformers']},'device':'cpu','historical_p13':'FAIL','network':False,'test_scored':False,'deduplication':'M3 exactly reuses embedding of the identical registered alpha waveform, with receipt; no inference claimed for a duplicate.'}
    c.put(dest/'core-plan.json',plan)
    score,coverage=old.load_clap(checkpoint);c.put(dest/'model-coverage.json',coverage)
    all_embeddings=[];receipts=[]
    for row in rows:
        c.stop();start=time.monotonic();cpu=time.process_time()
        inp,base,target=old.waves(row);emb=[];waves=[]
        for alpha in alphas:
            wave,prior=old.candidate(inp,base,alpha,row)
            mono=librosa.resample(wave.astype(np.float32).mean(0),orig_sr=44100,target_sr=48000,res_type='soxr_hq')
            value=score(mono);assert value.shape==(512,) and np.isfinite(value).all()
            emb.append(value);waves.append({'alpha':alpha,'prior':c.artifact(prior),'wave_sha256':c.read(prior)['audio_npy_sha256']})
        emb.append(emb[alphas.index(m3[row['source_id']])].copy())
        mono=librosa.resample(target.astype(np.float32).mean(0),orig_sr=44100,target_sr=48000,res_type='soxr_hq')
        emb.append(score(mono));array=np.stack(emb);path=dest/(row['id']+'-cpu.npy')
        with path.open('xb') as f:np.save(f,array,allow_pickle=False)
        receipt={'utc':c.now(),'source_id':row['source_id'],'id':row['id'],'embedding':c.artifact(path),'methods':names,'m3_alpha':m3[row['source_id']],'waves':waves,'wall_s':time.monotonic()-start,'cpu_s':time.process_time()-cpu,'unique_waveforms_computed':7,'source_split':'v5_validation64'}
        rp=dest/(row['id']+'-receipt.json');c.put(rp,receipt);receipts.append(c.artifact(rp));all_embeddings.append(array)
        print('CPU CLAP',len(all_embeddings),'/64',row['id'],'wall',round(receipt['wall_s'],2),flush=True)
    final=dest/'core-embeddings.npz'
    with final.open('xb') as f:np.savez_compressed(f,embeddings=np.array(all_embeddings),source_ids=np.array([r['source_id'] for r in rows]),methods=np.array(names))
    result={'utc':c.now(),'status':'complete','sources':64,'system_rows':8,'unique_waveforms_computed':448,'array_shape':[64,8,512],'embedding':c.artifact(final),'receipts':receipts,'wall_s':time.monotonic()-ctx['start'],'cpu_s':time.process_time()-ctx['cpu_start'],'P13v2':'pending different implementation','historical_P13':'FAIL','scope':'same validation64; descriptive; no test or selection'}
    c.put(dest/'core-result.json',result);c.record(ctx,'v15_clap_core_repair1',[dest/'core-result.json',dest/'core-plan.json',final],status='complete')
    print('CORE COMPLETE',result['wall_s'],flush=True)
if __name__=='__main__':main()
