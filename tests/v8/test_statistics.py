import numpy as np
from sonic_v8.statistics import decide_table,match_cell,same_direction,weighted_frechet,frechet_scipy
from sonic_panel.metrics import frechet_distance


def test_locked_table_downgrade_direction_and_missing():
    c={'input':1.,'baseline':.5,'paper_input':1.,'paper_baseline':.5,'decimals':3}
    assert decide_table([c])['level']=='khớp định tính'
    assert decide_table([dict(c,baseline=2.)])['level']=='không khớp'
    assert not decide_table([dict(c,missing=True)])['recognized']
    assert not same_direction(1e-13,1e-4)
    assert match_cell(0.0005,0,3)
    assert not match_cell(0.00051,0,3)


def test_weighted_and_scipy_fad_match_rank_deficient_covariance():
    rng=np.random.default_rng(8240);x=rng.normal(size=(19,32));y=x*.8+rng.normal(size=x.shape)*.1
    idx=rng.integers(19,size=19);counts=np.bincount(idx,minlength=19)
    expected=frechet_distance(x[idx],y[idx])
    assert abs(weighted_frechet(x,y,counts)-expected)<1e-7
    assert abs(frechet_scipy(x[idx],y[idx])-expected)<1e-7
