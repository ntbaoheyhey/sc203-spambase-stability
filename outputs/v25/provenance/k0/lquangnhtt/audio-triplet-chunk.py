# CELL 2
# Tùy chỉnh ở đây
from pathlib import Path
WORK = Path('/kaggle/working') if Path('/kaggle/working').exists() else Path.cwd()
EXPORT_ROOT = WORK / 'SonicMaster_Audio_Benchmark'

# Nếu chạy trực tiếp sau SonicBoost: để {} thì tự phát hiện đúng 1 run.
# Nếu mount >=2 run, BẮT BUỘC chỉ định đúng các folder chứa manifest_run.jsonl và out_final/.
RUN_DIRS = {
    # 'A0': '/kaggle/input/sonic-a0-output',
    # 'A4': '/kaggle/input/sonic-a4-output',
    # 'A5': '/kaggle/input/sonic-a5-output',
}
SINGLE_RUN_LABEL = 'A5'   # CHỈ gán cho một run auto-discover nếu chắc chắn là A5
MAX_SAMPLES = 64          # None = tất cả ID của các run đã chọn; 64 thường đủ để thử

# Nếu bạn có thư mục reference FLAC đặt theo <id>.flac thì khai báo để tránh tải HF.
REFERENCE_INPUT_DIRS = []   # ['/kaggle/input/my-inputs']
REFERENCE_GT_DIRS = []      # ['/kaggle/input/my-ground-truth']
FETCH_FROM_HF = True
HF_REPO = 'amaai-lab/SonicMasterDataset'
HF_SPLITS = ['train']      # đổi/thêm split nếu manifest sử dụng split khác

# Dấu hiệu seam: chunk=30s, overlap=10s -> bước chuyển chunk 20s; vùng crossfade 20–30s.
CHUNK_SECONDS, OVERLAP_SECONDS = 30.0, 10.0
SEAM_POINTS_SECONDS = (20.0, 30.0)
PLOT_IDS = []              # [] => tự chọn một vài ID có đủ file
MAX_PLOT_IDS = 8
EXPORT_AUDIO_IDS = []      # [] => chọn cùng các PLOT_IDS
MAX_EXPORT_AUDIO_IDS = 10
ANALYSIS_SAMPLE_RATE = 22050  # chỉ để so sánh phổ/time series, không sửa file export
FREQ_MAX_HZ = 12000
MAX_LAG_SECONDS = 0.5      # chỉ ước lượng lệch thời gian, KHÔNG dịch tín hiệu
ZIP_AUDIO = True           # giới hạn theo MAX_EXPORT_AUDIO_IDS

EXPORT_ROOT.mkdir(parents=True, exist_ok=True)
print('EXPORT_ROOT:', EXPORT_ROOT)

# CELL 3
# Thư viện phổ biến đã có trên Kaggle, chỉ cài thiếu (không dùng torch)
import importlib.util, subprocess, sys
need={'numpy':'numpy', 'pandas':'pandas', 'scipy':'scipy', 'soundfile':'soundfile',
      'matplotlib':'matplotlib', 'PIL':'Pillow'}
missing=[pip for module,pip in need.items() if importlib.util.find_spec(module) is None]
if missing:
    print('Installing:', missing)
    subprocess.check_call([sys.executable,'-m','pip','install','-q',*missing])
import os, json, math, shutil, csv, hashlib, zipfile, traceback, warnings
import numpy as np, pandas as pd, soundfile as sf
from scipy.signal import stft, resample_poly, correlate
from scipy.fft import next_fast_len
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from IPython.display import display, Audio as IPyAudio, HTML
from collections import defaultdict
print('Libraries ready')

# CELL 5
def sha256_file(p, block=2**20):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for chunk in iter(lambda:f.read(block),b''): h.update(chunk)
    return h.hexdigest()

def discover_runs():
    found=[]
    for base in (WORK, Path('/kaggle/input')):
        if not base.exists(): continue
        for manifest in base.rglob('manifest_run.jsonl'):
            if (manifest.parent/'out_final').is_dir():found.append(manifest.parent)
    return sorted(set(found),key=str)

candidates=discover_runs()
print('Found run directories:')
for r in candidates:print(' ',r)

if RUN_DIRS:
    runs={str(k):Path(v) for k,v in RUN_DIRS.items()}
elif len(candidates)==1:
    runs={SINGLE_RUN_LABEL:candidates[0]}
else:
    raise RuntimeError('Tìm thấy 0 hoặc nhiều run. Hãy điền RUN_DIRS chính xác ở cell 0.')
assert len({str(v.resolve()) for v in runs.values()})==len(runs),'Run directory duplicate'

map_rows=[]; configs={}; manifest_sha={}; run_roots={}
for label,root in runs.items():
    manifest=root/'manifest_run.jsonl'
    assert manifest.is_file() and (root/'out_final').is_dir(),f'Missing manifest/out_final in {root}'
    meta=root/'run_config.json'
    cfg=json.loads(meta.read_text()) if meta.is_file() else {}
    configs[label]=cfg
    manifest_sha[label]=sha256_file(manifest)
    run_roots[label]=str(root)
    records=[json.loads(x) for x in manifest.read_text().splitlines() if x.strip()]
    ids=[str(x['id']) for x in records]
    assert len(ids)==len(set(ids)), f'Duplicate ID in {label}'
    print(f'RUN {label}: {len(records)} records; worker={cfg.get("WORKER")} flags={cfg.get("TOGGLES",{})}')
    for row in records:
        sid=str(row['id'])
        found=[p for ext in ('.flac','.wav') if (p:=root/'out_final'/f'{sid}{ext}').is_file()]
        if len(found)>1:raise ValueError(f'Ambiguous outputs: {label}/{sid}')
        map_rows.append({'run':label,'id':sid,'source_id':sid.rsplit('_deg',1)[0],
                         'split':str(row.get('split') or 'train'),'prompt':str(row.get('prompt') or ''),
                         'manifest_input':str(row.get('input') or ''),
                         'output':str(found[0]) if found else '',
                         'output_present':bool(found)})

mapping=pd.DataFrame(map_rows)
assert not mapping.empty
common_ids=set.intersection(*(set(mapping.loc[mapping.run==r,'id']) for r in runs))
if MAX_SAMPLES is not None:
    # Chỉ so sánh những ID chung (nếu nhiều run), chọn theo thứ tự manifest run đầu tiên
    first_label=next(iter(runs))
    first_ids=mapping.loc[mapping.run==first_label,'id'].tolist()
    keep=set([x for x in first_ids if x in common_ids][:int(MAX_SAMPLES)])
else:keep=common_ids
mapping=mapping[mapping.id.isin(keep)].copy().reset_index(drop=True)
assert not mapping.empty,'Không còn sample ID chung giữa các run'
print('Common IDs:',len(keep),'unique sources:',mapping.source_id.nunique())
display(mapping.groupby('run').agg(samples=('id','size'),outputs_found=('output_present','sum'),sources=('source_id','nunique')))
if any(~mapping.output_present):print('WARNING: Some outputs missing. This is normal if SAVE_EVERY>1; see inventory CSV.')
EXPORT_ROOT.mkdir(exist_ok=True,parents=True)
mapping.to_csv(EXPORT_ROOT/'run_manifest_inventory.csv',index=False)
(EXPORT_ROOT/'run_config_audit.json').write_text(json.dumps({'roots':run_roots,'manifest_sha256':manifest_sha,'configs':configs},indent=2,ensure_ascii=False,default=str))

# CELL 7
REF=EXPORT_ROOT/'references'; INPUT_DIR=REF/'INPUT'; GT_DIR=REF/'GT'
INPUT_DIR.mkdir(parents=True,exist_ok=True); GT_DIR.mkdir(parents=True,exist_ok=True)
wanted_ids=set(mapping.id)
source_paths={}; ref_errors={}

def find_preexisting(sid, directories):
    for d in directories:
        d=Path(d)
        for ext in ('.flac','.wav'):
            p=d/f'{sid}{ext}'
            if p.is_file():return p
    return None

def store_ref_from_path(path, destination):
    if destination.exists():return destination
    shutil.copy2(path,destination)
    return destination

# Không copy input theo hàng run: nếu nhiều run cùng ID, phải đảm bảo input của mỗi run giống nhau.
for sid in sorted(wanted_ids):
    for kind,dest,extra_dirs in [('INPUT',INPUT_DIR,REFERENCE_INPUT_DIRS),('GT',GT_DIR,REFERENCE_GT_DIRS)]:
        existing=find_preexisting(sid,[dest])
        if existing:continue
        if kind=='INPUT':
            originals=mapping.loc[mapping.id==sid,'manifest_input'].tolist()
            readable=[Path(p) for p in originals if p and Path(p).is_file()]
            if readable:
                digests={sha256_file(p) for p in readable}
                if len(digests)>1:raise ValueError('Input mismatch between runs for ID '+sid)
                store_ref_from_path(readable[0],dest/f'{sid}{readable[0].suffix.lower()}')
                continue
        local=find_preexisting(sid,extra_dirs)
        if local:store_ref_from_path(local,dest/f'{sid}{local.suffix.lower()}')

missing_in={s for s in wanted_ids if find_preexisting(s,[INPUT_DIR]) is None}
missing_gt={s for s in wanted_ids if find_preexisting(s,[GT_DIR]) is None}
print('Missing before HF: input',len(missing_in),'GT',len(missing_gt))

if FETCH_FROM_HF and (missing_in or missing_gt):
    from datasets import load_dataset, Audio as HFAudio
    for split in HF_SPLITS:
        if not (missing_in or missing_gt):break
        print('Streaming HF split:',split)
        try:
            ds=load_dataset(HF_REPO,split=split,streaming=True)
            for column in ('input_flac','gt_flac'):
                if column in ds.column_names:ds=ds.cast_column(column,HFAudio(decode=False))
            for ex in ds:
                sid=str(ex.get('id',''))
                if sid not in (missing_in|missing_gt):continue
                for col,missing,dest in [('input_flac',missing_in,INPUT_DIR),('gt_flac',missing_gt,GT_DIR)]:
                    if sid not in missing:continue
                    obj=ex.get(col)
                    target=dest/f'{sid}.flac'
                    try:
                        if isinstance(obj,dict) and obj.get('bytes'):
                            target.write_bytes(obj['bytes'])
                        elif isinstance(obj,dict) and obj.get('path') and Path(obj['path']).is_file():
                            shutil.copy2(obj['path'],target)
                        else:
                            raise ValueError(f'No raw bytes/path for {sid}:{col}')
                        missing.discard(sid)
                    except Exception as e:ref_errors[f'{sid}:{col}']=repr(e)
                if not(missing_in or missing_gt):break
        except Exception as e:
            print('HF streaming error:',repr(e))

ref_table=[]
for sid in sorted(wanted_ids):
    inp=find_preexisting(sid,[INPUT_DIR]); gt=find_preexisting(sid,[GT_DIR])
    ref_table.append({'id':sid,'input':str(inp) if inp else '', 'gt':str(gt) if gt else '',
                      'input_sha256':sha256_file(inp) if inp else '',
                      'gt_sha256':sha256_file(gt) if gt else '',
                      'complete_refs':bool(inp and gt)})
ref_df=pd.DataFrame(ref_table)
ref_df.to_csv(EXPORT_ROOT/'reference_inventory.csv',index=False)
print('References:',ref_df.complete_refs.sum(),'/',len(ref_df))
if not ref_df.complete_refs.all():
    display(ref_df.loc[~ref_df.complete_refs,['id','input','gt']].head(20))
assert ref_df.complete_refs.any(),'Không có cặp INPUT/GT hợp lệ. Kiểm tra Internet/HF_REPO và đường dẫn local.'

# CELL 9
def audio_info(path):
    try:
        info=sf.info(path)
        return {'readable':True,'sr':int(info.samplerate),'channels':int(info.channels),
                'frames':int(info.frames),'duration_s':float(info.duration),'subtype':info.subtype,
                'bytes':Path(path).stat().st_size,'error':''}
    except Exception as exc:return {'readable':False,'error':repr(exc)}

def load_mono(path, sr=ANALYSIS_SAMPLE_RATE):
    arr,orig=sf.read(path,dtype='float32',always_2d=True)
    arr=np.mean(arr,axis=1,dtype=np.float64)
    if orig!=sr:
        g=math.gcd(int(orig),int(sr))
        arr=resample_poly(arr,sr//g,orig//g)
    if not np.isfinite(arr).all():raise ValueError(f'Nonfinite audio in {path}')
    return arr.astype(np.float32)

def metrics(x,y,sr):
    # So sánh raw, không căn chỉnh pha/gain; x = reference GT, y = output
    z=min(len(x),len(y));x=np.asarray(x[:z],np.float64);y=np.asarray(y[:z],np.float64)
    if z<max(512,int(sr*.03)):return {'si_sdr_db':np.nan,'rmse':np.nan,'corr':np.nan,'lsd_db':np.nan}
    x0=x-x.mean();y0=y-y.mean(); eps=1e-12
    alpha=np.dot(x0,y0)/(np.dot(x0,x0)+eps)
    target=alpha*x0; noise=y0-target
    sdr=10*np.log10((np.dot(target,target)+eps)/(np.dot(noise,noise)+eps))
    rmse=float(np.sqrt(np.mean((x-y)**2)))
    corr=float(np.dot(x0,y0)/((np.linalg.norm(x0)*np.linalg.norm(y0))+eps))
    nfft=2048;hop=512
    _,_,X=stft(x,fs=sr,nperseg=nfft,noverlap=nfft-hop,boundary=None)
    _,_,Y=stft(y,fs=sr,nperseg=nfft,noverlap=nfft-hop,boundary=None)
    # Log Spectral Distance: definition local; KHÔNG đồng nhất với SC203/B1.
    xd=20*np.log10(np.maximum(np.abs(X),1e-7));yd=20*np.log10(np.maximum(np.abs(Y),1e-7))
    lsd=float(np.mean(np.sqrt(np.mean((xd-yd)**2,axis=0))))
    return {'si_sdr_db':float(sdr),'rmse':rmse,'corr':corr,'lsd_db':lsd}

def clip_segment(y,sr,a,b):
    return y[max(0,int(round(a*sr))):min(len(y),int(round(b*sr)))]

def estimate_lag_ms(x,y,sr,maxlag=MAX_LAG_SECONDS):
    n=min(len(x),len(y));
    if n<500:return np.nan
    # chỉ dùng 10s đầu (ít gần seam) để đánh giá alignment, tránh phép tính nặng
    take=min(n,10*sr); x=np.asarray(x[:take]);y=np.asarray(y[:take]);
    if np.std(x)<1e-7 or np.std(y)<1e-7:return np.nan
    lag_limit=int(maxlag*sr)
    corr=correlate(y-y.mean(),x-x.mean(),mode='full',method='fft')
    lags=np.arange(-len(x)+1,len(y))
    mask=np.abs(lags)<=lag_limit
    return float(lags[mask][int(np.argmax(corr[mask]))]*1000/sr)

def local_rms(x):return float(np.sqrt(np.mean(np.square(np.asarray(x,np.float64))))) if len(x) else np.nan

def boundary_diagnostics(x,y,sr,b):
    # Không tự động coi mức jump lớn là artefact; âm nhạc có transient tự nhiên.
    # So sánh residual y-GT trước/sau biên, công suất và local waveform discontinuity.
    k=int(round(b*sr));n=min(len(x),len(y));half=max(1,int(.1*sr));window=int(.5*sr)
    if k-window<0 or k+window>=n:return {'boundary_residual_jump':np.nan,'boundary_residual_rms_ratio':np.nan,'boundary_output_step':np.nan}
    e=np.asarray(y[:n],np.float64)-np.asarray(x[:n],np.float64)
    prev=e[k-half:k];nxt=e[k:k+half]
    rms_before=local_rms(e[k-window:k]);rms_after=local_rms(e[k:k+window])
    return {'boundary_residual_jump':float(abs(np.mean(prev)-np.mean(nxt))),
            'boundary_residual_rms_ratio':float((rms_after+1e-8)/(rms_before+1e-8)),
            'boundary_output_step':float(abs(y[k]-y[k-1]))}

rows=[]; overall=[]; info_rows=[]
ref_by_id=ref_df.set_index('id').to_dict('index')
cache={}
def get_ref(sid,kind):
    key=(sid,kind)
    if key not in cache:
        cache[key]=load_mono(ref_by_id[sid][kind])
    return cache[key]

for item in mapping.to_dict('records'):
    sid,run=item['id'],item['run']
    ref=ref_by_id.get(sid)
    paths={'INPUT':ref['input'] if ref else '', 'GT':ref['gt'] if ref else '',
           'OUTPUT':item['output']}
    for kind,path in paths.items():
        inf=audio_info(path) if path and Path(path).exists() else {'readable':False,'error':'MISSING'}
        info_rows.append({'id':sid,'run':run,'kind':kind,'path':path,**inf})
    if not ref or not ref['complete_refs'] or not item['output_present']:
        overall.append({'id':sid,'run':run,'status':'MISSING_FILES'});continue
    try:
        gt=get_ref(sid,'gt'); y=load_mono(item['output']);inp=get_ref(sid,'input')
        diff_duration=abs(len(gt)-len(y))/ANALYSIS_SAMPLE_RATE
        if diff_duration>.25:raise ValueError(f'GT/output duration diff {diff_duration:.3f}s > .25s')
        segments={'full':(0,min(len(gt),len(y))/ANALYSIS_SAMPLE_RATE),
                  'pre_0_20':(0,20),'overlap_20_30':(20,30),
                  'pre_boundary_19_20':(19,20),'post_boundary_20_21':(20,21),
                  'end_29_30':(29,30)}
        base={'id':sid,'source_id':item['source_id'],'run':run,'status':'OK',
              'duration_gt_s':len(gt)/ANALYSIS_SAMPLE_RATE,'duration_output_s':len(y)/ANALYSIS_SAMPLE_RATE,
              'lag_estimate_ms':estimate_lag_ms(gt,y,ANALYSIS_SAMPLE_RATE),
              'gt_sha256':ref['gt_sha256'],'input_sha256':ref['input_sha256'],
              'output_sha256':sha256_file(item['output'])}
        for seg,(a,b) in segments.items():
            xx=clip_segment(gt,ANALYSIS_SAMPLE_RATE,a,b)
            yy=clip_segment(y,ANALYSIS_SAMPLE_RATE,a,b)
            duration=min(len(xx),len(yy))/ANALYSIS_SAMPLE_RATE
            if duration<.2:continue
            m=metrics(xx,yy,ANALYSIS_SAMPLE_RATE)
            input_x=clip_segment(inp,ANALYSIS_SAMPLE_RATE,a,b)
            mi=metrics(xx,input_x,ANALYSIS_SAMPLE_RATE) if len(input_x)/ANALYSIS_SAMPLE_RATE>=.2 else {}
            rows.append({**base,'segment':seg,'segment_start_s':a,'segment_end_s':a+duration,
                         **m,**{f'input_{k}':v for k,v in mi.items()},
                         **{f'delta_vs_input_{k}':m[k]-mi[k] for k in m if k in mi}})
        out={**base}
        for boundary in SEAM_POINTS_SECONDS:
            suffix=str(boundary).replace('.','p')
            out.update({f'{k}_{suffix}s':v for k,v in boundary_diagnostics(gt,y,ANALYSIS_SAMPLE_RATE,boundary).items()})
        overall.append(out)
    except Exception as exc:overall.append({'id':sid,'run':run,'status':'ERROR','error':repr(exc)})

info_df=pd.DataFrame(info_rows); segment_df=pd.DataFrame(rows); quality_df=pd.DataFrame(overall)
info_df.to_csv(EXPORT_ROOT/'audio_integrity.csv',index=False)
segment_df.to_csv(EXPORT_ROOT/'segment_metrics.csv',index=False)
quality_df.to_csv(EXPORT_ROOT/'quality_and_boundaries.csv',index=False)
print('Status:');display(quality_df.groupby(['run','status']).size().rename('count').reset_index())
print('Format differences (first 18 rows):');display(info_df.head(18))
if segment_df.empty:raise RuntimeError('No valid audio comparison rows; inspect CSV errors')
display(segment_df.query("segment=='full'").groupby('run')[['si_sdr_db','lsd_db','rmse','corr']].mean().round(4))

# CELL 11
full=segment_df[segment_df.segment=='full'].copy()
wide=full.pivot_table(index=['id','source_id'],columns='run',values=['si_sdr_db','lsd_db','rmse','corr'],aggfunc='first')
wide.columns=[f'{metric}_{run}' for metric,run in wide.columns]
wide=wide.reset_index()
for baseline,variant in [('A0','A4'),('A0','A5'),('A4','A5')]:
    for key in ('si_sdr_db','lsd_db','rmse','corr'):
        if f'{key}_{baseline}' in wide and f'{key}_{variant}' in wide:
            wide[f'delta_{key}_{variant}_minus_{baseline}']=wide[f'{key}_{variant}']-wide[f'{key}_{baseline}']
wide.to_csv(EXPORT_ROOT/'paired_run_comparison.csv',index=False)
print('Paired rows:',len(wide),'unique source IDs:',wide.source_id.nunique())
display(wide.head(8))
# xếp hạng độ sai khác ở phần nối chunk so với GT
seam=segment_df[segment_df.segment=='overlap_20_30'][['id','run','si_sdr_db','lsd_db','rmse','corr']]
if not seam.empty:
    seam.sort_values('rmse',ascending=False).to_csv(EXPORT_ROOT/'overlap_20_30_ranked.csv',index=False)
    print('Largest output-to-GT RMSE in overlap 20–30s:')
    display(seam.sort_values('rmse',ascending=False).head(12))

# CELL 13
def to_spec(y,sr):
    _,t,Z=stft(y,fs=sr,nperseg=2048,noverlap=1536,boundary=None)
    return t,20*np.log10(np.maximum(np.abs(Z),1e-7))

def residual_rms_curve(a,b,sr,win_s=.25):
    n=min(len(a),len(b)); step=max(1,int(win_s*sr))
    d=np.asarray(a[:n],np.float64)-np.asarray(b[:n],np.float64)
    z=[];t=[]
    for i in range(0,n-step+1,step):
        z.append(local_rms(d[i:i+step]));t.append((i+step/2)/sr)
    return np.array(t),np.array(z)

def plot_sample(sid):
    row=mapping[mapping.id==sid]
    if row.empty:return None
    ref=ref_by_id[sid]
    if not ref['complete_refs']:return None
    gt=get_ref(sid,'gt');inp=get_ref(sid,'input')
    labels=['INPUT','GT'];waveforms=[inp,gt]
    for it in row.to_dict('records'):
        if it['output_present']:
            try:waveforms.append(load_mono(it['output']));labels.append(it['run'])
            except Exception as exc:print('Skipping output',sid,it['run'],repr(exc))
    if len(waveforms)<3:return None
    max_t=min(len(z) for z in waveforms)/ANALYSIS_SAMPLE_RATE
    # Spectrogram uses fixed global dB scale for all panels
    fig,axes=plt.subplots(4,1,figsize=(16,15),layout='constrained')
    sr=ANALYSIS_SAMPLE_RATE
    for name,z in zip(labels,waveforms):
        axes[0].plot(np.arange(0,len(z),max(1,sr//80))/sr,z[::max(1,sr//80)],label=name,alpha=.65,lw=.7)
    axes[0].set(title=f'{sid} | Whole waveform',xlabel='Time (s)',ylabel='Amplitude');axes[0].legend(ncol=len(labels));axes[0].grid(alpha=.25)
    a,b=18,min(30,max_t)
    if b>a:
        for name,z in zip(labels,waveforms):
            sub=clip_segment(z,sr,a,b);step=max(1,sr//500)
            axes[1].plot(a+np.arange(0,len(sub),step)/sr,sub[::step],label=name,alpha=.67,lw=.75)
    axes[1].set(title='Waveform 18–30s (overlay region shaded)',xlabel='Time (s)',ylabel='Amplitude');axes[1].grid(alpha=.25)
    t0,sp_gt=to_spec(gt,sr); freq=np.arange(sp_gt.shape[0])*sr/2048
    mask=freq<=min(sr/2,FREQ_MAX_HZ)
    # GT and first output spectrogram with same scale
    first_out=waveforms[2];t1,sp_out=to_spec(first_out,sr)
    bounds=(-85,-10)
    a0=axes[2].pcolormesh(t0,freq[mask],sp_gt[mask],vmin=bounds[0],vmax=bounds[1],cmap='magma',shading='auto')
    axes[2].set(title='GT spectrogram (dB; fixed scale)',ylabel='Frequency (Hz)');fig.colorbar(a0,ax=axes[2],label='dB')
    for name,z in zip(labels[2:],waveforms[2:]):
        tt,rr=residual_rms_curve(z,gt,sr)
        axes[3].plot(tt,rr,label=f'{name} vs GT',lw=1.2)
    axes[3].set(title='Residual RMS (OUTPUT − GT), windows of 0.25s',xlabel='Time (s)',ylabel='RMS');axes[3].grid(alpha=.25);axes[3].legend()
    for ax in axes:
        ax.axvline(20,color='red',lw=1,ls='--',alpha=.8)
        if max_t>=30:ax.axvline(30,color='red',lw=1,ls=':',alpha=.8)
    if b>a:axes[1].axvspan(20,b,color='orange',alpha=.09)
    p=EXPORT_ROOT/'plots'/f'{sid}_diagnostic.png';p.parent.mkdir(exist_ok=True,parents=True)
    fig.savefig(p,dpi=135);plt.close(fig)
    return p

valid_ids=set(quality_df[quality_df.status=='OK'].id)
if PLOT_IDS:plot_ids=[s for s in PLOT_IDS if s in valid_ids][:MAX_PLOT_IDS]
else:
    ordered=seam.sort_values('rmse',ascending=False).id.tolist() if not seam.empty else list(valid_ids)
    plot_ids=list(dict.fromkeys(s for s in ordered if s in valid_ids))[:MAX_PLOT_IDS]
plot_paths=[]
for i,sid in enumerate(plot_ids,1):
    try:
        p=plot_sample(sid)
        if p:plot_paths.append(p);print(f'{i}/{len(plot_ids)}',p.name)
    except Exception as e:print('Plot error:',sid,repr(e))
print('Plots created:',len(plot_paths))

# CELL 15
def psd_db(y,sr,a,b):
    v=clip_segment(y,sr,a,b)
    if len(v)<2048:return None,None
    f,t,Z=stft(v,fs=sr,nperseg=2048,noverlap=1024,boundary=None)
    p=np.mean(np.abs(Z)**2,axis=1)
    return f,10*np.log10(np.maximum(p,1e-12))

spectral_plots=[]
for sid in plot_ids:
    ref=ref_by_id[sid];gt=get_ref(sid,'gt')
    fig,axes=plt.subplots(1,2,figsize=(15,4.8),layout='constrained')
    for k,(a,b) in enumerate([(0,20),(20,30)]):
        if len(gt)/ANALYSIS_SAMPLE_RATE<=a:continue
        f,p=psd_db(gt,ANALYSIS_SAMPLE_RATE,a,b)
        if f is None:continue
        axes[k].plot(f,p,label='GT',lw=2)
        for it in mapping[mapping.id==sid].to_dict('records'):
            if not it['output_present']:continue
            try:
                z=load_mono(it['output']);ff,pp=psd_db(z,ANALYSIS_SAMPLE_RATE,a,b)
                if ff is not None:axes[k].plot(ff,pp,label=it['run'],alpha=.8)
            except Exception:pass
        axes[k].set(xlim=(0,min(FREQ_MAX_HZ,ANALYSIS_SAMPLE_RATE/2)),ylim=(-110,5),
                    xlabel='Hz',ylabel='Power dB',title=f'Average power spectrum {a}–{b}s')
        axes[k].legend();axes[k].grid(alpha=.25)
    out=EXPORT_ROOT/'plots'/f'{sid}_frequency.png';fig.suptitle(sid);fig.savefig(out,dpi=130);plt.close(fig)
    spectral_plots.append(out)
print('Frequency plots:',len(spectral_plots))

# CELL 17
if EXPORT_AUDIO_IDS:
    selected_ids=[s for s in EXPORT_AUDIO_IDS if s in valid_ids][:MAX_EXPORT_AUDIO_IDS]
else:selected_ids=plot_ids[:MAX_EXPORT_AUDIO_IDS]
AUDIO_ROOT=EXPORT_ROOT/'audio_triplets';AUDIO_ROOT.mkdir(parents=True,exist_ok=True)
file_index=[]
for sid in selected_ids:
    folder=AUDIO_ROOT/sid;folder.mkdir(exist_ok=True)
    srcs=[('INPUT',Path(ref_by_id[sid]['input'])),('GT',Path(ref_by_id[sid]['gt']))]
    for row in mapping[mapping.id==sid].to_dict('records'):
        if row['output_present']:srcs.append((f'OUTPUT_{row["run"]}',Path(row['output'])))
    for label,src in srcs:
        target=folder/(label+src.suffix.lower())
        shutil.copy2(src,target)
        inf=audio_info(target)
        file_index.append({'id':sid,'kind':label,'path':str(target.relative_to(EXPORT_ROOT)),
                           'sha256':sha256_file(target),**inf})
index_df=pd.DataFrame(file_index)
index_df.to_csv(EXPORT_ROOT/'sample_index.csv',index=False)
print('Saved',len(file_index),'audio files from',len(selected_ids),'IDs')

def html_table(df,cols=None,limit=25):
    if df is None or df.empty:return '<p>No data</p>'
    x=df[cols].copy() if cols else df.copy()
    return x.head(limit).to_html(index=False,escape=True,float_format=lambda a:f'{a:.4f}')

content=['<!doctype html><html><head><meta charset="utf-8"><title>SonicMaster Audio Benchmark</title>',
'<style>body{font-family:system-ui,Arial;max-width:1200px;margin:35px auto;padding:0 18px;line-height:1.5}table{border-collapse:collapse;width:100%;font-size:13px}td,th{border:1px solid #ddd;padding:6px;text-align:left}th{background:#eee}img{width:100%;max-width:1150px}code{background:#eee;padding:3px}</style></head><body>',
'<h1>SonicMaster Audio Triplet & Chunk Benchmark</h1>',
'<p><b>Scope:</b> same-ID INPUT–GT–OUTPUT, waveform, STFT, 20–30s overlap, 20s/30s boundaries. Source dataset: amaai-lab/SonicMasterDataset.</p>',
'<p><b>Important:</b> diagnostic proxies are not subjective audio quality scores. No time-shift, loudness normalization or gain matching applied to evaluation.</p>',
'<h2>Runs</h2>',html_table(mapping.groupby('run',as_index=False).agg(rows=('id','size'),output_present=('output_present','sum'))),
'<h2>File status</h2>',html_table(quality_df.groupby(['run','status']).size().rename('n').reset_index()),
'<h2>Full clip metrics (local definition)</h2>',html_table(full[['id','run','si_sdr_db','lsd_db','rmse','corr','lag_estimate_ms']] if 'lag_estimate_ms' in full else full),
'<h2>Overlap 20–30s diagnostic</h2>',html_table(seam.sort_values('rmse',ascending=False)),
'<h2>Figures</h2>']
for p in plot_paths+spectral_plots:content.extend([f'<h3>{p.stem}</h3>',f'<img src="{p.relative_to(EXPORT_ROOT).as_posix()}" alt="{p.stem}">'])
content.extend(['<h2>Limitations</h2><p>For exactly 30s audio, the unoptimized worker may create a second redundant chunk [20s,30s] then pad it and crossfade. This is a source-code hypothesis; interpreting seam improvements causally requires per-chunk audio and controlled paired test A0/A4. The benchmark does not reproduce SC203 v5 exact metrics.</p>',
'</body></html>'])
(EXPORT_ROOT/'report.html').write_text('\n'.join(content),encoding='utf-8')

# ZIP preserve paths, do not include reference cache of every sample (potentially huge)
if ZIP_AUDIO:
    package=WORK/'SonicMaster_Audio_Benchmark.zip'
    with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED,compresslevel=3,allowZip64=True) as z:
        for p in EXPORT_ROOT.rglob('*'):
            if not p.is_file() or 'references' in p.relative_to(EXPORT_ROOT).parts:continue
            z.write(p,arcname=(EXPORT_ROOT.name+'/'+p.relative_to(EXPORT_ROOT).as_posix()))
    print('ZIP:',package,'size MB:',round(package.stat().st_size/1e6,1))
print('HTML:',EXPORT_ROOT/'report.html')
print('Core CSV:',[p.name for p in EXPORT_ROOT.glob('*.csv')])

# CELL 19
# Phát các file của sample đầu tiên (bạn có thể đổi ID)
if selected_ids:
    LISTEN_ID=selected_ids[0]
    print('Listen:',LISTEN_ID)
    for p in sorted((AUDIO_ROOT/LISTEN_ID).iterdir()):
        if p.suffix.lower() in ('.flac','.wav'):
            print(p.name)
            try:display(IPyAudio(filename=str(p),normalize=False))
            except Exception as exc:print('Cannot play in frontend:',repr(exc))
else:print('No audio to listen')
