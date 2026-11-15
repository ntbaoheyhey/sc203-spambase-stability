# CELL 1
%pip install -q datasets soundfile librosa scipy scikit-image pandas tqdm frechet-audio-distance==0.3.4

# CELL 3
from pathlib import Path
import json, pandas as pd, numpy as np
ROOT = Path('/kaggle/input')
EVAL_DIR = Path('/kaggle/working/sonic_v2_evaluation')
EVAL_DIR.mkdir(parents=True, exist_ok=True)

candidates=[]
for m in ROOT.rglob('manifest_run.jsonl'):
    cfg=m.parent/'run_config.json'
    out=m.parent/'out_final'
    if cfg.exists() and out.is_dir():
        candidates.append((m,cfg,out,len(list(out.glob('*.flac')))))
print('Found candidate runs:')
for i,(m,c,o,n) in enumerate(candidates):
    print(i, 'files=',n, 'folder=',m.parent)
assert candidates, 'Mount Notebook Output có manifest_run.jsonl, run_config.json và out_final trước.'
RUN_INDEX=0  # ĐỔI nếu mount nhiều phiên bản
MANIFEST, CONFIG, OUTPUT_DIR, _=candidates[RUN_INDEX]
cfg=json.loads(CONFIG.read_text())
rows=[json.loads(x) for x in MANIFEST.read_text().splitlines() if x.strip()]
print('Run:',cfg.get('PRESET'), '| quick:',cfg.get('QUICK_TEST'),
      '| N:',cfg.get('N_SAMPLES'),'| save_every:',cfg.get('SAVE_EVERY'))
print('Manifest:',len(rows),'| output:',len(list(OUTPUT_DIR.glob('*.flac'))))


# CELL 4
pairs=[]; missing=[]
for i,r in enumerate(rows):
    sid=str(r['id'])
    stem=Path(r['input']).stem
    output=OUTPUT_DIR/(stem+'.flac')
    if output.exists():
        pairs.append({'manifest_index':i,'id':sid,'stem':stem,
                      'split':r.get('split'),'output_path':str(output)})
    else:
        missing.append(sid)
pair_df=pd.DataFrame(pairs)
assert len(pair_df)>0, 'Không tìm thấy output tương ứng với manifest.'
assert pair_df['id'].is_unique and pair_df['stem'].is_unique, 'ID/stem bị trùng: cần xử lý trước khi chấm.'
expected=sum(i%int(cfg.get('SAVE_EVERY',1))==0 for i in range(len(rows)))
print('Matched:',len(pair_df),'Expected by SAVE_EVERY:',expected,'Missing:',len(missing))
print('Split distribution:',pair_df['split'].value_counts(dropna=False).to_dict())
display(pair_df.head())
pair_df.to_csv(EVAL_DIR/'output_manifest_mapping.csv',index=False)
if len(pair_df)!=expected:
    print('WARNING: số file không đúng kỳ vọng. Kiểm tra lỗi inference hoặc output bị thiếu.')


# CELL 6
from datasets import load_dataset, Audio
import soundfile as sf, io, time
GT_DIR=EVAL_DIR/'ground_truth'
GT_DIR.mkdir(exist_ok=True)
target={r['id']:r['stem'] for r in pairs}
gt_meta_path=EVAL_DIR/'gt_sample_rates.json'
gt_meta=json.loads(gt_meta_path.read_text()) if gt_meta_path.exists() else {}
found={sid for sid,stem in target.items() if (GT_DIR/(stem+'.flac')).exists()}
print('Cached:',len(found),'of',len(target))
if len(found)<len(target):
    try:
        ds=load_dataset('amaai-lab/SonicMasterDataset',split='train',
                        streaming=True,columns=['id','gt_flac','gt_sr'])
    except (TypeError,ValueError):
        ds=load_dataset('amaai-lab/SonicMasterDataset',split='train',
                        streaming=True).select_columns(['id','gt_flac','gt_sr'])
    ds=ds.cast_column('gt_flac',Audio(decode=False))
    t0=time.time()
    for ex in ds:
        sid=str(ex['id'])
        if sid not in target or sid in found: continue
        a=ex['gt_flac']; dest=GT_DIR/(target[sid]+'.flac')
        b=a.get('bytes')
        if b is not None:
            dest.write_bytes(b)
        elif a.get('path') and Path(a['path']).is_file():
            import shutil
            shutil.copyfile(a['path'],dest)
        else:
            print('Unavailable GT bytes/path:',sid)
            continue
        # Kiểm tra file có đọc được trước khi xác nhận
        try: sf.info(str(dest))
        except Exception as e:
            dest.unlink(missing_ok=True); print('Invalid GT:',sid,str(e)); continue
        gt_meta[sid]=int(ex['gt_sr'])
        found.add(sid)
        if len(found)%25==0:
            print(f'{len(found)}/{len(target)} GT, {time.time()-t0:.1f}s')
        if len(found)==len(target): break
    gt_meta_path.write_text(json.dumps(gt_meta,indent=2))
print('Ground Truth:',len(found),'/',len(target))
print('Missing IDs:',list(set(target)-found)[:15])


# CELL 8
import soundfile as sf
import numpy as np
MAX_DURATION_DIFF_S=0.25
validation=[]
for p in pairs:
    gt=GT_DIR/(p['stem']+'.flac'); out=Path(p['output_path'])
    rec={'id':p['id'],'stem':p['stem'],'gt_path':str(gt),'output_path':str(out),
         'split':p['split'],'valid':False,'reason':''}
    try:
        if not gt.exists(): raise FileNotFoundError('ground_truth_missing')
        a=sf.info(str(gt)); b=sf.info(str(out))
        rec.update(gt_sr=a.samplerate,output_sr=b.samplerate,
                   gt_channels=a.channels,output_channels=b.channels,
                   gt_duration=a.duration,output_duration=b.duration,
                   duration_diff=abs(a.duration-b.duration),
                   sr_metadata=gt_meta.get(p['id']))
        if a.frames==0 or b.frames==0: raise ValueError('empty_audio')
        if rec['sr_metadata'] is not None and a.samplerate!=rec['sr_metadata']:
            raise ValueError('gt_sample_rate_mismatch')
        if abs(a.duration-b.duration)>MAX_DURATION_DIFF_S:
            raise ValueError('duration_mismatch')
        # kiểm tra NaN/Inf theo từng block, tránh chiếm RAM với file dài
        for file in (gt,out):
            with sf.SoundFile(str(file)) as f:
                for block in f.blocks(blocksize=262144,dtype='float32',always_2d=True):
                    if not np.isfinite(block).all():
                        raise ValueError('nonfinite_audio')
        rec['valid']=True
    except Exception as e:
        rec['reason']=str(e)
    validation.append(rec)
validation_df=pd.DataFrame(validation)
validation_df.to_csv(EVAL_DIR/'validation.csv',index=False)
print('Valid:',int(validation_df.valid.sum()),'/',len(validation_df))
display(validation_df.loc[~validation_df.valid].head(20))
display(validation_df[['gt_sr','output_sr','gt_channels','output_channels','duration_diff']].describe())


# CELL 10
import librosa
from scipy.signal import resample_poly
from math import gcd
from skimage.metrics import structural_similarity
from tqdm.auto import tqdm

EVAL_SR=22050; N_FFT=2048; HOP=512; N_MELS=128; EPS=1e-8

def read_mono(path):
    y,sr=sf.read(path,dtype='float32',always_2d=True)
    y=y.mean(axis=1)
    if sr!=EVAL_SR:
        g=gcd(int(sr),EVAL_SR)
        y=resample_poly(y,EVAL_SR//g,int(sr)//g)
    return y.astype(np.float32)

def evaluate_pair(ref_path,est_path):
    r=read_mono(ref_path); e=read_mono(est_path)
    n=min(len(r),len(e))
    if n<N_FFT: raise ValueError('too_short')
    r=r[:n].astype(np.float64);e=e[:n].astype(np.float64)
    r0=r-r.mean(); e0=e-e.mean()
    energy=np.dot(r0,r0)
    if energy<EPS: sisdr=np.nan
    else:
        target=(np.dot(e0,r0)/(energy+EPS))*r0
        residual=e0-target
        sisdr=10*np.log10((np.dot(target,target)+EPS)/(np.dot(residual,residual)+EPS))
    # Chỉ tính phổ với float32 để giảm RAM
    r=r.astype(np.float32); e=e.astype(np.float32)
    R=np.abs(librosa.stft(r,n_fft=N_FFT,hop_length=HOP))
    E=np.abs(librosa.stft(e,n_fft=N_FFT,hop_length=HOP))
    lsd=float(np.mean(np.sqrt(np.mean((20*np.log10(R+EPS)-20*np.log10(E+EPS))**2,axis=0))))
    sc=float(np.linalg.norm(R-E)/(np.linalg.norm(R)+EPS))
    mel_r=librosa.feature.melspectrogram(S=R**2,sr=EVAL_SR,n_fft=N_FFT,n_mels=N_MELS)
    mel_e=librosa.feature.melspectrogram(S=E**2,sr=EVAL_SR,n_fft=N_FFT,n_mels=N_MELS)
    lr=10*np.log10(mel_r+EPS); le=10*np.log10(mel_e+EPS)
    mel_mae=float(np.mean(np.abs(lr-le)))
    dr=float(max(lr.max(),le.max())-min(lr.min(),le.min()))
    ssim=float(structural_similarity(lr,le,data_range=max(dr,EPS),win_size=7))
    return {'SI_SDR_dB':float(sisdr),'SSIM_logmel':ssim,'LSD_dB':lsd,
            'Spectral_Convergence':sc,'LogMel_MAE_dB':mel_mae}

results=[]; errors=[]
for p in tqdm(validation_df.loc[validation_df.valid].to_dict('records'),desc='Evaluate'):
    try: results.append({'id':p['id'],'split':p['split'],**evaluate_pair(p['gt_path'],p['output_path'])})
    except Exception as exc: errors.append({'id':p['id'],'error':repr(exc)})
results_df=pd.DataFrame(results)
results_df.to_csv(EVAL_DIR/'evaluation_per_sample.csv',index=False)
pd.DataFrame(errors,columns=['id','error']).to_csv(EVAL_DIR/'evaluation_errors.csv',index=False)
print('Evaluated:',len(results_df),'Errors:',len(errors))
display(results_df.head())


# CELL 11
metric_cols=['SI_SDR_dB','SSIM_logmel','LSD_dB','Spectral_Convergence','LogMel_MAE_dB']
summary=[]
for m in metric_cols:
    values=pd.to_numeric(results_df[m],errors='coerce').replace([np.inf,-np.inf],np.nan).dropna()
    summary.append({'metric':m,'mean':values.mean(),'median':values.median(),
                    'std':values.std(),'min':values.min(),'max':values.max(),
                    'valid_samples':len(values)})
summary_df=pd.DataFrame(summary)
summary_df.to_csv(EVAL_DIR/'evaluation_summary.csv',index=False)
display(summary_df)


# CELL 13
FAD_GT=EVAL_DIR/'fad_gt_16k'
FAD_OUT=EVAL_DIR/'fad_out_16k'
FAD_GT.mkdir(exist_ok=True); FAD_OUT.mkdir(exist_ok=True)
# Dọn file cũ tránh FAD tính lẫn từ lần trước
for folder in (FAD_GT,FAD_OUT):
    for f in folder.glob('*.wav'): f.unlink()
success_ids=set(results_df['id'].astype(str))
fad_items=[p for p in validation if p['valid'] and str(p['id']) in success_ids]
for i,p in enumerate(tqdm(fad_items,desc='Prepare FAD')):
    for src,dst in ((p['gt_path'],FAD_GT),(p['output_path'],FAD_OUT)):
        a,sr=sf.read(src,dtype='float32',always_2d=True)
        y=a.mean(axis=1)
        if sr!=16000:
            g=gcd(int(sr),16000)
            y=resample_poly(y,16000//g,int(sr)//g)
        sf.write(dst/f'{i:05d}.wav',y,16000,subtype='PCM_16')
print('FAD pairs:',len(fad_items))
assert len(fad_items)>=2, 'FAD cần ít nhất hai mẫu'


# CELL 14

import sys
import json
import torch
import numpy as np
from pathlib import Path
from frechet_audio_distance import FrechetAudioDistance

# Thư mục FAD đã chuẩn bị từ cell trước
assert FAD_GT.exists()
assert FAD_OUT.exists()

n_gt = len(list(FAD_GT.glob("*.wav")))
n_out = len(list(FAD_OUT.glob("*.wav")))

assert n_gt == n_out and n_gt >= 2

print("Ground Truth:", n_gt)
print("Output:", n_out)

# Chỉ chấp thuận repository VGGish cụ thể.
# Chỉ chạy khi bạn tin tưởng mã nguồn của repository này.
REPO = "harritaylor/torchvggish"
original_load = torch.hub.load

def trusted_vggish_load(repo_or_dir, model, *args, **kwargs):
    if repo_or_dir == REPO and model == "vggish":
        kwargs["trust_repo"] = True
    return original_load(repo_or_dir, model, *args, **kwargs)

try:
    torch.hub.load = trusted_vggish_load

    fad = FrechetAudioDistance(
        model_name="vggish",
        sample_rate=16000,
        use_pca=False,
        use_activation=False,
        verbose=True
    )
finally:
    torch.hub.load = original_load

print("VGGish initialized successfully.")

# Xóa cache cũ để tránh trộn nhiều lần đánh giá
for name in (
    "fad_gt_embeddings.npy",
    "fad_output_embeddings.npy"
):
    (EVAL_DIR / name).unlink(missing_ok=True)

fad_score = fad.score(
    str(FAD_GT),
    str(FAD_OUT),
    background_embds_path=str(
        EVAL_DIR / "fad_gt_embeddings.npy"
    ),
    eval_embds_path=str(
        EVAL_DIR / "fad_output_embeddings.npy"
    ),
    dtype="float32"
)

assert fad_score is not None and np.isfinite(fad_score)
assert fad_score >= 0

result = {
    "metric": "FAD_VGGish",
    "score": float(fad_score),
    "samples": n_gt,
    "sample_rate": 16000,
    "use_pca": False,
    "use_activation": False
}

(EVAL_DIR / "fad_result.json").write_text(
    json.dumps(result, indent=2)
)

print("\n========== FAD RESULT ==========")
print(f"FAD-VGGish: {fad_score:.6f}")
print(f"Evaluated: {n_gt} files")


# CELL 16
final_summary=summary_df.copy()
fad_path=EVAL_DIR/'fad_result.json'
if fad_path.exists():
    fad_result=json.loads(fad_path.read_text())
    final_summary=pd.concat([final_summary,pd.DataFrame([{
        'metric':'FAD_VGGish','mean':fad_result['score'],'valid_samples':fad_result['samples']
    }])],ignore_index=True)
final_summary.to_csv(EVAL_DIR/'evaluation_final_summary.csv',index=False)
config={'source_notebook':'sonicmaster_boost_speed_v3','source_config':cfg,
        'manifest_count':len(rows),'output_matched':len(pairs),
        'gt_available':len(found),'valid_pairs':int(validation_df.valid.sum()),
        'metric_pairs':len(results_df),'evaluation_sr':EVAL_SR,
        'n_fft':N_FFT,'hop':HOP,'n_mels':N_MELS,
        'max_duration_diff_seconds':MAX_DURATION_DIFF_S,
        'waveform_policy':'mono downmix, resample, trim overlap; no temporal shift',
        'metrics':metric_cols}
(EVAL_DIR/'evaluation_config.json').write_text(json.dumps(config,indent=2,ensure_ascii=False))
display(final_summary)
print('Output:',EVAL_DIR)
print('Files:',*[str(p.relative_to(EVAL_DIR)) for p in EVAL_DIR.iterdir() if p.is_file()],sep='\n - ')
