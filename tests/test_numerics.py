import numpy as np
import pytest
import soundfile as sf
from msr_lab.models import overlap_add
from msr_lab.metrics import metrics,paired_bootstrap
from msr_lab.common import load_audio,save_audio,paired_audio

@pytest.mark.parametrize('length',[1,127,1024,1025,1957,5000])
def test_overlap_add_identity_including_edges_and_tail(length):
    rng=np.random.default_rng(203);x=rng.normal(size=(2,length)).astype('float32')
    y=overlap_add(lambda z:z,x,chunk=1024,hop=512)
    assert y.shape==x.shape
    np.testing.assert_allclose(y,x,atol=1e-6)

def test_si_sdr_gain_invariance_snr_sensitive_to_gain():
    r=np.random.default_rng(0);s=r.normal(size=(2,20000));e=s+.1*r.normal(size=s.shape)
    a=metrics(e,s);b=metrics(3*e,s)
    assert abs(a['si_sdr_db']-b['si_sdr_db'])<1e-7
    assert b['snr_db']<a['snr_db']-15
    assert 18<a['si_sdr_db']<22

def test_silent_targets_are_not_good_scores():
    a=metrics(np.ones((2,4096)),np.zeros((2,4096)))
    assert not a['active'] and a['si_sdr_db'] is None

def test_mismatch_and_nonfinite_rejected():
    with pytest.raises(ValueError):metrics(np.zeros((2,4000)),np.zeros((2,4001)))
    with pytest.raises(ValueError):metrics(np.full((2,4000),np.nan),np.ones((2,4000)))

def test_bootstrap_resamples_groups_not_duplicated_variants():
    a=paired_bootstrap([1,1,3],['a','a','b'])
    assert a['n_groups']==2 and a['mean_delta']==2
    assert a==paired_bootstrap([1,1,3],['a','a','b'])

def test_resampling_and_float_wav_preserve_shape_and_amplitude(tmp_path):
    x=np.ones((4800,1),dtype='float32')*1.5;p=tmp_path/'in.wav'
    sf.write(p,x,48000,subtype='FLOAT');a=load_audio(p)
    assert a.shape==(2,4410)
    np.testing.assert_allclose(a[0],a[1])
    save_audio(tmp_path/'out.wav',a);b=load_audio(tmp_path/'out.wav')
    np.testing.assert_array_equal(a,b)
    assert b.max()>1

def test_codec_tail_policy_is_explicit_and_bounded(tmp_path):
    x=np.random.default_rng(3).normal(0,.1,(2,44100)).astype('float32')
    save_audio(tmp_path/'target.wav',x)
    save_audio(tmp_path/'mix.wav',np.pad(x,((0,0),(0,236))))
    mix,target,info=paired_audio(tmp_path/'mix.wav',tmp_path/'target.wav')
    np.testing.assert_array_equal(mix,target)
    assert info['trimmed_mixture_samples']==236
    save_audio(tmp_path/'bad.wav',np.pad(x,((0,0),(0,1000))))
    with pytest.raises(ValueError):paired_audio(tmp_path/'bad.wav',tmp_path/'target.wav')
