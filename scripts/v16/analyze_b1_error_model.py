"""Analytical quotient/additive error model; no waveform or dataset scoring."""
from common import *
import numpy as np
import sympy as sp
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def main():
    ctx=launch('b1-error-model-analysis',__file__,parameters=dict(
        scope='symbolic_identity_and_illustrative_curves',dataset_reads=0,metric_calls=0,
        new_gpu_hours=0,formula_changed=False,regime='unclamped, nonzero-denominator complex coefficients'))
    dest=OUT/'b1-error-model-analysis';dest.mkdir()
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],
        prereg=artifact(DOCS/'PREREG_v16_B1.md'),implementation=artifact('scripts/v16/b1_transfer.py')))
    x,c,a,ev,es=sp.symbols('x c a ev es',nonzero=True)
    v=a*x+ev;s=a*c+es
    quotient=x*s/v;additive=s+x-v
    identities={
        'quotient_error':sp.factor(quotient-c),
        'quotient_noise_expansion':sp.factor((quotient-c)-(x*es-c*ev)/(a*x+ev)),
        'additive_error':sp.factor(additive-c),
        'additive_noise_expansion':sp.factor((additive-c)-((a-1)*(c-x)+es-ev)),
        'shared_multiplicative_quotient_error':sp.simplify((quotient-c).subs({ev:0,es:0})),
        'shared_multiplicative_additive_error':sp.factor((additive-c).subs({ev:0,es:0}))}
    checks=dict(quotient_identity=identities['quotient_noise_expansion']==0,
        additive_identity=identities['additive_noise_expansion']==0,
        perfect_multiplicative_quotient=identities['shared_multiplicative_quotient_error']==0,
        additive_edit_bias=sp.expand(identities['shared_multiplicative_additive_error']-(a-1)*(c-x))==0)
    g=sp.symbols('g',real=True)
    output=sp.simplify((additive/x).subs({c:g*x,ev:0,es:0}))
    checks['additive_gain_toward_identity']=sp.expand(output-(1+a*(g-1)))==0
    phi=sp.symbols('phi',real=True)
    phase_error_sq=sp.simplify(sp.expand_complex((1-sp.exp(sp.I*phi))*(1-sp.exp(-sp.I*phi))))
    checks['magnitude_phase_error_identity']=sp.simplify(sp.expand_trig(phase_error_sq-4*sp.sin(phi/2)**2))==0
    # Figure curves are selected illustrative parameters, not fitted estimates.
    gains=np.linspace(.1,3,301);attenuations=(.25,.5,1.)
    fig,axs=plt.subplots(1,3,figsize=(12,3.75),layout='constrained')
    axs[0].plot(gains,gains,color='black',lw=2,label='Target = ideal quotient')
    for attenuation in attenuations:
        axs[0].plot(gains,1+attenuation*(gains-1),label=f'Additive, a={attenuation:g}')
    axs[0].set(xlabel='Desired positive edit gain g',ylabel='Resulting gain',title='Shared multiplicative codec, no residual')
    axs[0].legend(fontsize=7);axs[0].grid(alpha=.2)
    atten=np.linspace(.1,1,201)
    axs[1].plot(atten,1/atten,color='#ae3838',lw=2)
    axs[1].set(xlabel='Codec coefficient magnitude |a|',ylabel='Small-noise amplitude factor 1/|a|',
        title='Quotient residual can be amplified')
    axs[1].grid(alpha=.2)
    phases=np.linspace(0,np.pi,201)
    axs[2].plot(phases/np.pi,2*np.sin(phases/2),color='#355c91',lw=2)
    axs[2].set(xlabel='Desired phase change / pi',ylabel='B1-0 coefficient error / |C|',
        title='Magnitude transfer retains input phase')
    axs[2].grid(alpha=.2)
    fig.suptitle('Analytical coefficient model only — no dataset result, STFT consistency or export guarantee',fontsize=10)
    fig.savefig(dest/'analytical_error_model.png',dpi=180)
    fig.savefig(dest/'analytical_error_model.svg');plt.close(fig)
    curves=dict(gain=gains.tolist(),additive={str(k):(1+k*(gains-1)).tolist() for k in attenuations},
        codec_magnitude=atten.tolist(),small_noise_factor=(1/atten).tolist(),phase_radians=phases.tolist(),
        relative_magnitude_phase_error=(2*np.sin(phases/2)).tolist())
    put(dest/'curves.json',curves)
    result=dict(utc=now(),status='PASS' if all(checks.values()) else 'FAIL',checks=checks,
        identities={k:str(v) for k,v in identities.items()},additive_gain=str(output),
        phase_error_squared=str(phase_error_sq),sympy_version=sp.__version__,
        visual_review='PENDING',scope=ctx['parameters']['scope'],dataset_reads=0,new_gpu_hours=0,
        no_novelty_or_efficacy_claim=True,limitations=['Conditional coefficient model, not an identified VAE law',
            'Near-zero floor and ratio clamp are excluded from the exact quotient identities',
            'STFT synthesis consistency, clipping and PCM quantization require separate treatment'])
    put(dest/'result.json',result)
    record(ctx,'v16_b1_error_model_analysis',[p for p in sorted(dest.iterdir()) if p.is_file()],status=result['status'])
    print(json.dumps(result));assert result['status']=='PASS'


if __name__=='__main__':main()
