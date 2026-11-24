import importlib.util
import numpy as np

spec=importlib.util.spec_from_file_location('p1_stats','scripts/v15/p1_statistics.py')
stats=importlib.util.module_from_spec(spec);spec.loader.exec_module(stats)


def test_oracle_keeps_pq_of_selected_waveform_and_ties_choose_small_alpha():
    values=np.zeros((2,6,5))
    values[0,2,0]=1;values[0,2,4]=2
    values[0,5,4]=9
    values[1,1:3,0]=1;values[1,1,4]=3;values[1,2,4]=8
    embeddings=np.arange(2*6*3).reshape(2,6,3)
    selected,emb,choice=stats.metric_oracle(values,embeddings,0)
    assert choice.tolist()==[2,1]
    assert selected[:,4].tolist()==[2,3]
    assert np.array_equal(emb,np.stack([embeddings[0,2],embeddings[1,1]]))


def test_p1_gate_does_not_trade_reference_gain_for_excess_pq_loss():
    base=np.array([.5,.5,2.,0.,7.])
    candidate=base+np.array([.1,0,0,0,-.11])
    assert not stats.gate_candidate(candidate,base,base)['pass']
    candidate[-1]=base[-1]
    assert stats.gate_candidate(candidate,base,base)['pass']


def test_same_reference_must_exceed_threshold_against_both_baselines():
    copy=np.array([.8,1.,2.,0.,7.])
    model=np.array([.5,.5,2.,0.,7.])
    candidate=np.array([.7,.7,2.,0.,7.])
    assert not stats.gate_candidate(candidate,copy,model)['pass']


def test_reference_threshold_is_strict_and_pq_alone_cannot_open_gate():
    base=np.zeros(5)
    candidate=np.array([.02,0,0,0,.2])
    assert not stats.gate_candidate(candidate,base,base)['pass']
    assert stats.gate_candidate(candidate,base,base,fad=.1,copy_fad=.3,model_fad=.4)['pass']
