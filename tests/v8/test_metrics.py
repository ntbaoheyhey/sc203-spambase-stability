import numpy as np
from sonic_v8.metrics import score
from sonic_v8.independent import paired,attributes

def test_all_attributes_match_published_functions():
    rng=np.random.default_rng(38203)
    t=np.arange(44100*2)/44100
    clean=np.stack([.2*np.sin(2*np.pi*440*t)+rng.normal(0,.03,len(t)),.19*np.sin(2*np.pi*443*t)+rng.normal(0,.03,len(t))]).astype('float32')
    degraded=np.clip(clean*.7+np.roll(clean,500,axis=1)*.25,-.2,.2)
    attrs='clarity boom airy bright dark mud warm vocal mic xband small big mix real comp punch clip volume stereo'.split()
    result,_=score(degraded,clean,attrs)
    reference=attributes(degraded,clean,attrs)
    assert all(abs(result['attributes'][k]-v)<1e-7 for k,v in reference.items())
    cpu=paired(degraded,clean)
    assert all(abs(result[k]-v)<1e-7 for k,v in cpu.items())
