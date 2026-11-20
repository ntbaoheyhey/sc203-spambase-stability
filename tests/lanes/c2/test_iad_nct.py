"""NCT tensor/crop/probe/render controls; run only inside Kaggle."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
from unittest.mock import patch
import numpy as np
import soundfile as sf
import torch
from iad.data import file_hash, load_manifest
from iad.nct_contract import HOP, SHAPE, STARTS, VALID, SUPPORT, PR5_HELPER_SHA, crop_counts
from iad.train import evaluate_probes
from iad.losses import ReconstructionLoss
from iad.render import render_waveform, arm_name
from iad.vendor.fullsong_chunking import make_vae_native_geometry, crossfade_and_trim
from test_iad import tiny


def fixture(root):
    row_id='synthetic_deg1';item=root/'items'/row_id;item.mkdir(parents=True)
    clean=np.zeros((1323000,2),dtype=np.float32)
    sf.write(item/'C.flac',clean,44100,subtype='PCM_16')
    # A missing X and unreadable z_x expose accidental no-X conditioning reads.
    z=np.stack([np.ones(SHAPE[1:],dtype=np.float32),
                np.full(SHAPE[1:],2,dtype=np.float32)])
    np.savez(item/'latents.npz',z_hat=z,z_x=np.array([object()],dtype=object))
    files=[dict(name=name,bytes=(item/name).stat().st_size,sha256=file_hash(item/name))
           for name in ('C.flac','latents.npz')]
    files += [dict(name=name,bytes=1,sha256='0'*64)
              for name in ('X.flac','S.wav','S_FLOAT.wav','Cv_FLOAT.wav')]
    record=dict(row_id=row_id,source_id='synthetic',split='POOL_TRAIN',inner_split='train',
        engine='SM5_PR5_FP32',split_lock_sha256='a'*64,contract_sha256='b'*64,
        latent_shape=SHAPE,latent_dtype='float32',starts=STARTS,valid_samples=VALID,
        score_support=SUPPORT,input_frames=1323000,chunk_samples=1320960,overlap_samples=440320,
        sample_rate=44100,seed=0,author_export='PCM_16',internal_export='FLOAT',
        source_hashes={'src/lanes/c3/latent/vendor/SM5/fullsong_chunking.py':PR5_HELPER_SHA},
        C_flac_sha256=file_hash(item/'C.flac'),X_flac_sha256='0'*64,
        C_pcm_float32_sha256=hashlib.sha256(clean.tobytes()).hexdigest(),
        X_pcm_float32_sha256='0'*64,groups=['synthetic'],types=['synthetic'],files=files)
    (item/'record.json').write_text(json.dumps(record))
    release=dict(status='COMPLETE',campaign='v33',engine='SM5_PR5_FP32',failures=[],
        remaining_ids=[],n_requested=1,n_complete=1,split_lock_sha256='a'*64,contract_sha256='b'*64,
        items=[dict(row_id=row_id,source_id='synthetic',split='POOL_TRAIN',
                    record_sha256=file_hash(item/'record.json'))])
    path=root/'result.json';path.write_text(json.dumps(release))
    return load_manifest(path,file_hash(path),'POOL_TRAIN',root,latent_source='sonic',
                         split_lock_sha256='a'*64,contract_sha256='b'*64)


def test_nct_native_crop_and_no_x():
    with tempfile.TemporaryDirectory() as directory:
        data=fixture(Path(directory));row=data.rows[0]
        assert crop_counts(row['c3_record'],96)==[550,120]
        load=np.load;opened=[]
        class TrackedArchive:
            def __init__(self,*args,**kwargs): self.archive=load(*args,**kwargs)
            @property
            def files(self): return self.archive.files
            def __enter__(self): return self
            def __exit__(self,*unused): self.archive.close()
            def __getitem__(self,key):
                assert key=='z_hat', 'no-X opened z_x'
                opened.append(key)
                return self.archive[key]
        with patch('iad.chunked_data.np.load',side_effect=TrackedArchive):
            data.latent_chunks(row)
            assert opened==['z_hat']
        data.cache.clear()
        a=data.crop(row,start=880640,frames=96,latent_source='sonic',no_x=True,chunk_index=0)
        b=data.crop(row,start=880640,frames=96,latent_source='sonic',no_x=True,chunk_index=1)
        assert a[1] is None and b[1] is None and torch.equal(a[0],b[0])
        assert torch.all(a[2]==1) and torch.all(b[2]==2), 'Overlap was flattened or wrong chunk selected'
        for start,chunk in [(0,None),(0,1),(880641,1),(880640+120*HOP,1)]:
            try: data.crop(row,start=start,frames=96,latent_source='sonic',no_x=True,chunk_index=chunk)
            except ValueError: pass
            else: raise AssertionError('Missing chunk, misalignment or padded support accepted')
        for index in range(16):
            left,lc=data.sample(20333,index,frames=96,latent_source='sonic',no_x=True)
            right,rc=data.sample(20333,index,frames=96,latent_source='sonic',no_x=True)
            assert lc==rc and torch.equal(left[2],right[2])
        waveform=copy.deepcopy(row)
        assert data.bind_waveform_row(waveform)==row
        waveform['degraded']['pcm_float32_sha256']='f'*64
        try: data.bind_waveform_row(waveform)
        except ValueError: pass
        else: raise AssertionError('Latent accepted a different degraded waveform')
    return dict(original_chunks_distinct=True,no_x_skips_waveform_and_z_x=True,
                native_windows=[550,120],repeatable_sampling=True,synthetic_only=True)


def test_nct_probe_preserves_chunk():
    class ProbeModel:
        hop=HOP
        training=True
        def eval(self): self.training=False
        def train(self,mode): self.training=mode
        def encode_clean(self,c): raise AssertionError('Practical probe used clean oracle latent')
        def __call__(self,z,x):
            assert torch.all(z==2) and x is None
            return torch.zeros(z.shape[0],2,z.shape[-1]*HOP)
    with tempfile.TemporaryDirectory() as directory:
        data=fixture(Path(directory));model=ProbeModel()
        probes=[dict(source_id='synthetic',variant_id='synthetic_deg1',
                     chunk_index=1,start_sample=880640,frames=96)]
        result=evaluate_probes(model,ReconstructionLoss((16,32)),data,probes,'sonic',True,16,'cpu')
        assert result['mean_loss']==0 and result['rows'][0]['chunk_index']==1 and model.training
        assert data.fixed_probes(20333,96)==data.fixed_probes(20333,96)
    return dict(probe_uses_original_chunk=True,no_oracle_encode=True,synthetic_only=True)


def test_sonic_render_uses_cached_chunks():
    model=tiny().eval();geometry=make_vae_native_geometry(model.hop,645,44100)
    clean=torch.zeros(2,geometry.chunk_size+17)
    g=torch.Generator().manual_seed(20333)
    z=torch.randn(2,2,645,generator=g)*0.05
    with torch.no_grad():
        reference=crossfade_and_trim([model.vae.decoder(chunk[None]).clamp(-1,1)
            for chunk in z],geometry,clean.shape[-1]).squeeze(0).T.contiguous().numpy()
    with patch.object(model,'encode_clean',side_effect=AssertionError('Sonic used oracle encoder')):
        wave,_=render_waveform(model,clean,None,geometry,[0.0],latent_chunks=z)[0.0]
    assert np.array_equal(wave,reference)
    assert arm_name(False,'sonic',0)=='IAD_SONIC_w0000'
    assert arm_name(True,'sonic',1)=='DFT0_SONIC'
    assert arm_name(False,'oracle',0)=='C_ORACLE_ROUNDTRIP'
    return dict(cached_latent_w0_max_abs=0.0,no_clean_encoding=True,synthetic_only=True)


def consume_release(data):
    """Verify real TRAIN bytes/crops only; no real-data model or quality metric."""
    rows=[]
    for row in data.rows:
        z=data.latent_chunks(row)
        counts=crop_counts(row['c3_record'],96)
        for chunk,count in enumerate(counts):
            for offset in (0,count-1):
                start=row['c3_record']['starts'][chunk]+offset*HOP
                c,x,latent=data.crop(row,start=start,frames=96,latent_source='sonic',
                                    no_x=False,chunk_index=chunk)
                no_x=data.crop(row,start=start,frames=96,latent_source='sonic',
                               no_x=True,chunk_index=chunk)
                assert c.shape==x.shape==(2,96*HOP) and latent.shape==(64,96)
                assert no_x[1] is None and torch.equal(no_x[0],c) and torch.equal(no_x[2],latent)
                assert torch.equal(latent,z[chunk,:,offset:offset+96])
        rows.append(dict(source_id=row['source_id'],row_id=row['row_id'],latent_sha256=row['latent']['sha256'],
                         shape=list(z.shape),native_window_counts=counts,C_X_hashes_verified=True))
    probes=data.fixed_probes(20333,96)
    assert probes==data.fixed_probes(20333,96)
    for index in range(16):
        a,ca=data.sample(20333,index,frames=96,latent_source='sonic',no_x=False)
        b,cb=data.sample(20333,index,frames=96,latent_source='sonic',no_x=True)
        assert ca==cb and b[1] is None and torch.equal(a[0],b[0]) and torch.equal(a[2],b[2])
    return dict(n_sources=len(data.sources),n_rows=len(rows),rows=rows,probes=probes,
                paired_no_x_coordinates=True,real_data_model_calls=0,quality_metrics_computed=0)


def run_all():
    rows=[]
    for test in [test_nct_native_crop_and_no_x,test_nct_probe_preserves_chunk,
                 test_sonic_render_uses_cached_chunks]:
        try: rows.append(dict(test=test.__name__,pass_=True,details=test()))
        except Exception as error: rows.append(dict(test=test.__name__,pass_=False,error=repr(error)))
    return rows
