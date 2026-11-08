# What quotient and additive transfer assume

This is a conditional coefficient calculation, not a measured codec model,
novelty result, method selection or authorization to score B1. Six symbolic
identities were verified in the inherited 22:11Z receipt. The existing figure
was visually reviewed at 22:21Z: all three panels, axes, legends and the explicit
analytic-only caption are readable, with no clipped labels.

For one complex STFT coefficient, let x be the input and c the desired restored
coefficient. Suppose v = a x + e_v and s = a c + e_s, with a shared nonzero
complex factor a. The residuals allow the two codec paths to differ. Away from
the denominator floor and clamp, complex quotient and additive transfer obey

    y_q - c = (x e_s - c e_v) / (a x + e_v)
    y_add - c = (a - 1)(c - x) + e_s - e_v.

If both residuals vanish, the quotient returns c, whereas the additive control
retains an edit-dependent bias. For real attenuation 0 < a < 1 and a positive
desired gain c = g x, the additive result has gain 1 + a(g - 1), pulled toward
the unchanged input. This gives a possible mechanism for apparent fidelity
recovery that partially undoes an intended edit. It does not prove that this
model describes the teammate's observed guard failure.

The quotient has its own failure mode. For |e_v| <= rho |a x| with rho < 1,
the reverse triangle inequality gives

    |y_q - c| <= (|e_s| + |c/x| |e_v|) / ((1-rho)|a|).

Thus weak codec coefficients amplify residual error; a shared codec alone does
not establish shared multiplicative error. The registered floor and ratio clamp
bound parts of the arithmetic but introduce bias outside this ideal regime.
These equations do not change either constant or provide a fitted confidence
threshold or router.

Even with perfect shared complex distortion, B1-0 transfers only magnitude.
It requests |c| exp(i arg x). If phi = arg c - arg x, its coefficient error is
2 |c| |sin(phi/2)|. A valid phase-changing edit can therefore violate magnitude
transfer's ideal reconstruction without any inserted delay. This is separate
from physical alignment, which remains unresolved in the actual data.

![Conditional coefficient model](../../outputs/v16_20261108T162135Z/b1-error-model-analysis/analytical_error_model.png)

The plotted attenuation/gain/phase values are illustrative choices, not estimates
from validation or test. The middle panel's 1/|a| is the small-residual sensitivity
factor; it is not a measured output error. The black ideal-quotient line and the
green a=1 additive line coincide by construction.

Arbitrary edited STFT arrays need not be consistent with a waveform. iSTFT
projection, overlap, denominator floors, clamp, time-varying effects, export
clipping and PCM16 quantization are outside this coefficient identity. The
preregistered comparison therefore evaluates rendered audio and the target guard
with all comparators. Neither this calculation nor the baseline S–V similarity
demonstrates that B1 improves SonicMaster.

Evidence: `outputs/v16_20261108T162135Z/b1-error-model-analysis/{intent,result,curves}.json`
and `scripts/v16/analyze_b1_error_model.py`. No dataset was read and no metric
or new GPU hour was used. This algebra supplies interpretation for the existing
fixed hypotheses; it supplies no new efficacy or first-invention claim.
