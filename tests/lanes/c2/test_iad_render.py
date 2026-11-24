"""Synthetic numerical render checks; execute only in a Kaggle worker."""
from pathlib import Path
import tempfile
import numpy as np
import soundfile as sf
import torch
from test_iad import tiny
from iad.render import render_waveform
from iad.vendor.fullsong_chunking import make_vae_native_geometry, make_overlapping_chunks, crossfade_and_trim


def test_oracle_render_and_export():
    model=tiny().eval()
    geometry=make_vae_native_geometry(model.hop,645,44100)
    g=torch.Generator().manual_seed(20333)
    clean=torch.randn(2,geometry.chunk_size+17,generator=g)*0.02
    degraded=torch.randn(clean.shape,generator=g)*0.03
    with torch.no_grad():
        expected=[]
        for chunk in make_overlapping_chunks(clean,geometry):
            expected.append(model.vae.decoder(model.encode_clean(chunk[None])).clamp(-1,1))
        reference=crossfade_and_trim(expected,geometry,clean.shape[-1]).squeeze(0).T.contiguous().numpy()
        for adapter in model.adapters:
            adapter.out.weight.fill_(0.01)
        outputs=render_waveform(model,clean,degraded,geometry,[0.0,1.0])
    zero,diagnostic=outputs[0.0]
    assert np.array_equal(zero,reference), 'w=0 renderer changed the frozen clean oracle'
    assert outputs[1.0][0].shape==zero.shape and np.isfinite(outputs[1.0][0]).all()
    assert not np.array_equal(outputs[1.0][0],zero), 'Nonzero adapters lost their effect in rendering'
    assert diagnostic['starts']==[0,geometry.stride]
    assert not diagnostic['fitted_gain'] and not diagnostic['fitted_lag']
    with tempfile.TemporaryDirectory() as directory:
        path=Path(directory)/'candidate.wav';sf.write(path,zero,44100,subtype='FLOAT')
        actual,rate=sf.read(path,dtype='float32',always_2d=True)
        assert rate==44100 and np.array_equal(actual,zero)
    return dict(w0_max_abs=0.0,output_frames=len(zero),float_roundtrip_exact=True,
                synthetic_only=True)


def test_native_support_and_no_x():
    geometry=make_vae_native_geometry(2048,645,44100)
    class NativeDecoder:
        training=False
        no_x=True
        def encode_clean(self, chunk): return chunk
        def __call__(self,z,x,w):
            assert x is None and w==1
            return z
    model=NativeDecoder()
    clean=torch.zeros(2,1323000)
    clean[:,1320960:]=0.25
    wave,diagnostic=render_waveform(model,clean,None,geometry,[1.0])[1.0]
    assert wave.shape==(1323000,2)
    assert np.array_equal(wave,clean.T.contiguous().numpy())
    assert diagnostic['starts']==[0,880640]
    assert diagnostic['valid_samples']==[1320960,442360]
    for x,strengths in [(clean,[1.0]),(None,[0.0])]:
        try: render_waveform(model,clean,x,geometry,strengths)
        except ValueError: pass
        else: raise AssertionError('DFT0 accepted X or a frozen-reference sweep')
    return dict(native_frames=1323000,score_support=[0,1320960],
                no_x_guards=True,synthetic_only=True)


def run_all():
    rows=[]
    for test in [test_oracle_render_and_export,test_native_support_and_no_x]:
        try: rows.append({'test':test.__name__,'pass':True,'details':test()})
        except Exception as error: rows.append({'test':test.__name__,'pass':False,'error':repr(error)})
    return rows
