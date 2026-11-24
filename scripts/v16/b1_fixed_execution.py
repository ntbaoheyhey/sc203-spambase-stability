"""Nine fixed WS3 branches with real file IO, restricted to generated audio.

Composition reuses the tested scalar/PQ cache without modifying its historical
implementation. Supplementary metrics and CPU-v2 CLAP have separate durable
receipts and retain their own model/recipe identity.
"""
import copy
import math
import os
from dataclasses import asdict
from pathlib import Path

import numpy as np
import soundfile as sf

from common import artifact, now, read, sha, stop
from b1_execution import SyntheticExecution, write_pcm
from b1_frozen_test import atomic_json
from b1_score_cache import hash_value
from b1_transfer import LOCK, transfer, comparators
from b1_analysis_contract import BRANCHES, validate_manifest, index_scores
from sonic_panel.metrics import paired_metrics, mono_48k


class FixedSyntheticExecution:
    def __init__(self, directory, *, manifest, paths, input_pins, predictor,
                 model_coverage, clap, clap_coverage, support_frames, scope):
        if scope != 'synthetic':
            raise RuntimeError('Official fixed-branch execution is not connected')
        validate_manifest(manifest, scope)
        rows = [dict(sample_id=r['sample_id'],source_id=r['source_id'],
            official_split='synthetic',attributes=r['attributes']) for r in manifest]
        self.engine = SyntheticExecution(directory, rows=rows, paths=paths,
            input_pins=input_pins,predictor=predictor,model_coverage=model_coverage,
            support_frames=support_frames,scope='synthetic')
        try:
            self.manifest = copy.deepcopy(manifest)
            self.clap = clap
            self.sources = {p: sha(p) for p in (
                'scripts/v16/b1_fixed_execution.py','scripts/v16/b1_clap_runtime.py','src/sonic_panel/metrics.py',
                'src/sonic_refine/metrics.py','scripts/v12/independent_learned.py',
                'scripts/v16/b1_analysis_contract.py')}
            self.binding = dict(manifest=manifest,base_binding_sha256=hash_value(self.engine.binding),
                sources=self.sources,clap=clap_coverage,stft=asdict(LOCK),
                supplementary_recipe='sonic_panel.metrics.paired_metrics MR-STFT/LSD only',
                fad_recipe='v15 CPU_v2 HTSAT-base, three 10s crops, zero-pad short crops, normalized mean',
                baseline_support='all branches share the declared support; original table not replaced')
            self.root = self.engine.directory/'fixed'
            self.root.mkdir(exist_ok=True)
            atomic_json(self.root/'binding.json', self.binding)
            self.supplementary_calls = 0
            self.embedding_calls = 0
            self.verify()
        except BaseException:
            self.engine.close()
            raise

    def close(self):
        self.engine.close()

    def verify(self):
        self.engine.verify()
        if read(self.root/'binding.json') != self.binding:
            raise RuntimeError('Fixed execution binding changed')
        if any(sha(p) != pin for p,pin in self.sources.items()):
            raise RuntimeError('Fixed implementation changed')

    def waveform(self, sid, branch):
        self.verify()
        if branch not in BRANCHES:
            raise ValueError('Only the nine registered branches may be rendered')
        spec = dict(branch=branch,inputs={b:self.engine.input_pins[sid][b] for b in ('X','V','S')},
            support_frames=self.engine.support_frames,stft=asdict(LOCK),
            implementation=self.sources['scripts/v16/b1_fixed_execution.py'],
            transform=self.engine.source_pins['scripts/v16/b1_transfer.py'])
        dest=self.root/'renders'/hash_value(spec); dest.mkdir(parents=True,exist_ok=True)
        result_path=dest/'result.json'; wav=dest/'audio.wav'
        if result_path.exists():
            saved=read(result_path)
            if saved['specification'] != spec or saved['audio'] != artifact(wav):
                raise RuntimeError('Completed fixed render changed')
            if saved['float_audio'] != artifact(dest/'audio.npy'):
                raise RuntimeError('Preserved preclamp waveform changed')
            return wav,result_path
        if (dest/'intent.json').exists():
            raise RuntimeError('Ambiguous fixed render; no automatic retry')
        atomic_json(dest/'intent.json',dict(utc=now(),specification=spec))
        if branch in ('input','vae','sonicmaster'):
            wave=self.engine.load(sid,dict(input='X',vae='V',sonicmaster='S')[branch])
            details=dict(baseline=True)
        else:
            x,v,s=[self.engine.load(sid,b) for b in ('X','V','S')]
            if branch in ('B1-0','B1-C'):
                wave,details=transfer(x,v,s,branch)
            else:
                wave=comparators(x,v,s)[branch]; details=dict(fixed_comparator=branch)
        # Preserve the actual pre-clamp values, as required by preregistration.
        float_path=dest/'audio.npy'
        with float_path.open('xb') as stream:
            np.save(stream,wave,allow_pickle=False); stream.flush(); os.fsync(stream.fileno())
        write_pcm(wav,wave)
        saved=dict(utc=now(),specification=spec,audio=artifact(wav),float_audio=artifact(float_path),
            preclamp_peak=float(np.abs(wave).max()),out_of_range_fraction=float(np.mean(np.abs(wave)>1)),
            details=details,clean_read_for_transform=False,alignment_applied=False,
            export='clamp [-1,1], PCM_16, stereo44100; no gain normalization')
        atomic_json(result_path,saved)
        return wav,result_path

    def cached(self, kind, request, compute):
        """Saved score recovers completion; unresolved intent is never rerun."""
        self.verify()
        request=dict(request,binding_sha256=hash_value(self.binding))
        dest=self.root/kind/hash_value(request); dest.mkdir(parents=True,exist_ok=True)
        result=dest/'result.json'; done=dest/'complete.json'
        if result.exists():
            saved=read(result)
            if saved['request']!=request:
                raise RuntimeError('Cached execution request changed')
            pin=dict(result_sha256=sha(result))
            if done.exists() and read(done)!=pin:
                raise RuntimeError('Cached execution values changed')
            atomic_json(done,pin)
            return saved['value'],result,False
        if (dest/'intent.json').exists() or done.exists():
            raise RuntimeError('Ambiguous prior '+kind+'; automatic rerun refused')
        atomic_json(dest/'intent.json',dict(utc=now(),request=request))
        value=compute()
        self.verify()
        atomic_json(result,dict(utc=now(),request=request,value=value))
        atomic_json(done,dict(result_sha256=sha(result)))
        return value,result,True

    def supplementary(self, wav, clean):
        request=dict(audio=sha(wav),clean=sha(clean))
        def compute():
            a,sr=sf.read(wav,always_2d=True,dtype='float64')
            c,cr=sf.read(clean,always_2d=True,dtype='float64')
            if sr!=44100 or cr!=sr or a.shape!=c.shape or a.shape!=(self.engine.support_frames,2):
                raise ValueError('Supplementary support mismatch')
            self.supplementary_calls+=1
            metrics=paired_metrics(a.T,c.T)
            values={k:float(metrics[k]) for k in ('mr_stft','lsd')}
            if not all(math.isfinite(v) for v in values.values()):
                raise ValueError('Nonfinite supplementary fidelity score')
            if sha(wav)!=request['audio'] or sha(clean)!=request['clean']:
                raise RuntimeError('Supplementary input changed while scoring')
            return values
        return self.cached('supplementary',request,compute)

    def embedding(self, wav):
        request=dict(audio=sha(wav))
        def compute():
            a,sr=sf.read(wav,always_2d=True,dtype='float32')
            if sr!=44100 or a.shape!=(self.engine.support_frames,2):
                raise ValueError('Embedding support mismatch')
            self.embedding_calls+=1
            values=np.asarray(self.clap(mono_48k(a.T)),dtype=np.float64)
            if values.shape!=(512,) or not np.isfinite(values).all():
                raise ValueError('Finite512-dimensional CLAP vector required')
            if sha(wav)!=request['audio']:
                raise RuntimeError('Embedding input changed during forward')
            return values.tolist()
        return self.cached('embeddings',request,compute)

    def tables(self):
        self.verify()
        scores=[]; embeddings=[]; receipts=[]
        for row in self.manifest:
            sid=row['sample_id']; clean=Path(self.engine.paths[sid]['C'])
            for branch in BRANCHES:
                stop()
                wav,render=self.waveform(sid,branch)
                scalar,metric,called=self.engine.metric(wav,clean,row['attributes'])
                extra,extra_receipt,extra_called=self.supplementary(wav,clean)
                vector,embedding,embedding_called=self.embedding(wav)
                values=dict(ssim=scalar['ssim'],pq=scalar['pq'],kl_x1000=scalar['kl']*1000,
                    **extra,**scalar['errors'])
                scores.extend(dict(sample_id=sid,branch=branch,metric=k,value=v) for k,v in values.items())
                embeddings.append(dict(sample_id=sid,source_id=row['source_id'],branch=branch,embedding=vector))
                receipts.append(dict(sample_id=sid,branch=branch,render=artifact(render),metric=artifact(metric),
                    supplementary=artifact(extra_receipt),embedding=artifact(embedding),
                    new_calls=dict(scalar_and_pq=called,supplementary=extra_called,embedding=embedding_called)))
            vector,embedding,called=self.embedding(clean)
            embeddings.append(dict(sample_id=sid,source_id=row['source_id'],branch='clean',embedding=vector))
            receipts.append(dict(sample_id=sid,branch='clean',embedding=artifact(embedding),new_calls=dict(embedding=called)))
        index_scores(self.manifest,scores)
        return dict(manifest=self.manifest,scores=scores,embeddings=embeddings,receipts=receipts,
            provenance=self.binding,scope='synthetic',external_parity_verified=False,
            official_audio_read=False,method_evidence=False)
