"""Scientific implementation controls on generated signals, never dataset audio."""
from common import *
import numpy as np
from b1_transfer import transfer, comparators, ensure_realdata_gates, LOCK


def main():
    ctx=launch('b1-synthetic-controls',__file__,parameters={
        'seed':20261108,'data':'synthetic Gaussian stereo and exact gains/polarity',
        'new_dataset_methods_scored':False,'realdata_gate_opened':False,
        'tolerance_max_abs':1e-9,'lengths':[8192,10001,44100]})
    dest=OUT/'b1-synthetic-controls';dest.mkdir()
    rng=np.random.default_rng(20261108);checks=[]
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],
        implementation=artifact('scripts/v16/b1_transfer.py'),
        prereg=artifact(DOCS/'PREREG_v16_B1.md')))
    for n in ctx['parameters']['lengths']:
        x=rng.normal(0,.05,(n,2));v=.63*x
        for variant in ['B1-0','B1-C']:
            for gain in [1.,.5,2.,100.,1e-4]:
                y,d=transfer(x,v,v*gain,variant)
                expected=x*np.clip(gain,LOCK.ratio_min,LOCK.ratio_max)
                err=float(np.max(np.abs(y-expected)))
                checks.append(dict(control='identity_gain_clamp',frames=n,variant=variant,
                    gain=gain,max_abs_error=err,passed=err<1e-9))
            y,d=transfer(x,v,-v,variant)
            expected=x if variant=='B1-0' else -x
            err=float(np.max(np.abs(y-expected)))
            checks.append(dict(control='polarity_phase',frames=n,variant=variant,max_abs_error=err,passed=err<1e-9))
            gains=np.array([.4,2.5]);y,d=transfer(x,v,v*gains,variant)
            err=float(np.max(np.abs(y-x*gains)))
            checks.append(dict(control='independent_stereo_gain',frames=n,variant=variant,max_abs_error=err,passed=err<1e-9))
            y,d=transfer(x,np.zeros_like(v),v,variant)
            checks.append(dict(control='zero_denominator',frames=n,variant=variant,
                passed=bool(np.isfinite(y).all() and all(c['zero_vae_channel'] for c in d['channels']))))
            z=np.zeros_like(x);y,d=transfer(z,z,z,variant)
            checks.append(dict(control='silence',frames=n,variant=variant,passed=bool(np.max(np.abs(y))==0)))
        controls=comparators(x,x,x)
        checks.append(dict(control='comparator_noop',frames=n,
            passed=all(np.max(abs(y-x))<1e-12 for y in controls.values())))
    try:
        ensure_realdata_gates(read(OUT/'step0/result.json'),read(OUT/'step0/parity-result.json'))
        checks.append(dict(control='inherited_fail_gates_rejected',passed=False))
    except RuntimeError as error:
        checks.append(dict(control='inherited_fail_gates_rejected',passed=True,reason=str(error)))
    good_step=dict(status='PASS',ready_for_B1=True,expected=1400,completed=1400,
        lag_flagged_files=14,stochasticity_status='PASS')
    good_parity=dict(status='PASS',samples=50,failed_checks=0,relative_tolerance=1e-6)
    for mutation in ['too_many_flags','incomplete','bad_tolerance','failed_parity','missing_encoding']:
        a,b=good_step.copy(),good_parity.copy()
        if mutation=='too_many_flags':a['lag_flagged_files']=15
        if mutation=='incomplete':a['completed']=1399
        if mutation=='bad_tolerance':b['relative_tolerance']=1e-5
        if mutation=='failed_parity':b['failed_checks']=1
        if mutation=='missing_encoding':a.pop('stochasticity_status')
        try: ensure_realdata_gates(a,b);passed=False
        except RuntimeError:passed=True
        checks.append(dict(control='gate_fail_closed',mutation=mutation,passed=passed))
    result=dict(utc=now(),status='PASS' if all(c['passed'] for c in checks) else 'FAIL',
        checks=checks,total=len(checks),passed=sum(c['passed'] for c in checks),
        realdata_scored=False,realdata_gate_changed=False)
    put(dest/'result.json',result)
    record(ctx,'v16_b1_synthetic_controls',[dest/'intent.json',dest/'result.json'],
        status=result['status'],split='synthetic',seed=20261108)
    print(json.dumps({k:v for k,v in result.items() if k!='checks'}))
    assert result['status']=='PASS'


if __name__=='__main__':main()
