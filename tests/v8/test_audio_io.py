import numpy as np
import soundfile as sf
from sonic_v8.audio_io import inspect_audio
from sonic_v8.independent import upstream_functions


def test_native_mono_preserves_upstream_channel_semantics(tmp_path):
    x=np.tile(np.array([0.0,.125,-.25,.5],dtype='float32'),330750)
    p=tmp_path/'target.flac'
    sf.write(p,x,44100,subtype='PCM_16')
    y,info=inspect_audio(p)
    assert info['native_channels']==1
    assert np.array_equal(y[0],x) and np.array_equal(y[1],x)
    assert np.array_equal(y.mean(0),x)
    ns=upstream_functions('vendor/sonicmaster/evaluation/evaluate_control_multiple_degs_mass.py')
    assert ns['stereo_energy_ratio'](x)==ns['stereo_energy_ratio'](y.T)==0


def test_stereo_adapter_is_identity(tmp_path):
    x=np.tile(np.array([[0.125,-0.25],[.5,.25]],dtype='float32'),(661500,1))
    p=tmp_path/'input.flac'
    sf.write(p,x,44100,subtype='PCM_16')
    y,info=inspect_audio(p)
    assert info['channel_adapter']=='identity'
    assert np.array_equal(y,x.T)
