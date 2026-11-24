"""C1-185. Check only registered clean recording excerpts, without scoring a system."""
import csv
import hashlib
import io
import json
from collections import defaultdict
from pathlib import Path

REVISION = '04cc0dd51ff748b41373308d9ee152796c840233'
CANDIDATES_SHA = '6bb816308dabf0d5ced8b788675980f02f5ab2521d41ccdfb530306dc9701e07'
PAIRS = {
    ('1808180', '1534935'): 29,
    ('1879672', '1557846'): 5,
    ('1879672', '1907216'): 6,
    ('1879672', '2035796'): 28,
    ('1879672', '2218177'): 15,
    ('1948933', '1948919'): 5,
    ('2137220', '2137323'): 15,
}
RATE = 44100
LOW_RATE = 4000
ACTIVITY_FLOOR = 1e-10
MIN_WAVEFORM_SECONDS = 20


def validate_scope(spec):
    if spec['revision'] != REVISION or spec['candidate_sha256'] != CANDIDATES_SHA:
        raise ValueError('Wrong C1-185 revision or candidate list')
    pairs = [(p['val_id'], p['train_id']) for p in spec['pairs']]
    if len(pairs) != len(PAIRS) or set(pairs) != PAIRS.keys():
        raise ValueError('Expected exactly the seven authorised recording pairs')
    sources = spec['sources']
    if set(sources) != {sid for pair in pairs for sid in pair}:
        raise ValueError('Unexpected source in recording request')
    for val_id, train_id in pairs:
        v, t = sources[val_id], sources[train_id]
        if (v['split'] != 'val' or t['split'] != 'train' or t['group'] != 'POOL_TRAIN'
                or v['duration'] != t['duration']
                or min(v['end'], t['end']) - max(v['start'], t['start']) != PAIRS[val_id, train_id]):
            raise ValueError('Ineligible recording pair')
        for sid, row in ((val_id, v), (train_id, t)):
            if (row['row_id'] != sid+'_deg1' or row['end']-row['start'] != 30
                    or not 0 <= row['start'] < row['end'] <= row['duration'] or row['row0'] < 0):
                raise ValueError('Invalid registered clean row')
            path = Path(row['parquet'])
            if (len(path.parts) != 2 or path.parent != Path('data') or path.suffix != '.parquet'
                    or not path.stem.isdigit()):
                raise ValueError('Invalid original Parquet locator')
            if 'stage' in row:
                stage = row['stage']
                if (row['split'] != 'val' or stage['version'] != 1
                        or stage['path'] != 'val_eval_stage/items/'+row['row_id']+'/C.flac'
                        or '/sc203-c3-v34-val-eval-stage-' not in stage['ref']):
                    raise ValueError('Expected the original native validation clean reference')


def check_metadata(sid, expected, row_id, meta):
    if isinstance(meta, str):
        meta = json.loads(meta)
    if (row_id != expected['row_id'] or str(meta['source_id']) != sid
            or meta['split'] != expected['split'] or meta['name'] != expected['title']
            or (meta['duration'],meta['clip_start'],meta['clip_end']) !=
               (expected['duration'],expected['start'],expected['end'])):
        raise ValueError('Wrong original row, split or clip timeline')


def aligned(left, right, lag):
    """Positive lag compares a later start in left with the beginning of right."""
    i, j = max(lag, 0), max(-lag, 0)
    n = min(len(left)-i, len(right)-j)
    return left[i:i+n], right[j:j+n]


def activity_mask(left, right, rate, scale):
    """Jointly active 100-ms blocks, including the actual length of the last block."""
    import numpy as np
    block = rate//10
    mask = np.zeros(len(left), dtype=bool)
    for start in range(0, len(left), block):
        stop = min(start+block, len(left))
        if all(np.mean(np.var(x[start:stop].astype(np.float64)/scale, axis=0)) >= ACTIVITY_FLOOR
               for x in (left,right)):
            mask[start:stop] = True
    return mask


def low_wave(pcm):
    import numpy as np
    import soxr
    mono = pcm.astype(np.float32).mean(axis=1) / np.float32(2**31)
    return soxr.resample(mono, RATE, LOW_RATE, quality='HQ').astype(np.float64)


def best_lag(x, y, min_samples):
    import numpy as np
    from scipy.signal import correlate, correlation_lags
    cross = correlate(x, y, mode='full', method='fft')
    lags = correlation_lags(len(x), len(y), mode='full')
    i, j = np.maximum(lags,0), np.maximum(-lags,0)
    n = np.minimum(len(x)-i, len(y)-j)
    keep = (np.abs(lags) <= 2*LOW_RATE) & (n >= min_samples)
    lags, i, j, n, cross = (a[keep] for a in (lags,i,j,n,cross))
    xx, yy = np.r_[0.,np.cumsum(x*x)], np.r_[0.,np.cumsum(y*y)]
    ex, ey = xx[i+n]-xx[i], yy[j+n]-yy[j]
    valid = (ex>0) & (ey>0)
    if not valid.any():
        return None
    lag_list = lags[valid]
    rho = cross[valid]/np.sqrt(ex[valid]*ey[valid])
    best = np.lexsort((lag_list, np.abs(lag_list), -np.abs(rho)))[0]
    return int(lag_list[best])


def waveform_stats(x, y):
    import numpy as np
    ex, ey, xy = float(x@x), float(y@y), float(x@y)
    if not ex or not ey:
        return None
    gain = xy/ex
    return dict(rho=float(np.clip(xy/np.sqrt(ex*ey),-1,1)), gain=gain,
                residual=float(np.linalg.norm(gain*x-y)/np.sqrt(ey)))


def passes(stats):
    return stats is not None and abs(stats['rho']) >= .98 and stats['residual'] <= .20


def compare(left, right, left_start, right_start):
    """Native signed int32 stereo. All support is inside the nominal common interval."""
    import numpy as np
    start = max(left_start, right_start)
    end = min(left_start+len(left)/RATE, right_start+len(right)/RATE)
    n = round((end-start)*RATE)
    if n <= 0:
        raise ValueError('Expected a registered nonempty time intersection')
    li, ri = round((start-left_start)*RATE), round((start-right_start)*RATE)
    x, y = left[li:li+n], right[ri:ri+n]
    def span(lag, n_active, verdict, reason):
        samples = n-abs(lag)
        ls, rs = round(start*RATE)+max(lag,0), round(start*RATE)+max(-lag,0)
        return dict(nominal_start_s=start, nominal_end_s=end, residual_lag_frames_44100=lag,
                    val_begin_frame=ls, val_end_frame=ls+samples,
                    train_begin_frame=rs, train_end_frame=rs+samples,
                    checked_frames=samples, usable_frames=n_active, usable_seconds=n_active/RATE,
                    verdict=verdict, reason=reason)
    def exact(lag):
        a, b = aligned(x,y,lag)
        if not np.array_equal(a,b):
            return None
        active = int(activity_mask(a,b,RATE,2**31).sum())
        if active < RATE:
            return span(lag,active,'UNRESOLVED','INSUFFICIENT_ACTIVE_SIGNAL')
        return span(lag,active,'VERIFIED_MATCH','EXACT_ACTIVE_STEREO_PCM')
    nominal = exact(0)
    if nominal is not None:
        return nominal, {}
    lx, ly = low_wave(x), low_wave(y)
    min_low = MIN_WAVEFORM_SECONDS*LOW_RATE
    # Short spans can supply exact native PCM. They cannot pass the v14 approximate rule.
    search_min = min_low if min(len(lx),len(ly))>=min_low else LOW_RATE
    lag = best_lag(lx,ly,search_min)
    if lag is None:
        active = int(activity_mask(x,y,RATE,2**31).sum())
        return span(0,active,'UNRESOLVED','NO_MONO_ALIGNMENT'), {}
    center = round(lag*RATE/LOW_RATE)
    radius = int(np.ceil(RATE/LOW_RATE))
    offsets = sorted((i for i in range(center-radius,center+radius+1)
                      if i and abs(i)<=2*RATE), key=lambda i:(abs(i-center),abs(i),i))
    for i in offsets:
        same = exact(i)
        if same is not None:
            return same, {}
    a,b = aligned(x,y,center)
    active = int(activity_mask(a,b,RATE,2**31).sum())
    u,v = aligned(lx,ly,lag)
    audible = activity_mask(u,v,LOW_RATE,1)
    whole = waveform_stats(u,v)
    active_stats = waveform_stats(u[audible],v[audible])
    diagnostics = dict(whole=whole,active=active_stats,lag_4000=lag,active_samples_4000=int(audible.sum()))
    if len(u)<min_low:
        verdict,reason='UNRESOLVED','SUB20_NO_EXACT_PCM'
    elif active < RATE*MIN_WAVEFORM_SECONDS or audible.sum()<min_low:
        verdict,reason='UNRESOLVED','INSUFFICIENT_ACTIVE_SUPPORT_FOR_V14'
    elif passes(whole) and passes(active_stats):
        verdict,reason='VERIFIED_MATCH','ALIGNED_ACTIVE_V14'
    elif abs(lag)==2*LOW_RATE or passes(whole)!=passes(active_stats):
        verdict,reason='UNRESOLVED','BOUNDARY_LAG_OR_MIXED_ACTIVE_EVIDENCE'
    else:
        # Different samples at the tested alignment do not establish different recordings.
        verdict,reason='DIFFERENT_ALIGNED_AUDIO','V14_MISMATCH_ON_ACTIVE_SPAN_RECORDING_LINK_UNRESOLVED'
    return span(center,active,verdict,reason), diagnostics


def verify_decision(left, right, left_start, right_start, evidence, diagnostic):
    """Re-read the reported coordinates on the two original integer PCM arrays."""
    import math
    import numpy as np
    parts=[]
    for side,pcm,origin in [('val',left,left_start),('train',right,right_start)]:
        i=evidence[side+'_begin_frame']-origin*RATE
        j=evidence[side+'_end_frame']-origin*RATE
        if not 0<=i<j<=len(pcm) or j-i!=evidence['checked_frames']:
            raise ValueError('Independent support check failed')
        parts.append(pcm[i:j])
    if int(activity_mask(*parts,RATE,2**31).sum())!=evidence['usable_frames']:
        raise ValueError('Active support differs on the original samples')
    if evidence['reason']=='EXACT_ACTIVE_STEREO_PCM':
        hashes=[hashlib.sha256(np.ascontiguousarray(p,dtype='<i4')).hexdigest() for p in parts]
        if hashes[0]!=hashes[1] or evidence['usable_frames']<RATE:
            raise ValueError('Independent aligned PCM hash verification failed')
        return 'NATIVE_STEREO_PCM_SHA256'
    if 'lag_4000' not in diagnostic:
        return 'NATIVE_SUPPORT_ONLY'
    lo=evidence['nominal_start_s']; hi=evidence['nominal_end_s']; lag=diagnostic['lag_4000']
    x=low_wave(left[round((lo-left_start)*RATE):round((hi-left_start)*RATE)])
    y=low_wave(right[round((lo-right_start)*RATE):round((hi-right_start)*RATE)])
    i,j=max(lag,0),max(-lag,0); length=min(len(x)-i,len(y)-j)
    x,y=x[i:i+length],y[j:j+length]
    active=activity_mask(x,y,LOW_RATE,1)
    for a,b,expected in ((x,y,diagnostic['whole']),(x[active],y[active],diagnostic['active'])):
        if expected is None:
            if np.any(a) and np.any(b):
                raise ValueError('Unexpected undefined waveform comparison')
            continue
        def product(u,v):
            return math.fsum(float(np.sum(u[k:k+1024]*v[k:k+1024])) for k in range(0,len(u),1024))
        aa,bb,ab=product(a,a),product(b,b),product(a,b)
        residual=(ab/aa)*a-b
        measured=(ab/math.sqrt(aa*bb), math.sqrt(product(residual,residual)/bb))
        if not np.allclose(measured,(expected['rho'],expected['residual']),rtol=0,atol=1e-9):
            raise ValueError('Independent block reduction differs')
    return 'ORIGINAL_SPAN_AND_BLOCK_REDUCTION'


def decode(blob):
    import soundfile as sf
    if isinstance(blob,dict):
        blob=blob['bytes']
    if not isinstance(blob,bytes) or not blob.startswith(b'fLaC'):
        raise ValueError('Expected original gt_flac')
    with sf.SoundFile(io.BytesIO(blob)) as f:
        if (f.samplerate,f.channels,len(f)) != (RATE,2,30*RATE) or f.format!='FLAC':
            raise ValueError('Unexpected native clean support')
        pcm=f.read(dtype='int32', always_2d=True)
    return pcm,hashlib.sha256(blob).hexdigest()


def read_sources(spec,root):
    from huggingface_hub import HfFileSystem
    import pyarrow.parquet as pq
    sources=spec['sources']; waves={}; hashes={}; origins={}; errors={}
    remote=defaultdict(list)
    for sid,row in sources.items():
        loc=row.get('stage')
        if loc:
            slug=loc['ref'].split('/')[1]
            matches=[p for p in root.rglob(loc['path']) if slug in p.parts and p.is_file()]
            if len(matches)==1:
                blob=matches[0].read_bytes()
                if hashlib.sha256(blob).hexdigest()!=loc['sha256']:
                    raise ValueError('Original clean stage checksum mismatch')
                waves[sid],hashes[sid]=decode(blob)
                origins[sid]=loc['ref']+'@1/'+loc['path']
                continue
        remote[row['parquet']].append((sid,row))
    fs=HfFileSystem(token=False)
    for name,selected in remote.items():
        url=f"datasets/amaai-lab/SonicMasterDataset@{REVISION}/{name}"
        try:
            with fs.open(url,'rb') as stream:
                pf=pq.ParquetFile(stream)
                offset=0
                for group in range(pf.num_row_groups):
                    stop=offset+pf.metadata.row_group(group).num_rows
                    hits=[(sid,row,row['row0']-offset) for sid,row in selected if offset<=row['row0']<stop]
                    offset=stop
                    if not hits:
                        continue
                    indices=[i for _,_,i in hits]
                    ids=pf.read_row_group(group,columns=['id','meta'],use_threads=False).take(indices)
                    for j,(sid,row,_) in enumerate(hits):
                        check_metadata(sid,row,ids['id'][j].as_py(),ids['meta'][j].as_py())
                    clean=pf.read_row_group(group,columns=['gt_flac'],use_threads=False).take(indices)
                    for j,(sid,_,_) in enumerate(hits):
                        waves[sid],hashes[sid]=decode(clean['gt_flac'][j].as_py())
                        origins[sid]='original_parquet'
        except Exception as error:
            for sid,_ in selected:
                if sid not in waves:
                    errors[sid]=type(error).__name__+' '+str(error).split('?')[0][:180]
        for sid,_ in selected:
            if sid not in waves and sid not in errors:
                errors[sid]='ORIGINAL_ROW_UNAVAILABLE'
    return waves,hashes,origins,errors


def main(spec,out):
    import time
    cwd=Path.cwd(); root=cwd.parent/'input'
    if cwd.name!='working' or cwd.parent.name!='kaggle' or not root.is_dir():
        raise RuntimeError('Real recording identity checks require private Kaggle')
    validate_scope(spec)
    out.mkdir(exist_ok=True)
    started=time.monotonic()
    waves,hashes,origins,errors=read_sources(spec,root)
    results=[]; private=[]
    for pair in spec['pairs']:
        val,train=pair['val_id'],pair['train_id']
        vr,tr=spec['sources'][val],spec['sources'][train]
        entry=dict(val_id=val,train_id=train,revision=REVISION)
        for role,sid,row in [('val',val,vr),('train',train,tr)]:
            for key in ('row_id','parquet','row0','start','end','duration'):
                entry[role+'_'+key]=row[key]
            entry[role+'_clean_sha256']=hashes.get(sid,'')
            entry[role+'_read_from']=origins.get(sid,'')
        if val in waves and train in waves:
            technical,diagnostic=compare(waves[val],waves[train],vr['start'],tr['start'])
            technical['verification']=verify_decision(waves[val],waves[train],vr['start'],tr['start'],technical,diagnostic)
            private.append(dict(val_id=val,train_id=train,**diagnostic))
            entry.update(technical)
        else:
            entry.update(nominal_start_s=max(vr['start'],tr['start']),nominal_end_s=min(vr['end'],tr['end']),
                         verdict='UNRESOLVED',reason='ORIGINAL_INPUT_UNAVAILABLE',checked_frames=0,usable_frames=0,
                         usable_seconds=0)
        results.append(entry)
    fields=list(dict.fromkeys(k for entry in results for k in entry))
    with (out/'pairs.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields); writer.writeheader();writer.writerows(results)
    (out/'private_diagnostics.json').write_text(json.dumps(dict(pairs=private,source_errors=errors),allow_nan=False))
    counts={label:sum(r['verdict']==label for r in results) for label in ('VERIFIED_MATCH','DIFFERENT_ALIGNED_AUDIO','UNRESOLVED')}
    result=dict(ref=spec['ref'],version=1,revision=REVISION,candidate_sha256=CANDIDATES_SHA,
                status='PARTIAL' if errors else 'COMPLETE',n_requested=7,n_checked=sum(r['checked_frames']>0 for r in results),
                verdicts=counts,n_unique_clean_rows=len(waves),n_degrees_of_degradation_scored=0,gpu_hours=0,
                seconds=time.monotonic()-started,missing_source_ids=sorted(errors))
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
