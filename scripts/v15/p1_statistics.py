"""P1 gate algebra: keep every metric and PQ attached to the same waveform."""
import numpy as np

METRICS=['mel_ssim','mr_stft','lsd','si_sdr','pq']
DIRECTION=np.array([1,-1,-1,1,1])
THRESHOLD=np.array([.02,.05,.5,1,.10])


def metric_oracle(values, embeddings, metric_index):
    """Six scalar candidates, ties resolved in ascending alpha order."""
    assert values.ndim==3 and values.shape[1:]==(6,5)
    assert embeddings.shape[:2]==values.shape[:2]
    choice=np.argmax(values[:,:,metric_index]*DIRECTION[metric_index],axis=1)
    selected=values[np.arange(len(values)),choice]
    selected_embeddings=embeddings[np.arange(len(values)),choice]
    return selected,selected_embeddings,choice


def gate_candidate(mean, copy, model, fad=None, copy_fad=None, model_fad=None):
    """Locked P1 feasibility gate, not the final method-improvement criterion."""
    mean,copy,model=map(np.asarray,[mean,copy,model])
    pq_ok=bool(mean[4]>=max(copy[4],model[4])-.10)
    ref_wins=[METRICS[j] for j in range(4)
              if all(DIRECTION[j]*(mean[j]-base[j])>THRESHOLD[j] for base in [copy,model])]
    if fad is not None:
        assert copy_fad is not None and model_fad is not None
        if all(base-fad>max(.01,.1*base) for base in [copy_fad,model_fad]):
            ref_wins.append('fad_clap_v2')
    return {'pq_constraint':pq_ok,'reference_practical_wins_vs_both':ref_wins,
            'pass':bool(pq_ok and ref_wins),
            'interpretation':'P1 oracle feasibility only; not Pareto method improvement or held-out evidence'}
