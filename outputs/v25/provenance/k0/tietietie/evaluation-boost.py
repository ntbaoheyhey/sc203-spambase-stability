# CELL 2
%pip install -q "datasets>=3" "soundfile>=0.12" "librosa>=0.10" "scipy>=1.11" "scikit-image>=0.22" "pandas>=2" tqdm

# CELL 4
from pathlib import Path
import os, sys, json, hashlib, time, math, subprocess
import pandas as pd
import numpy as np
from tqdm.auto import tqdm

# Tự động tìm các run đã mount:
DISCOVERED = []
for m in sorted(Path('/kaggle/input').rglob('manifest_run.jsonl')):
    p=m.parent
    if (p/'out_final').is_dir():
        DISCOVERED.append(p)
for i,p in enumerate(DISCOVERED):
    cfg=p/'run_config.json'
    info=json.loads(cfg.read_text()) if cfg.exists() else {}
    print(f'[{i}] {p} | flac={len(list((p/"out_final").glob("*.flac")))}'
          f' | N={info.get("N_SAMPLES")} | toggles={info.get("TOGGLES",{})}')

# ⬇️ ĐIỀN / SỬA đúng thư mục từ danh sách in ra, label là tên do BẠN xác nhận.
# VD: 'v1': '/kaggle/input/notebooks/user/sonic-v1', ...
RUN_DIRS = {
    # 'v1': '/kaggle/input/your-v1',
    # 'v2': '/kaggle/input/your-v2',
    # 'v3': '/kaggle/input/your-v3',
    # 'baseline_audio': '/kaggle/input/your-baseline',
}

# Nếu chỉ mount 1 run và chưa khai báo, chấm run đó với label tạm 'run0'.
if not RUN_DIRS and len(DISCOVERED)==1:
    RUN_DIRS={'run0': str(DISCOVERED[0])}

EVAL_ROOT=Path('/kaggle/working/sonic_safe_eval')
EVAL_ROOT.mkdir(parents=True,exist_ok=True)
GT_DIR=EVAL_ROOT/'ground_truth'; GT_DIR.mkdir(exist_ok=True)
GT_METADATA=EVAL_ROOT/'ground_truth_metadata.json'

# File GT có thể mount từ 1 dataset trước đó (tuỳ chọn, chứa file theo id hoặc stem).
EXTERNAL_GT_DIRS=[]  # VD ['/kaggle/input/sonic-gt-cache/ground_truth']

# Tham số metric (thống nhất cho mọi run)
EVAL_SR=22050; N_FFT=2048; HOP=512; N_MELS=128
MAX_DURATION_DIFF_SEC=0.25
# Đây là giới hạn để phát hiện sai lệch rõ ràng, KHÔNG tự căn chỉnh thời gian

print('Selected runs:',RUN_DIRS)
if not RUN_DIRS:
    print('ACTION: Set RUN_DIRS rồi chạy lại cell này. KHÔNG tiếp tục khi chưa chọn nguồn.')

# CELL 6
from collections import Counter
assert RUN_DIRS, 'Bạn cần set RUN_DIRS trong Cell 1.'
run_rows={}; configs={}; mapping=[]; discovery_issues=[]
for label,root0 in RUN_DIRS.items():
    root=Path(root0)
    man=root/'manifest_run.jsonl'; out=root/'out_final'; conf=root/'run_config.json'
    assert man.exists() and out.is_dir(), f'{label}: thiếu manifest_run.jsonl / out_final tại {root}'
    rows=[json.loads(x) for x in man.read_text().splitlines() if x.strip()]
    cfg=json.loads(conf.read_text()) if conf.exists() else {}
    configs[label]=cfg; run_rows[label]=rows
    ids=[str(r['id']) for r in rows]
    stems=[Path(r['input']).stem for r in rows]
    assert len(ids)==len(set(ids)),f'{label}: duplicate id!'
    assert len(stems)==len(set(stems)),f'{label}: duplicate stem!'
    for r in rows:
        sid=str(r['id']); stem=Path(r['input']).stem; file=out/(stem+'.flac')
        if not file.is_file():
            discovery_issues.append({'run':label,'id':sid,'issue':'missing output','expected':str(file)})
            continue
        mapping.append({'run':label,'id':sid,'stem':stem,'split':r.get('split'),
                        'input_name':Path(r['input']).name,'output':str(file)})
    unlisted=set(p.name for p in out.glob('*.flac'))-{s+'.flac' for s in stems}
    for nm in sorted(unlisted): discovery_issues.append({'run':label,'id':'','issue':'unlisted output','expected':nm})
    print(f'{label}: manifest={len(rows)} saved={sum(x["run"]==label for x in mapping)} | split=',Counter(str(r.get('split')) for r in rows))
    print('  toggles=',cfg.get('TOGGLES'),'worker=',cfg.get('WORKER'))

mapping_df=pd.DataFrame(mapping)
assert not mapping_df.empty, 'Không có output hợp lệ!'
assert not mapping_df.duplicated(['run','id']).any()
issues_df=pd.DataFrame(discovery_issues,columns=['run','id','issue','expected'])
mapping_df.to_csv(EVAL_ROOT/'mapping.csv',index=False)
issues_df.to_csv(EVAL_ROOT/'discovery_issues.csv',index=False)
display(mapping_df.groupby(['run','split'],dropna=False).size().rename('matched').reset_index())
print('Unmatched issues:',len(issues_df)); display(issues_df.head(10))

# CELL 8
import soundfile as sf
from pathlib import Path
import shutil
HF_REPO='amaai-lab/SonicMasterDataset'
HF_SPLITS=['train']  # thêm 'test' nếu thật sự cần và repo hỗ trợ
ids_needed=sorted(set(mapping_df['id'].astype(str)))
meta=json.loads(GT_METADATA.read_text()) if GT_METADATA.exists() else {}

def target_file(sid, ext='flac'):
    return GT_DIR/(hashlib.sha256(sid.encode()).hexdigest()[:24]+'.'+ext)

def resolve_gt(sid,stem):
    if sid in meta:
        x=Path(meta[sid].get('path',''))
        if x.is_file(): return x
    for ext in ('flac','wav','ogg'):
        x=target_file(sid,ext)
        if x.is_file(): return x
    for base in EXTERNAL_GT_DIRS:
        for nm in (sid,stem):
            for ext in ('flac','wav','ogg'):
                x=Path(base)/(nm+'.'+ext)
                if x.is_file():return x
    return None

missing_ids=[]
for sid in ids_needed:
    stem=mapping_df.loc[mapping_df['id']==sid,'stem'].iloc[0]
    if resolve_gt(sid,stem) is None: missing_ids.append(sid)
print('Unique IDs:',len(ids_needed),'cached/external GT:',len(ids_needed)-len(missing_ids), 'missing:',len(missing_ids))

if missing_ids:
    from datasets import load_dataset, Audio
    pending=set(missing_ids)
    for split in HF_SPLITS:
        if not pending:break
        print('Streaming',HF_REPO,split,'pending:',len(pending))
        try:
            stream=load_dataset(HF_REPO,split=split,streaming=True)
            stream=stream.select_columns(['id','gt_flac','gt_sr'])
            stream=stream.cast_column('gt_flac',Audio(decode=False))
            for ex in tqdm(stream,desc='Search GT '+split):
                sid=str(ex['id'])
                if sid not in pending: continue
                audio=ex['gt_flac']; raw=audio.get('bytes')
                if raw is None:
                    src=audio.get('path')
                    if src and Path(src).is_file():raw=Path(src).read_bytes()
                if raw is None:
                    print('UNAVAILABLE GT CONTENT for',sid)
                    continue
                ext=('flac' if raw[:4]==b'fLaC' else
                     'wav' if raw[:4]==b'RIFF' else
                     'ogg' if raw[:4]==b'OggS' else None)
                if not ext:
                    print('Unknown GT audio format:',sid);continue
                path=target_file(sid,ext)
                path.write_bytes(raw)
                try: inf=sf.info(str(path))
                except Exception:
                    path.unlink(missing_ok=True);continue
                meta[sid]={'path':str(path),'gt_sr_recorded':ex.get('gt_sr'),
                           'sr_decoded':inf.samplerate,'format':inf.format,'source_split':split}
                GT_METADATA.write_text(json.dumps(meta,ensure_ascii=False,indent=2,default=str))
                pending.remove(sid)
                if len(pending)%25==0: print('Remaining GT:',len(pending))
                if not pending:break
        except Exception as exc:
            print('GT streaming failed:',type(exc).__name__,str(exc)[:600])
    print('GT unresolved:',len(pending),'examples:',list(pending)[:10])

lookup={}
for row in mapping_df.to_dict('records'):
    key=(row['run'],row['id'])
    gt=resolve_gt(row['id'],row['stem'])
    lookup[key]=str(gt) if gt else None
print('GT pairs ready:',sum(v is not None for v in lookup.values()),'/',len(lookup))
(EVAL_ROOT/'gt_missing.json').write_text(json.dumps([{'run':a,'id':b} for (a,b),v in lookup.items() if not v],indent=2))

# CELL 10
import soundfile as sf
val=[]
for row in tqdm(mapping_df.to_dict('records'),desc='Validate audio'):
    r=dict(row); r['gt_path']=lookup[(row['run'],row['id'])];r['valid']=False;r['reason']=''
    try:
        if not r['gt_path']: raise ValueError('missing_ground_truth')
        a=sf.info(r['gt_path']);b=sf.info(r['output'])
        r.update(gt_sr=a.samplerate,out_sr=b.samplerate,gt_channels=a.channels,
                 out_channels=b.channels,gt_seconds=a.duration,out_seconds=b.duration,
                 abs_duration_diff=abs(a.duration-b.duration))
        if not a.frames or not b.frames:raise ValueError('empty_audio')
        if abs(a.duration-b.duration)>MAX_DURATION_DIFF_SEC: raise ValueError('duration_difference_gt_0.25s')
        check_sr=meta.get(row['id'],{}).get('gt_sr_recorded')
        if check_sr is not None and int(check_sr)!=a.samplerate:
            raise ValueError('gt_sample_rate_metadata_mismatch')
        # Block streaming: không đọc toàn bộ clip vào RAM chỉ để kiểm NaN
        for path in (r['gt_path'],r['output']):
            with sf.SoundFile(path) as f:
                for block in f.blocks(blocksize=262144,dtype='float32',always_2d=True):
                    if not np.isfinite(block).all():raise ValueError('nonfinite_audio')
        r['valid']=True
    except Exception as ex:r['reason']=type(ex).__name__+': '+str(ex)
    val.append(r)
validation_df=pd.DataFrame(val)
validation_df.to_csv(EVAL_ROOT/'validation.csv',index=False)
print('Valid:',int(validation_df.valid.sum()),'/',len(validation_df))
display(validation_df.loc[~validation_df.valid,['run','id','reason']].head(20))
assert validation_df.valid.any(),'Không có cặp audio hợp lệ. Xem validation.csv.'

# CELL 12
import librosa
from scipy.signal import resample_poly
from scipy.stats import trim_mean
from skimage.metrics import structural_similarity
from math import gcd

METRICS=['SI_SDR_dB','SSIM_logmel','LSD_dB','Spectral_Convergence','LogMel_MAE_dB']
CHECKPOINT=EVAL_ROOT/'metrics_checkpoint.csv'

def sha256_file(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for chunk in iter(lambda:f.read(2**20),b''):h.update(chunk)
    return h.hexdigest()

def audio_mono(path):
    x,sr=sf.read(path,dtype='float32',always_2d=True)
    x=x.mean(axis=1)
    if sr!=EVAL_SR:
        k=gcd(sr,EVAL_SR)
        x=resample_poly(x,EVAL_SR//k,sr//k)
    return x.astype(np.float32)

def score_pair(gt,out):
    r=audio_mono(gt);e=audio_mono(out);n=min(len(r),len(e))
    if n<N_FFT: raise ValueError('clip shorter than FFT window')
    r=r[:n];e=e[:n]
    a=r.astype(np.float64);b=e.astype(np.float64)
    a-=a.mean();b-=b.mean();power=np.dot(a,a)
    if power<1e-10: sdr=float('nan')
    else:
        alpha=np.dot(a,b)/(power+1e-10)
        target=alpha*a;err=b-target
        sdr=float(10*np.log10((np.dot(target,target)+1e-10)/(np.dot(err,err)+1e-10)))
    R=np.abs(librosa.stft(r,n_fft=N_FFT,hop_length=HOP))
    E=np.abs(librosa.stft(e,n_fft=N_FFT,hop_length=HOP))
    eps=1e-8
    lsd=float(np.sqrt(np.mean((20*np.log10(R+eps)-20*np.log10(E+eps))**2,axis=0)).mean())
    sc=float(np.linalg.norm(R-E)/(np.linalg.norm(R)+eps))
    mr=librosa.feature.melspectrogram(S=R**2,sr=EVAL_SR,n_fft=N_FFT,n_mels=N_MELS)
    me=librosa.feature.melspectrogram(S=E**2,sr=EVAL_SR,n_fft=N_FFT,n_mels=N_MELS)
    lr=10*np.log10(mr+eps);le=10*np.log10(me+eps)
    dr=float(max(lr.max(),le.max())-min(lr.min(),le.min()))
    ssim=float(structural_similarity(lr,le,data_range=max(dr,1e-7),win_size=7))
    return {'SI_SDR_dB':sdr,'SSIM_logmel':ssim,'LSD_dB':lsd,
            'Spectral_Convergence':sc,'LogMel_MAE_dB':float(np.mean(np.abs(lr-le)))}

print('Metrics initialized; all 5 metrics are independent of FAD.')

# CELL 13
# Resume-safe: nhận các dòng cũ chỉ khi khóa công thức + SHA256 GT/output khớp
PROTO=f'SR{EVAL_SR}_FFT{N_FFT}_H{HOP}_M{N_MELS}_logmelv1'
old=pd.read_csv(CHECKPOINT).to_dict('records') if CHECKPOINT.exists() else []
cache={(str(x['run']),str(x['id']),str(x['protocol']),str(x['output_sha256']),str(x['gt_sha256'])):x for x in old}

valid_rows=validation_df[validation_df.valid].to_dict('records')
errors=[];new_results=[];reused=0
for row in tqdm(valid_rows,desc='Scoring',unit='sample'):
    try:
        oh=sha256_file(row['output']);gh=sha256_file(row['gt_path'])
        k=(str(row['run']),str(row['id']),PROTO,oh,gh)
        if k in cache and all(col in cache[k] for col in METRICS):
            reused+=1;continue
        scores=score_pair(row['gt_path'],row['output'])
        r={'run':row['run'],'id':str(row['id']),'split':row['split'],
           'output_sha256':oh,'gt_sha256':gh,'protocol':PROTO,**scores}
        cache[k]=r;new_results.append(r)
        # Atomic checkpoint write, sau MỖI mẫu
        tmp=CHECKPOINT.with_suffix('.tmp')
        pd.DataFrame(list(cache.values())).to_csv(tmp,index=False)
        tmp.replace(CHECKPOINT)
    except Exception as exc:
        errors.append({'run':row['run'],'id':row['id'],'error':repr(exc)})

all_scores=pd.DataFrame(list(cache.values()))
active=all_scores[all_scores.protocol==PROTO].copy()
active=active[active['run'].isin(RUN_DIRS)]
active.to_csv(EVAL_ROOT/'evaluation_per_sample.csv',index=False)
pd.DataFrame(errors,columns=['run','id','error']).to_csv(EVAL_ROOT/'metrics_errors.csv',index=False)
print('Computed new:',len(new_results),'Resumed:',reused,'Errors:',len(errors),'Total rows (active protocol):',len(active))
display(active.groupby('run').size().rename('scored').reset_index())
if errors:display(pd.DataFrame(errors).head())

# CELL 15
summary=[]
for label,g in active.groupby('run'):
    for met in METRICS:
        a=pd.to_numeric(g[met],errors='coerce').replace([np.inf,-np.inf],np.nan).dropna()
        summary.append({'run':label,'metric':met,'mean':a.mean(),'median':a.median(),
                        'std':a.std(),'min':a.min(),'max':a.max(),'n':len(a)})
summary_df=pd.DataFrame(summary)
summary_df.to_csv(EVAL_ROOT/'summary.csv',index=False)
display(summary_df)

# So sánh ID giao nhau, với cùng ground-truth hash, protocol, split
# Không đưa v5 PDF baseline vào join; chỉ audio baseline thực được chấm.
paired=[]
labels=list(RUN_DIRS)
for ix,l1 in enumerate(labels):
    for l2 in labels[ix+1:]:
        a=active[active.run==l1].drop(columns=['run'])
        b=active[active.run==l2].drop(columns=['run'])
        ab=a.merge(b,on='id',suffixes=('_a','_b'),validate='one_to_one')
        ab=ab[(ab.gt_sha256_a==ab.gt_sha256_b)&(ab.protocol_a==ab.protocol_b)&
              (ab.split_a.fillna('null')==ab.split_b.fillna('null'))]
        for met in METRICS:
            d=(pd.to_numeric(ab[met+'_b'],errors='coerce')-pd.to_numeric(ab[met+'_a'],errors='coerce')).dropna()
            paired.append({'run_a':l1,'run_b':l2,'metric':met,'n_common':len(d),
                           'mean_b_minus_a':d.mean(),'median_b_minus_a':d.median(),
                           'pct_b_better':((d>0).mean()*100 if met in ('SI_SDR_dB','SSIM_logmel') else (d<0).mean()*100) if len(d) else np.nan})
paired_df=pd.DataFrame(paired)
paired_df.to_csv(EVAL_ROOT/'paired_comparison.csv',index=False)
display(paired_df)
print('Saved all main metric reports. Safe to stop here even if FAD fails.')

# CELL 17
LEGACY_CSV={
    # 'v1_old': '/kaggle/input/evaluation-v1/evaluation_summary.csv',
    # 'v2_old': '/kaggle/input/evaluation-v2/evaluation_summary.csv',
    # 'v3_old': '/kaggle/input/evaluation-v3/evaluation_summary.csv',
}
legacy_frames=[]
for tag,path in LEGACY_CSV.items():
    try:
        old=pd.read_csv(path)
        old.insert(0,'reported_run',tag)
        old.insert(1,'source_file',str(path))
        legacy_frames.append(old)
    except Exception as exc: print('Legacy read failed:',tag,repr(exc))
if legacy_frames:
    legacy=pd.concat(legacy_frames,ignore_index=True)
    legacy.to_csv(EVAL_ROOT/'legacy_metrics_reference_only.csv',index=False)
    display(legacy)
else:
    print('No legacy CSV selected (optional).')

# CELL 19
baseline_report=pd.DataFrame([
 {'metric':'mel-SSIM','SC203_v5_reported':0.631433,'direction':'higher'},
 {'metric':'MR-STFT','SC203_v5_reported':0.886066,'direction':'lower'},
 {'metric':'LSD_dB','SC203_v5_reported':14.5544,'direction':'lower'},
 {'metric':'SI_SDR_dB','SC203_v5_reported':2.3346,'direction':'higher'},
 {'metric':'FAD_CLAP','SC203_v5_reported':0.362259,'direction':'lower'},
 {'metric':'Audiobox_PQ','SC203_v5_reported':7.78076,'direction':'higher'}])
baseline_report['cohort']='SC203 v5 64 validation EQ/Dynamics'
baseline_report['comparability']='REFERENCE ONLY: different/unknown cohort and metric protocol'
baseline_report.to_csv(EVAL_ROOT/'SC203_v5_reported_reference_only.csv',index=False)
display(baseline_report)

# CELL 21
# TÙY CHỌN: đổi True khi đã sẵn sàng và đồng ý dùng VGGish repo
RUN_FAD=False
ALLOW_VGGISH_REPO_TRUST=False
FAD_TIMEOUT_MINUTES=120
# 'common' = giao của tất cả RUN_DIRS, 'per_run' = mỗi run riêng (không so FAD qua các tập khác nhau)
FAD_COHORT_MODE='common'
print('FAD enabled:',RUN_FAD)
if RUN_FAD and not ALLOW_VGGISH_REPO_TRUST:
    raise ValueError('Cần xem xét và đặt ALLOW_VGGISH_REPO_TRUST=True mới chạy FAD.')

# CELL 23
if RUN_FAD:
    from scipy.signal import resample_poly
    import soundfile as sf
    from math import gcd
    vdf=validation_df[validation_df.valid].copy()
    success={(str(r['run']),str(r['id'])) for r in active.to_dict('records')}
    vdf=vdf[vdf.apply(lambda x:(str(x['run']),str(x['id'])) in success,axis=1)]
    cohorts={}
    if FAD_COHORT_MODE=='common':
        common=set.intersection(*(set(vdf[vdf.run==r]['id'].astype(str)) for r in RUN_DIRS))
        assert len(common)>=2, 'Cần >=2 sample ID chung và metric thành công để tính FAD common.'
        cohorts={r:vdf[(vdf.run==r)&vdf.id.astype(str).isin(common)].sort_values('id') for r in RUN_DIRS}
    else:
        cohorts={r:vdf[vdf.run==r].sort_values('id') for r in RUN_DIRS}
    fad_tasks=[]
    for label,df in cohorts.items():
        if len(df)<2:print('Skipping FAD <2 files:',label);continue
        hashrows=[]
        for row in df.to_dict('records'):
            hashrows.append((row['id'],sha256_file(row['gt_path']),sha256_file(row['output'])))
        cid=hashlib.sha256(json.dumps(hashrows).encode()).hexdigest()[:16]
        root=EVAL_ROOT/'fad'/label/cid
        gt_dir=root/'gt';out_dir=root/'out'
        gt_dir.mkdir(parents=True,exist_ok=True);out_dir.mkdir(parents=True,exist_ok=True)
        print('Preparing FAD:',label,len(df),'cohort:',cid)
        for j,row in enumerate(tqdm(df.to_dict('records'),desc='FAD WAV '+label)):
            for src,dst in [(row['gt_path'],gt_dir),(row['output'],out_dir)]:
                target=dst/f'{j:06d}.wav'
                if target.exists():
                    try:
                        if sf.info(str(target)).samplerate==16000:continue
                    except Exception:pass
                y,sr=sf.read(src,dtype='float32',always_2d=True)
                x=y.mean(axis=1)
                if sr!=16000:
                    g=gcd(int(sr),16000);x=resample_poly(x,16000//g,sr//g)
                sf.write(target,x,16000,subtype='PCM_16')
        fad_tasks.append({'label':label,'root':str(root),'gt':str(gt_dir),'out':str(out_dir),'n':len(df),'cohort':cid})
    (EVAL_ROOT/'fad_tasks.json').write_text(json.dumps(fad_tasks,indent=2))
    print('FAD tasks ready:',len(fad_tasks))
else:print('SKIP: FAD is disabled; metric CSVs remain available.')

# CELL 25
FAD_SCRIPT=EVAL_ROOT/'fad_worker.py'
FAD_SCRIPT.write_text(r'''import sys, json, traceback, pathlib, time
from pathlib import Path
import numpy as np
out=Path(sys.argv[1]); gt=Path(sys.argv[2]); est=Path(sys.argv[3]); allow=sys.argv[4]=='1'
out.mkdir(parents=True,exist_ok=True)
try:
    import torch
    if not allow:raise RuntimeError('Repository trust is not allowed')
    # Selectively approve exactly the VGGish source; do not disable all trust checks
    orig=torch.hub.load
    def safe_load(repo_or_dir,model,*args,**kwargs):
        if repo_or_dir=='harritaylor/torchvggish' and model=='vggish':
            kwargs['trust_repo']=True
        return orig(repo_or_dir,model,*args,**kwargs)
    torch.hub.load=safe_load
    # Some laion_clap versions parse notebook command arguments on import
    saved_argv=sys.argv[:];sys.argv=[sys.argv[0]]
    try:
        from frechet_audio_distance import FrechetAudioDistance
    finally:sys.argv=saved_argv
    fad=FrechetAudioDistance(model_name='vggish',sample_rate=16000,
                             use_pca=False,use_activation=False,verbose=True)
    print('VGGish initialized',flush=True)
    score=fad.score(str(gt),str(est),
                    background_embds_path=str(out/'gt_emb.npy'),
                    eval_embds_path=str(out/'out_emb.npy'),dtype='float32')
    if score is None or not np.isfinite(score) or score<0:raise ValueError('Invalid FAD score: '+str(score))
    (out/'fad_result.json').write_text(json.dumps({'FAD_VGGish':float(score),'samples':len(list(gt.glob('*.wav')))},indent=2))
    print('FAD VGGish =',score,flush=True)
except BaseException as ex:
    (out/'fad_error.json').write_text(json.dumps({'type':type(ex).__name__,'message':str(ex),'traceback':traceback.format_exc()},indent=2))
    print('FAD ERROR:',traceback.format_exc(),flush=True)
    sys.exit(1)
''')
print('Worker created:',FAD_SCRIPT)

# CELL 27
if RUN_FAD:
    install=subprocess.run([sys.executable,'-m','pip','install','-q','frechet-audio-distance==0.3.4'],
                           capture_output=True,text=True,timeout=300)
    if install.returncode!=0:
        print('FAD INSTALL FAILED:',install.stderr[-2000:]);fad_tasks=[]
    else: fad_tasks=json.loads((EVAL_ROOT/'fad_tasks.json').read_text())
    fad_results=[]
    for task in fad_tasks:
        root=Path(task['root']);log=root/'fad_worker.log';error=root/'fad_error.json'
        score_file=root/'fad_result.json'
        if score_file.exists():
            print('Cached FAD:',task['label'],score_file.read_text());continue
        error.unlink(missing_ok=True)
        print('Starting FAD:',task['label'],'| samples:',task['n'],'| log:',log)
        with log.open('w') as f:
            try:
                proc=subprocess.Popen([sys.executable,str(FAD_SCRIPT),str(root),task['gt'],task['out'],
                                       '1' if ALLOW_VGGISH_REPO_TRUST else '0'],
                                      stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL)
                start=time.monotonic()
                while proc.poll() is None:
                    elapsed=time.monotonic()-start
                    print(f'FAD {task["label"]} | elapsed {int(elapsed)}s | timeout {FAD_TIMEOUT_MINUTES}m',end='\r',flush=True)
                    if elapsed>FAD_TIMEOUT_MINUTES*60:
                        proc.kill();proc.wait()
                        raise TimeoutError('FAD worker exceeded timeout')
                    time.sleep(5)
                print('Exit status:',proc.returncode)
            except Exception as exc:
                error.write_text(json.dumps({'type':type(exc).__name__,'message':str(exc)}))
                print('FAD worker interrupted:',repr(exc))
        if score_file.exists():print('SUCCESS:',score_file.read_text())
        else:
            print('FAD FAILED (main metrics are intact). Log tail:')
            print(chr(10).join(log.read_text(errors='replace').splitlines()[-25:]))
else:print('FAD skipped intentionally; no CPU/GPU wasted.')

# CELL 29
all_fad=[]
if (EVAL_ROOT/'fad_tasks.json').exists():
    for task in json.loads((EVAL_ROOT/'fad_tasks.json').read_text()):
        f=Path(task['root'])/'fad_result.json'
        if f.exists():
            x=json.loads(f.read_text());all_fad.append({'run':task['label'],'metric':'FAD_VGGish',
                                                       'score':x['FAD_VGGish'],'n':x['samples'],
                                                       'cohort_hash':task['cohort']})
pd.DataFrame(all_fad,columns=['run','metric','score','n','cohort_hash']).to_csv(EVAL_ROOT/'fad_summary.csv',index=False)
report={'metric_protocol':PROTO,'EVAL_SR':EVAL_SR,'FFT':N_FFT,'HOP':HOP,'MELS':N_MELS,
        'MAX_DURATION_DIFF_SEC':MAX_DURATION_DIFF_SEC,'runs':RUN_DIRS,
        'main_metric_rows':len(active),'FAD_results':len(all_fad),
        'warning':'SC203 v5 PDF aggregate NOT directly comparable. FAD_VGGish != FAD_CLAP.'}
(EVAL_ROOT/'evaluation_config.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
print('=== FINAL STATUS ===')
print('Main metrics rows:',len(active),'FAD runs completed:',len(all_fad))
print('Output folder:',EVAL_ROOT)
for p in sorted(EVAL_ROOT.glob('*.csv')):print(p.name,'=',p.stat().st_size,'bytes')
print('Save Version to preserve /kaggle/working outputs!')
