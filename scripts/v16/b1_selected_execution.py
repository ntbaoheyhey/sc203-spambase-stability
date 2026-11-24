"""One frozen official-test pass; no alternative config, cohort or output flag."""
import fcntl
import json
import os
from pathlib import Path
import shutil
import sys
import time
import traceback

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'src'))
from common import OUT,artifact,launch,now,read,record,redact,stop
from b1_official_freeze import OfficialFreeze
from b1_official_controller import atomic_document
from b1_official_plan import committed_json

ROOT=OUT/'b1-selected-test'
LOCAL=OUT/'local-only/b1-selected-test'
GIB=2**30
LIMIT=36*GIB


def capacity():
    seen=set();used=0
    for root in (ROOT,LOCAL):
        if not root.exists():continue
        for p in (root,*root.rglob('*')):
            if p.is_symlink():raise RuntimeError('Selected output cannot contain symlinks')
            st=p.stat();inode=(st.st_dev,st.st_ino)
            if inode not in seen:used+=max(st.st_size,st.st_blocks*512);seen.add(inode)
    free=shutil.disk_usage('.').free
    if used>LIMIT or free<15*GIB+LIMIT-used:
        raise RuntimeError('Entire selected-test retention and15GiB headroom must fit')
    return dict(free_bytes=free,used_bytes=used,limit_bytes=LIMIT,headroom_bytes=15*GIB)


def run():
    stop()
    # Fail before numerical imports or output creation when the lock is absent
    # or uncommitted. Torch must precede NumPy/SciPy in the canonical runtime.
    from b1_official_freeze import FREEZE
    committed_json(FREEZE)
    import torch
    frozen=OfficialFreeze()  # Committed selection before model import or files.
    from b1_official_analysis import prepare_analysis
    fixed,_,_,completed=prepare_analysis()
    if fixed['plan']['rows']!=frozen.rows:raise RuntimeError('Original test cohort changed')
    storage=capacity()
    ROOT.mkdir(exist_ok=True);LOCAL.mkdir(exist_ok=True)
    lock=(ROOT/'.lock').open('a')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    attempts=ROOT/'attempts';attempts.mkdir(exist_ok=True)
    num=len(list(attempts.iterdir()));dest=attempts/f'{num:04d}';dest.mkdir()
    ctx=launch('selected-test-'+str(num),__file__,parameters=dict(samples=1400,
        selected_test_passes=1,selection=False,new_gpu_hours=0,seed=20261108))
    binding=dict(freeze=frozen.pin,freeze_commit=frozen.commit,implementations=frozen.value['implementations'],
        test_manifest_sha256=frozen.value['test_manifest_sha256'],canonical=frozen.value['canonical_runtime'],
        samples=1400,sources=200,scope='official_test',single_configuration=True)
    atomic_document(ROOT/'binding.json',binding)
    atomic_document(dest/'intent.json',dict(utc=now(),binding=artifact(ROOT/'binding.json'),
        completed_fixed_attempts=completed,storage=storage,source_commit=ctx['commit_sha']))
    engine=renderer=None;result=None
    try:
        import torch
        import numpy as np
        from threadpoolctl import threadpool_limits
        from b1_streaming_render import StreamingFixedRender
        from b1_streaming_scores import StreamingScores,numeric_runtime
        from b1_val_score_cache import hash_value
        from b1_selected_transfer import apply_frozen
        from b1_selected_evidence import reuse_fixed, verify_sample
        from b1_execution import write_pcm
        from lossless_float_archive import write_archive,decode_verified
        from b1_clap_runtime import load_clap_v2
        from pq_baseline_audit import prepare_model
        limits=threadpool_limits(limits=2);torch.set_num_threads(2);torch.manual_seed(20261108)
        os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1')

        class SelectedRenderer(StreamingFixedRender):
            def verify(self):
                super().verify();frozen.verify()

            def reference(self,desc,wave):
                if desc['original_frames']==self.support:return super().reference(desc,wave)
                # Reuse the fixed campaign's identical common-prefix references.
                spec=dict(source_sha256=desc['sha256'],support_frames=self.support,sample_rate=44100,
                    channels=2,subtype='PCM_16',exporter=self.sources['scripts/v16/b1_execution.py'])
                p=OUT/'local-only/b1-official-fixed/renders/references'/hash_value(spec)/'result.json'
                saved=read(p)
                if saved['specification']!=spec or artifact(saved['audio']['path'])!=saved['audio']:
                    raise RuntimeError('Fixed common-prefix reference differs')
                return saved

            def sample(self,sid):
                self.verify();row=next(r for r in self.rows if r['sample_id']==sid)
                spec=dict(freeze=frozen.pin,inputs={k:row['audio'][k]['sha256']
                    for k in ('input','vae','sonicmaster')},sample_id=sid,attributes=row['attributes'])
                path=self.directory/'selected'/sid;receipt=path/'result.json'
                if receipt.exists():
                    saved=read(receipt)
                    if saved['specification']!=spec:raise RuntimeError('Selected render identity differs')
                    for key in ('audio','floats','clean'):
                        if artifact(saved[key]['path'])!=saved[key]:raise RuntimeError('Selected render changed')
                    fp=read(saved['floats']['path']);decode_verified(fp['archive']['path'],fp)
                    return saved
                if path.exists():raise RuntimeError('Ambiguous selected-render intent; no repeat')
                capacity();path.mkdir(parents=True)
                atomic_document(path/'intent.json',dict(utc=now(),specification=spec))
                x,v,s=[self.load(row['audio'][b]) for b in ('input','vae','sonicmaster')]
                wave,diagnostic=apply_frozen(frozen,row,x,v,s)
                write_archive(path/'floats',wave);write_pcm(path/'audio.wav',wave)
                clean=self.reference(row['audio']['clean'],self.load(row['audio']['clean']))['audio']
                saved=dict(specification=spec,diagnostic=diagnostic,audio=artifact(path/'audio.wav'),
                    floats=artifact(path/'floats/result.json'),clean=clean)
                atomic_document(receipt,saved);return saved

        renderer=SelectedRenderer(LOCAL/'renders',manifest=frozen.rows,
            support_frames=frozen.value['support_frames'],scope='official_test')
        predictor,pq=prepare_model();clap,clap_pin=load_clap_v2()
        canonical=read(frozen.value['canonical_runtime']['path'])
        if numeric_runtime()!=canonical['numeric'] or pq!=canonical['pq'] or clap_pin!=canonical['clap']:
            raise RuntimeError('Selected scorer must match the canonical fixed experiment')
        engine=StreamingScores(LOCAL/'scores',renderer=renderer,predictor=predictor,
            pq_coverage=pq,clap=clap,clap_coverage=clap_pin)
        if engine.binding!=read(OUT/'b1-official-fixed/runtime.json')['scorer']:
            raise RuntimeError('Selected and fixed scoring recipes differ')
        atomic_document(ROOT/'runtime.json',dict(scorer=engine.binding,freeze=frozen.pin))
        def cached(kind,audio,clean=None,attributes=()):
            reused=reuse_fixed(kind,audio,clean,attributes,engine.binding,
                OUT/'local-only/b1-official-fixed/scores')
            return reused if reused is not None else engine.cached(kind,audio,clean,attributes)
        samples=LOCAL/'samples';samples.mkdir(exist_ok=True)
        outputs=[]
        for row in frozen.rows:
            stop();frozen.verify();sid=row['sample_id'];path=samples/(sid+'.json')
            seal=samples/(sid+'-complete.json')
            if path.exists():
                saved=read(path)
                if saved['freeze']!=frozen.pin or saved['sample_sha256']!=hash_value(row):
                    raise RuntimeError('Selected sample changed')
                if seal.exists() and read(seal)!=dict(result=artifact(path)):
                    raise RuntimeError('Completed selected result changed')
            else:
                capacity();rendered=renderer.sample(sid)
                audio,clean=rendered['audio'],rendered['clean']
                scalar,sp,_=cached('scalar_pq',audio,clean,row['attributes'])
                extra,xp,_=cached('supplementary',audio,clean)
                vector,vp,_=cached('embedding',audio)
                values={k:scalar[k] for k in ('ssim','pq','kl_x1000')}
                values.update(extra);values.update(scalar['attributes'])
                saved=dict(sample_id=sid,source_id=row['source_id'],sample_sha256=hash_value(row),
                    freeze=frozen.pin,scores=values,embedding=vector,
                    evidence=[sp,xp,vp,artifact(LOCAL/'renders/selected'/sid/'result.json')])
                atomic_document(path,saved)
            # Validate flattened values as well as hashes before sealing/reuse.
            desc=row['audio']['clean']
            clean_spec=dict(source_sha256=desc['sha256'],support_frames=renderer.support,
                sample_rate=44100,channels=2,subtype='PCM_16',
                exporter=renderer.sources['scripts/v16/b1_execution.py'])
            clean=read(OUT/'local-only/b1-official-fixed/renders/references'/
                hash_value(clean_spec)/'result.json')['audio']
            verify_sample(saved,row,frozen.pin,engine.binding,LOCAL/'renders/selected'/sid/'result.json',
                [LOCAL/'scores',OUT/'local-only/b1-official-fixed/scores'],clean)
            atomic_document(seal,dict(result=artifact(path)))
            outputs.append(artifact(path))
            print(json.dumps(dict(phase='selected_test',completed=len(outputs),expected=1400)),flush=True)
        atomic_document(ROOT/'collection.json',dict(scope='official_test',freeze=frozen.pin,
            samples=1400,sources=200,results=outputs,manifest_sha256=hash_value(frozen.rows)))
        result=dict(status='SELECTED_SCORES_COMPLETE_ANALYSIS_PENDING',samples=1400,sources=200,
            collection=artifact(ROOT/'collection.json'),metric_calls=engine.calls,
            new_gpu_hours=0,scientific_verdict=None,selected_test_passes=1)
    except BaseException as exc:
        result=dict(status='FAIL',error=redact(str(exc)),traceback=redact(traceback.format_exc()),
            automatic_retry=False,scientific_verdict=None,new_gpu_hours=0)
        raise
    finally:
        for value in (engine,renderer):
            if value is not None:value.close()
        if 'limits' in locals():limits.restore_original_limits()
        result.update(utc=now(),wall_s=time.monotonic()-ctx['start'])
        atomic_document(dest/'result.json',result)
        record(ctx,'v16_selected_test_'+str(num),[dest/'intent.json',dest/'result.json'],
            status=result['status'],split='official_test',seed=20261108)
        fcntl.flock(lock,fcntl.LOCK_UN);lock.close()
    return result


if __name__=='__main__':print(json.dumps(run()))
