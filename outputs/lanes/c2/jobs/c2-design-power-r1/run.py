"""Synthetic prospective power only; numerical execution is Kaggle-only."""
import hashlib
import json
from pathlib import Path
import time


def run(spec):
    working = Path('/')/'kaggle'/'working'
    assert working.is_dir(), 'Numerical design calculations run on Kaggle only'
    assert spec['synthetic_only'] and spec['seed'] == 20261120
    import numpy as np
    import scipy
    from scipy.stats import nct, t
    started = time.monotonic()
    output = working/'c2-power'
    output.mkdir(exist_ok=True)

    def power(n, alpha, dz):
        critical = t.ppf(1-alpha, n-1)
        return float(nct.sf(critical, n-1, dz*np.sqrt(n)))

    sensitivity = [dict(n=n, alpha=alpha, standardized_excess=dz, power=power(n,alpha,dz))
        for n in spec['sample_sizes'] for alpha in spec['alphas'] for dz in spec['standardized_excess']]
    raw_pq = [dict(n=240, alpha=alpha, true_gain=gain, margin=.10, paired_sd=sd,
        power=power(240,alpha,(gain-.10)/sd))
        for alpha in spec['alphas'] for gain in [.10,.15,.20,.25,.30] for sd in [.25,.50,.75]]
    safety = [dict(n=240, alpha=alpha, true_change=0, margin=-.05, paired_sd=sd,
        power=power(240,alpha,.05/sd))
        for alpha in spec['alphas'] for sd in [.10,.20,.30,.50]]
    rng = np.random.default_rng(spec['seed'])
    joint = []
    n, trials, critical = 240, spec['trials'], t.ppf(.975,239)
    for distribution in ['normal','multivariate_t5']:
        for rho in [0.,.5,.9]:
            for dz in [.15,.25,.30]:
                successes = 0
                for start in range(0,trials,100):
                    size = min(100,trials-start)
                    common = rng.normal(size=(size,n,1))
                    independent = rng.normal(size=(size,n,4))
                    noise = np.sqrt(rho)*common+np.sqrt(1-rho)*independent
                    if distribution == 'multivariate_t5':
                        noise *= np.sqrt(3/rng.chisquare(5,size=(size,n,1)))
                    differences = noise+dz
                    statistics = differences.mean(axis=1)/(differences.std(axis=1,ddof=1)/np.sqrt(n))
                    successes += int(np.all(statistics>critical,axis=1).sum())
                probability = successes/trials
                joint.append(dict(n=n, endpoints=4, alpha=.025, distribution=distribution,
                    correlation=rho, standardized_excess=dz, trials=trials,
                    all_gates_power=probability, monte_carlo_se=float(np.sqrt(probability*(1-probability)/trials))))
    checks = dict(null_alpha=all(abs(power(240,a,0)-a)<1e-10 for a in spec['alphas']),
        increases_with_n=power(480,.025,.25)>power(240,.025,.25)>power(80,.025,.25),
        multiplicity_reduces_power=power(240,.00625,.25)<power(240,.025,.25))
    assert all(checks.values())
    result = dict(status='COMPLETE_C2_SYNTHETIC_POWER', synthetic_only=True,
        observed_data_used=False, audio_decoded=False, model_inference=False, gpu_requested=False,
        spec_sha256=hashlib.sha256(json.dumps(spec,sort_keys=True).encode()).hexdigest(),
        plan_sha256=spec['plan_sha256'], seed=spec['seed'], numpy=np.__version__, scipy=scipy.__version__,
        noncentral_t_sensitivity=sensitivity, raw_pq_sensitivity=raw_pq,
        noninferiority_sensitivity=safety, joint_gate_monte_carlo=joint, checks=checks,
        assumptions='Idealized source-level paired differences; no empirical variance; no guarantee of bootstrap coverage or extractor validity',
        wall_s=time.monotonic()-started)
    (output/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps(dict(event='C2_SYNTHETIC_POWER_COMPLETE', checks=checks)),flush=True)

run({'synthetic_only': True, 'seed': 20261120, 'trials': 10000, 'sample_sizes': [24, 48, 80, 144, 240, 360, 480], 'alphas': [0.025, 0.00625], 'standardized_excess': [0, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5], 'plan_sha256': '8c1ec9e9242dfb172663a1489f3e2620d67e9bce4b8c13440f740147b9a60783'})
