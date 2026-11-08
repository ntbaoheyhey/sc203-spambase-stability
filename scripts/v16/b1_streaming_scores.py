"""Per-audio execution cache attached to the gate-protected bounded renderer."""
import fcntl
import copy
import importlib.metadata
import math
import platform
import time
from pathlib import Path
import numpy as np
import soundfile as sf
import torch
from threadpoolctl import threadpool_info
from common import artifact,now,read,sha,stop
from b1_frozen_test import atomic_json
from b1_score_cache import hash_value
from b1_analysis_contract import BRANCHES,index_scores
from upstream_runtime import scalar
from sonic_panel.metrics import paired_metrics,mono_48k


def numeric_runtime():
    """Portable execution settings, including the thread count behind reductions."""
    fields=('user_api','internal_api','prefix','version','num_threads','architecture')
    return dict(machine=platform.machine(),system=platform.system(),
        torch_threads=torch.get_num_threads(),torch_interop_threads=torch.get_num_interop_threads(),
        deterministic_algorithms=torch.are_deterministic_algorithms_enabled(),
        torch_build_sha256=hash_value(torch.__config__.show()),
        pools=sorted([{k:p[k] for k in fields if k in p} for p in threadpool_info()],
            key=lambda p:(p.get('internal_api',''),p.get('prefix',''))))


class StreamingScores:
    def __init__(self,directory,*,renderer,predictor,pq_coverage,clap,clap_coverage):
        renderer.verify()
        self.renderer=renderer;self.predictor=predictor;self.clap=clap
        self.sources={p:sha(p) for p in ('scripts/v16/b1_streaming_scores.py',
            'scripts/v16/upstream_runtime.py','scripts/v16/pq_baseline_audit.py',
            'scripts/v16/b1_clap_runtime.py','scripts/v16/b1_frozen_test.py',
            'scripts/v16/b1_score_cache.py','scripts/v16/b1_trial_journal.py',
            'scripts/v16/b1_analysis_contract.py','scripts/v16/common.py',
            'src/sonic_panel/metrics.py','src/sonic_refine/metrics.py',
            'scripts/v12/independent_learned.py','scripts/v15/clap_core_repair1.py',
            'vendor/sonicmaster/evaluation/extract_kl_ssim_mass.py',
            'vendor/sonicmaster/evaluation/evaluate_control_multiple_degs_mass.py')}
        self.packages={p:importlib.metadata.version(p) for p in (
            'numpy','scipy','librosa','soundfile','scikit-image','torch','torchaudio')}
        self.binding=dict(scope=renderer.scope,support_frames=renderer.support,
            sources=self.sources,packages=self.packages,numeric_runtime=numeric_runtime(),
            pq=copy.deepcopy(pq_coverage),clap=copy.deepcopy(clap_coverage),
            scalar_recipe='unchanged upstream scalar; released direct Audiobox file API on CPU',
            supplementary_recipe='paired_metrics MR-STFT/LSD only',
            embedding_recipe='unchanged CPU-v2 CLAP; normalized three-crop mean',
            scores_use='common-prefix clamped PCM16, stereo44100; no gain normalization')
        self.directory=Path(directory);self.directory.mkdir(parents=True,exist_ok=True)
        self.lock=(self.directory/'.lock').open('a')
        self.calls=dict(scalar_pq=0,supplementary=0,embedding=0)
        try:
            fcntl.flock(self.lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            atomic_json(self.directory/'binding.json',self.binding)
            self.verify()
        except BaseException:self.close();raise

    def close(self):
        if not self.lock.closed:fcntl.flock(self.lock,fcntl.LOCK_UN);self.lock.close()

    def verify(self):
        stop();self.renderer.verify()
        if self.lock.closed or read(self.directory/'binding.json')!=self.binding:
            raise RuntimeError('Score cache closed or binding changed')
        if any(sha(p)!=v for p,v in self.sources.items()):
            raise RuntimeError('Scoring source changed')
        if any(importlib.metadata.version(p)!=v for p,v in self.packages.items()):
            raise RuntimeError('Scoring packages changed')
        if numeric_runtime()!=self.binding['numeric_runtime']:
            raise RuntimeError('Scoring numerical execution settings changed')

    def load(self,pin):
        if artifact(pin['path'])!=pin:raise RuntimeError('Scored PCM hash changed')
        wave,sr=sf.read(pin['path'],always_2d=True,dtype='float64')
        if sr!=44100 or wave.shape!=(self.renderer.support,2) or not np.isfinite(wave).all():
            raise RuntimeError('Scored PCM support changed')
        if artifact(pin['path'])!=pin:raise RuntimeError('Scored PCM changed during read')
        return wave

    def cached(self,kind,audio,clean=None,attributes=()):
        self.verify()
        for pin in [audio]+([clean] if clean else []):
            if artifact(pin['path'])!=pin:raise RuntimeError('Score input hash mismatch')
        if kind not in self.calls:raise ValueError('Unknown score family')
        if kind!='embedding' and clean is None:raise ValueError('Reference required')
        request=dict(kind=kind,audio_sha256=audio['sha256'],
            clean_sha256=clean['sha256'] if clean else None,attributes=list(attributes),
            runtime_sha256=hash_value(self.binding))
        dest=self.directory/kind/hash_value(request);dest.mkdir(parents=True,exist_ok=True)
        result=dest/'result.json';complete=dest/'complete.json'
        if result.exists():
            saved=read(result)
            if saved['request']!=request:raise RuntimeError('Cached score request changed')
            seal=dict(result_sha256=sha(result))
            if complete.exists() and read(complete)!=seal:raise RuntimeError('Cached score changed')
            atomic_json(complete,seal)
            return saved['value'],artifact(result),False
        if (dest/'intent.json').exists() or complete.exists():
            raise RuntimeError('Ambiguous scoring intent; automatic rescoring refused')
        atomic_json(dest/'intent.json',dict(utc=now(),request=request,audio=audio,clean=clean))
        started=time.monotonic();wave=self.load(audio)
        ref=self.load(clean) if clean else None
        self.calls[kind]+=1
        if kind=='scalar_pq':
            base=scalar(wave,ref,list(attributes))
            pq=self.predictor.forward([dict(path=audio['path'])])[0]
            value=dict(ssim=float(base['ssim']),kl_x1000=float(base['kl_x1000']),pq=float(pq['PQ']),
                attributes={a:float(base[a]) for a in attributes},audiobox_axes={k:float(v) for k,v in pq.items()})
            finite=[value['ssim'],value['kl_x1000'],value['pq'],*value['attributes'].values(),*value['audiobox_axes'].values()]
        elif kind=='supplementary':
            base=paired_metrics(wave.T,ref.T)
            value={k:float(base[k]) for k in ('mr_stft','lsd')};finite=list(value.values())
        else:
            # Historical embedding path explicitly decoded float32 before mono_48k.
            vector=np.asarray(self.clap(mono_48k(wave.astype(np.float32).T)),dtype=np.float64)
            if vector.shape!=(512,):raise RuntimeError('Expected 512-dimensional CLAP embedding')
            value=vector.tolist();finite=value
        if not all(math.isfinite(v) for v in finite):raise RuntimeError('Nonfinite score')
        for pin in [audio]+([clean] if clean else []):
            if artifact(pin['path'])!=pin:raise RuntimeError('Audio changed during scoring')
        self.verify()
        atomic_json(result,dict(utc=now(),request=request,value=value,seconds=time.monotonic()-started,
            audio=audio,clean=clean,execution='actual upstream/model call in pinned CPU runtime'))
        atomic_json(complete,dict(result_sha256=sha(result)))
        return value,artifact(result),True

    def sample(self,sample_id):
        self.verify();render=self.renderer.sample(sample_id)
        row=next(r for r in self.renderer.rows if r['sample_id']==sample_id)
        clean=render['branches']['clean']['audio'];scores=[];vectors=[];receipts=[]
        for branch in BRANCHES:
            audio=render['branches'][branch]['audio']
            scalar_value,scalar_pin,scalar_called=self.cached('scalar_pq',audio,clean,row['attributes'])
            extra,extra_pin,extra_called=self.cached('supplementary',audio,clean)
            vector,vector_pin,vector_called=self.cached('embedding',audio)
            values={k:scalar_value[k] for k in ('ssim','pq','kl_x1000')}
            values.update(scalar_value['attributes']);values.update(extra)
            scores.extend(dict(sample_id=sample_id,branch=branch,metric=k,value=v) for k,v in sorted(values.items()))
            vectors.append(dict(sample_id=sample_id,source_id=row['source_id'],branch=branch,embedding=vector))
            receipts.append(dict(sample_id=sample_id,branch=branch,audio=audio,scalar=scalar_pin,
                supplementary=extra_pin,embedding=vector_pin,new_calls=dict(
                    scalar_pq=scalar_called,supplementary=extra_called,embedding=vector_called)))
        vector,pin,called=self.cached('embedding',clean)
        vectors.append(dict(sample_id=sample_id,source_id=row['source_id'],branch='clean',embedding=vector))
        receipts.append(dict(sample_id=sample_id,branch='clean',embedding=pin,new_calls=dict(embedding=called)))
        index_scores([row],scores)
        saved=dict(sample_id=sample_id,source_id=row['source_id'],scope=self.renderer.scope,
            runtime_sha256=hash_value(self.binding),render_binding_sha256=hash_value(self.renderer.binding),
            scores=scores,embeddings=vectors,receipts=receipts,
            external_parity_verified=False,method_evidence=self.renderer.scope!='synthetic')
        # Call accounting is a run observation, not immutable scientific content.
        for receipt in saved['receipts']:receipt.pop('new_calls')
        directory=self.directory/'samples';directory.mkdir(exist_ok=True)
        atomic_json(directory/(hash_value(sample_id)+'.json'),saved)
        return saved
