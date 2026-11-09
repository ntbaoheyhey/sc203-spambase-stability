"""Version one failed listening export after measured R128 gating mismatch."""
from common import *
import shutil
import traceback
import numpy as np
import soundfile as sf
import pyloudnorm as pyln
from scipy.signal import resample_poly
from threadpoolctl import threadpool_limits


def main():
    ctx=launch('listening-loudness-repair',__file__,parameters=dict(
        target_lufs=-23,peak_dbfs=-1,metric_audio_unchanged=True,selection=False))
    dest=OUT/'listening-loudness-repair';dest.mkdir()
    old=OUT/'local-only/listening-kit';root=OUT/'local-only/listening-kit-v2'
    manifest=read(OUT/'listening-kit/manifest.json')
    put(dest/'intent.json',dict(utc=now(),original=artifact(OUT/'listening-kit/manifest.json'),
        original_failure=artifact(OUT/'listening-real-audio-qa/result.json')))
    result=None
    try:
        limits=threadpool_limits(limits=1)
        from b1_realized_storage import RealizedSavings
        storage=RealizedSavings().capacity()
        if storage['free_bytes']<storage['required_free_bytes']+2**30:
            raise RuntimeError('Revised listening export must fit beyond campaign headroom')
        if root.exists():raise RuntimeError('No overwriting earlier kit versions')
        shutil.copytree(old,root,ignore=shutil.ignore_patterns('renders'))
        public=root/'public';mapping=read(root/'admin/mapping.json');loudness=read(root/'admin/loudness.json')
        meter=pyln.Meter(44100);changes=[]
        def peak(w):return float(max(abs(w).max(),abs(resample_poly(w,4,1,axis=0)).max()))
        for row in mapping['trials']:
            stop();records=[r for r in loudness['records'] if r['trial_id']==row['trial_id']]
            if max(r['pcm_lufs'] for r in records)-min(r['pcm_lufs'] for r in records)<.005:continue
            waves={r['file']:sf.read(public/r['file'],dtype='float64',always_2d=True)[0] for r in records}
            target=-23+20*np.log10(records[0]['common_gain'])
            gains={name:1. for name in waves}
            for iteration in range(12):
                values={name:float(meter.integrated_loudness(w)) for name,w in waves.items()}
                if not all(np.isfinite(v) for v in values.values()):raise RuntimeError('Undefined LUFS cannot be normalized')
                for name,w in waves.items():
                    gain=10**((target-values[name])/20);w*=gain;gains[name]*=gain
                p=max(peak(w) for w in waves.values());common=min(1.,10**(-1/20)/p)
                if common<1:
                    for name,w in waves.items():w*=common;gains[name]*=common
                    target+=20*np.log10(common)
                if max(abs(float(meter.integrated_loudness(w))-target) for w in waves.values())<1e-6:break
            else:raise RuntimeError('R128 fixed point failed to converge')
            for r in records:
                path=public/r['file'];before=artifact(path)
                # Retain unchanged bytes if their gain correction is negligible.
                if abs(20*np.log10(gains[r['file']]))>1e-6:
                    sf.write(path,waves[r['file']],44100,subtype='PCM_24')
                decoded,sr=sf.read(path,dtype='float64',always_2d=True)
                value=float(meter.integrated_loudness(decoded));p=peak(decoded)
                if abs(value-target)>=.005 or p>10**(-1/20)+1e-6:raise RuntimeError('Post-export loudness/peak failed')
                old_lu=r['pcm_lufs'];r.update(pcm_lufs=value,pcm_peak=p,achieved_lufs=value,
                    additional_export_gain=float(gains[r['file']]),r128_iterations=iteration+1)
                if before!=artifact(path):changes.append(dict(file=r['file'],condition=r['condition'],
                    trial_id=row['trial_id'],before_sha256=before['sha256'],after_sha256=sha(path),
                    before_lufs=old_lu,after_lufs=value,additional_gain=float(gains[r['file']])))
        (root/'admin/loudness.json').write_text(json.dumps(loudness,ensure_ascii=False,indent=2)+'\n')
        for row in manifest['audio_files']:row['sha256']=sha(public/row['file'])
        (public/'audio-manifest.json').write_text(json.dumps(dict(files=manifest['audio_files'],does_not_include_condition_mapping=True),indent=2)+'\n')
        manifest.update(private_mapping=artifact(root/'admin/mapping.json'),private_loudness=artifact(root/'admin/loudness.json'),
            configs=[artifact(public/'configs'/Path(p['path']).name) for p in manifest['configs']],
            rendering_root=str(old),root=str(root),loudness_revision=artifact(__file__),
            original_manifest=artifact(OUT/'listening-kit/manifest.json'))
        put(dest/'manifest.json',manifest)
        result=dict(utc=now(),status='REPAIRED_PENDING_INDEPENDENT_QA',changes=changes,
            root=str(root),originals_preserved=True,raw_B1_unchanged=True,
            human_sessions=0,metric_calls=0,new_gpu_hours=0)
    except BaseException as exc:
        result=dict(utc=now(),status='FAIL',error=redact(str(exc)),traceback=redact(traceback.format_exc()))
        raise
    finally:
        if 'limits' in locals():limits.restore_original_limits()
        put(dest/'result.json',result);record(ctx,'v16_listening_loudness_repair',
            [dest/'intent.json',dest/'result.json'],status=result['status'])
    print(json.dumps(result))


if __name__=='__main__':main()
