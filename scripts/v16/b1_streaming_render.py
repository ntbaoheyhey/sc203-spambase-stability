"""Bounded per-sample fixed rendering, with original official gates enforced.

This module contains no model loading, scoring, selection, or gate amendment.
Completed source audio is reused where its exact support already matches. New
pre-clamp values use the lossless archive, and original audio is never modified.
"""
import copy
import fcntl
import importlib.metadata
import shutil
from dataclasses import asdict
from pathlib import Path

import numpy as np
import soundfile as sf

from common import OUT, artifact, now, read, sha, stop
from b1_execution import write_pcm
from b1_frozen_test import atomic_json
from b1_score_cache import hash_value
from b1_transfer import LOCK, transfer, ensure_realdata_gates
from b1_analysis_contract import BRANCHES, validate_manifest
from lossless_float_archive import write_archive, decode_verified
from lossless_dyadic_archive import DYADIC_BRANCHES, write_dyadic, decode_dyadic


def original_official_gate():
    """Read actual pinned evidence; no caller-provided PASS or override flag."""
    from b1_authorized_protocol import require_execution_gates
    return require_execution_gates()


class StreamingFixedRender:
    def __init__(self,directory,*,manifest,support_frames,scope):
        stop()
        validate_manifest(manifest,scope)
        if isinstance(support_frames,bool) or not isinstance(support_frames,int):
            raise ValueError('Integer support required')
        if scope=='official_test':
            original_official_gate()
            if len(manifest)!=1400 or support_frames!=1320960:
                raise RuntimeError('Complete registered test cohort/support required')
        elif scope=='synthetic':
            if any(not r['sample_id'].startswith('synthetic-') or
                   not r['source_id'].startswith('synthetic-') for r in manifest):
                raise ValueError('Generated fixture identities required')
        else:
            raise ValueError('Fixed test or generated scope only; no selection adapter')
        if support_frames<2048: raise ValueError('STFT support too short')
        self.scope=scope;self.support=support_frames
        self.rows=copy.deepcopy(manifest)
        self.sources={p:sha(p) for p in ('scripts/v16/b1_streaming_render.py',
            'scripts/v16/lossless_float_archive.py','scripts/v16/b1_transfer.py',
            'scripts/v16/lossless_dyadic_archive.py',
            'scripts/v16/b1_execution.py','scripts/v16/b1_frozen_test.py',
            'scripts/v16/b1_analysis_contract.py','scripts/v16/b1_score_cache.py',
            'scripts/v16/b1_trial_journal.py','scripts/v16/common.py')}
        for row in self.rows:
            if set(row['audio'])!={'input','vae','sonicmaster','clean'}:
                raise ValueError('Four waveform descriptions required')
            for desc in row['audio'].values():
                path=Path(desc['path'])
                if (path.is_absolute() or '..' in path.parts or path.is_symlink()
                    or not path.resolve().is_relative_to(Path.cwd().resolve())):
                    raise ValueError('Relative regular waveform path required')
                if desc['original_frames']<self.support:
                    raise ValueError('Input shorter than common prefix')
        self.directory=Path(directory);self.directory.mkdir(parents=True,exist_ok=True)
        self.lock=(self.directory/'.lock').open('a')
        self.verified_files={}
        self.bytes_hashed=0;self.audio_reads=0;self.renders=0
        try:
            fcntl.flock(self.lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            self.binding=dict(scope=scope,manifest=self.rows,support_frames=support_frames,
                sources=self.sources,numpy=np.__version__,soundfile=sf.__version__,
                packages={p:importlib.metadata.version(p) for p in ('numpy','scipy','librosa','soundfile')},
                libsndfile=sf.__libsndfile_version__,
                stft=asdict(LOCK),recipe='lossless_exact_archive_then_clamp_PCM16',headroom_bytes=15*2**30)
            atomic_json(self.directory/'binding.json',self.binding)
            self.binding_pin=artifact(self.directory/'binding.json')
            self.verify()
        except BaseException:
            self.close();raise

    def close(self):
        if not self.lock.closed:
            fcntl.flock(self.lock,fcntl.LOCK_UN);self.lock.close()

    def verify(self):
        stop()
        if self.lock.closed:raise RuntimeError('Renderer closed')
        self.verify_file(self.binding_pin)
        for p,v in self.sources.items():self.verify_file(dict(path=p,sha256=v))
        if self.scope=='official_test': original_official_gate()

    def verify_file(self,pin):
        """Hash immutable metadata once; rehash on any filesystem identity change.

        Original/derived audio still receives its existing before/after SHA checks.
        This avoids reparsing the complete 1400-row binding at every metric call.
        """
        path=Path(pin['path'])
        stat=path.stat()
        signature=(stat.st_dev,stat.st_ino,stat.st_size,stat.st_mtime_ns,stat.st_ctime_ns)
        cached=self.verified_files.get(str(path))
        if cached!=(pin['sha256'],signature):
            if path.is_symlink() or artifact(path)!=pin:
                raise RuntimeError('Renderer metadata or implementation changed')
            after=path.stat()
            if signature!=(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns):
                raise RuntimeError('Renderer evidence changed during verification')
            self.verified_files[str(path)]=(pin['sha256'],signature)

    def load(self,desc):
        """Hash only the touched source before and after its actual payload read."""
        self.verify()
        path=Path(desc['path'])
        if (path.is_symlink() or not path.resolve().is_relative_to(Path.cwd().resolve())
            or sha(path)!=desc['sha256']):
            raise RuntimeError('Input waveform hash mismatch')
        self.bytes_hashed+=path.stat().st_size
        info=sf.info(path)
        if (info.samplerate,info.channels,info.subtype,info.frames)!=(44100,2,'PCM_16',desc['original_frames']):
            raise ValueError('Waveform header differs from pinned original')
        wave,sr=sf.read(path,dtype='float64',always_2d=True)
        self.audio_reads+=1
        if sha(path)!=desc['sha256'] or not np.isfinite(wave).all():
            raise RuntimeError('Input changed during read or contains nonfinite samples')
        self.bytes_hashed+=path.stat().st_size
        return np.ascontiguousarray(wave[:self.support])

    def capacity(self,directory,upper_bytes):
        stop()
        if shutil.disk_usage(directory).free<self.binding['headroom_bytes']+upper_bytes:
            raise RuntimeError('Insufficient storage; no sample/branch is silently skipped')

    def reference(self,desc,wave):
        if desc['original_frames']==self.support:
            return dict(audio=dict(path=desc['path'],sha256=desc['sha256']),
                baseline_reused=True,common_frames=self.support,float_recoverable_from_source_PCM=True)
        spec=dict(source_sha256=desc['sha256'],support_frames=self.support,
            sample_rate=44100,channels=2,subtype='PCM_16',exporter=self.sources['scripts/v16/b1_execution.py'])
        root=self.directory/'references';root.mkdir(exist_ok=True)
        dest=root/hash_value(spec);result=dest/'result.json'
        if result.exists():
            saved=read(result)
            if saved['specification']!=spec or artifact(saved['audio']['path'])!=saved['audio']:
                raise RuntimeError('Stored common-prefix reference changed')
            return saved
        self.capacity(root,self.support*4+65536)
        dest.mkdir()
        atomic_json(dest/'intent.json',dict(utc=now(),specification=spec))
        write_pcm(dest/'audio.wav',wave)
        saved=dict(utc=now(),specification=spec,audio=artifact(dest/'audio.wav'),
            baseline_reused=False,common_frames=self.support,float_recoverable_from_source_PCM=True)
        atomic_json(result,saved);return saved

    def sample(self,sample_id):
        self.verify()
        row=next(r for r in self.rows if r['sample_id']==sample_id)
        # C is loaded separately for the reference. It is never passed into
        # the transform, its spec, any alignment, or any cached render identity.
        waves={b:self.load(row['audio'][b]) for b in ('input','vae','sonicmaster')}
        result={b:self.reference(row['audio'][b],waves[b]) for b in waves}
        renderroot=self.directory/'renders';renderroot.mkdir(exist_ok=True)
        x,v,s=[waves[b] for b in ('input','vae','sonicmaster')]
        for branch in BRANCHES:
            if branch in waves:continue
            self.verify()
            spec=dict(branch=branch,inputs={b:row['audio'][b]['sha256'] for b in waves},
                support_frames=self.support,stft=asdict(LOCK),sources=self.sources)
            dest=renderroot/hash_value(spec);receipt=dest/'result.json'
            if receipt.exists():
                saved=read(receipt)
                if saved['specification']!=spec or artifact(saved['audio']['path'])!=saved['audio']:
                    raise RuntimeError('Stored derived PCM changed')
                if artifact(saved['float_receipt']['path'])!=saved['float_receipt']:
                    raise RuntimeError('Stored float receipt changed')
                fp=read(saved['float_receipt']['path'])
                decoder=decode_dyadic if branch in DYADIC_BRANCHES else decode_verified
                decoder(fp['archive']['path'],fp)
                result[branch]=saved;continue
            if dest.exists():raise RuntimeError('Ambiguous derived-render intent; no automatic retry')
            # Reserve worst-case float archive + PCM and temporary metadata.
            storage_itemsize=4 if branch in DYADIC_BRANCHES else 8
            need=self.support*2*storage_itemsize*1.002+self.support*4+131072
            self.capacity(renderroot,need)
            dest.mkdir();atomic_json(dest/'intent.json',dict(utc=now(),specification=spec))
            if branch in ('B1-0','B1-C'):
                wave,diagnostic=transfer(x,v,s,branch)
            else:
                # Avoid allocating all four comparator arrays concurrently.
                if branch=='blend_0p5':wave=.5*x+.5*s
                elif branch=='blend_alpha_0p1':wave=.9*s+.1*x
                elif branch=='vrg_residual_0p25':wave=s+.25*(x-v)
                elif branch=='vrg_residual_1':wave=s+(x-v)
                else:raise ValueError('Unknown fixed branch')
                diagnostic=dict(fixed_comparator=branch)
            self.renders+=1
            if branch in DYADIC_BRANCHES:
                floats,_=write_dyadic(dest/'floats',wave,branch=branch)
            else:
                floats,_=write_archive(dest/'floats',wave)
            self.capacity(dest,self.support*4+65536)
            write_pcm(dest/'audio.wav',wave)
            saved=dict(utc=now(),specification=spec,audio=artifact(dest/'audio.wav'),
                float_receipt=artifact(dest/'floats/result.json'),
                preclamp_peak=float(np.max(np.abs(wave))),
                out_of_range_fraction=float(np.mean(np.abs(wave)>1)),diagnostic=diagnostic,
                clean_used_in_transform=False,alignment_applied=False,
                export='clamp [-1,1], PCM16 stereo44100; no gain normalization')
            atomic_json(receipt,saved);result[branch]=saved
            del wave
        clean=self.load(row['audio']['clean'])
        result['clean']=self.reference(row['audio']['clean'],clean)
        self.verify()
        saved=dict(sample_id=sample_id,source_id=row['source_id'],scope=self.scope,
            branches=result,common_frames=self.support,metrics_computed=False,
            binding_sha256=hash_value(self.binding))
        samples=self.directory/'samples';samples.mkdir(exist_ok=True)
        atomic_json(samples/(hash_value(sample_id)+'.json'),saved)
        return saved
