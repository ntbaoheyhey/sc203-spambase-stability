"""Lock deployable listening conditions using the preregistered validation rule."""
from common import *
import numpy as np
from scipy.stats import rankdata


def main():
    ctx = launch('listening-conditions', 'scripts/v15/listening_plan.py', device='local-plan')
    assert read(OUT/'listening/identity/result.json')['status']=='PASS'
    manifest = read(V12/'pilot-cache-manifest.json')
    cache = manifest['cache']; assert sha(cache['path'])==cache['sha256']
    y=np.load(cache['path'],allow_pickle=False)['y']
    alpha=np.array([0,.25,.5,.75,1,1.25]); direction=[1,-1,-1]
    ranks=np.mean([(rankdata(-direction[m]*y[:,:,m],axis=1,method='average')-1)/5 for m in range(3)],axis=0).mean(0)
    pq=y[:,:,4].mean(0); feasible=pq>=pq[4]-.10
    j=min(np.flatnonzero(feasible),key=lambda k:(ranks[k],alpha[k]))
    result={'utc':now(),'prereg':artifact(DOCS/'PREREG_v15.md'),'cache':cache,
        'rule':'mean within-source rank over mel/MR/LSD; mean validation PQ >= SonicMaster mean minus0.10; tie smaller alpha',
        'validation_sources':64,'alpha_grid':alpha.tolist(),'mean_reference_rank':ranks.tolist(),'mean_pq':pq.tolist(),
        'pq_feasible':feasible.tolist(),'fixed_alpha':float(alpha[j]),
        'conditions_required':['HiddenReference','LowAnchor','Copy','SonicMaster','FixedBlend','Loudness_DSP'],
        'M3_status':'omitted: R2/P1-full and deployable FROZEN_SELECTION unavailable; no target oracle or unapproved refit',
        'Apollo_status':'optional separate add-on only if full validation and fresh-clip outputs become available before package lock',
        'DSP_note':'linear gain only; after per-condition loudness matching DSP is expected to coincide with Copy up to quantization, retained as blinded consistency control',
        'fixed_blend_note':'If locked rule selects alpha0 or1, retain exact endpoint as blinded duplicate; never change alpha for a more interesting result',
        'clip_seconds':[10,20],'fade_ms':10,'loudness_lufs':-23,'common_peak_limit_dbfs':-1,
        'no_new_model_selection':True,'human_scores_seen':False,'test_scored':False}
    put(OUT/'listening/conditions-plan.json',result)
    record(ctx,'v15_listening_conditions',[OUT/'listening/conditions-plan.json'])
    print(json.dumps({'fixed_alpha':result['fixed_alpha'],'mean_rank':ranks.tolist(),'feasible':feasible.tolist()}))


if __name__=='__main__':main()
