# Perception-distortion source audit and reporting limits

Verified against Yochai Blau and Tomer Michaeli, *The Perception-Distortion
Tradeoff*, arXiv:1711.06077v4, 25 October 2020, the extended version of the
CVPR 2018 paper. Primary source: https://arxiv.org/abs/1711.06077v4.

Reading scope: abstract, sections 1-5 and section 6 through Definitions 4-5
and the evaluation setup; Appendix E (proof of Theorem 2) and Appendix F
(proof of Theorem 3). Pages 5 and 6 were also visually inspected, including
Figures 5-6 and theorem statements. This is a **selective** reading of the
extended version. Unread experimental details, other appendices and reference
entries are not certified as read. It remains a reused source and adds zero
to the original fifteen-new-source count. Section/theorem numbers below refer
to v4, not an assertion about the pagination of the 2018 proceedings.

## What the theorem supports

Equation 10 minimizes a divergence between the clean and reconstructed output
distributions over all conditional estimators, under an expected-distortion
constraint. Theorem 2 says this optimum is non-increasing as the allowable
distortion grows. Convexity additionally requires the divergence to be convex
in its second argument. Monotonicity follows from nested feasible sets; it
does not state that every measured pair of algorithms trades one score for
the other. Simultaneous improvements remain possible away from the optimum.

Appendix E, Equation 43 mixes **conditional distributions**: randomly choose
which estimator supplies an output. It does not average two output waveforms.
Consequently the theorem neither guarantees that B1-alpha waveform blending
traces a convex metric curve nor makes a straight line between plotted methods
an achievable performance curve. Each alpha candidate requires its own
rendered-audio evaluation, selected only on official validation.

Theorem 3's factor-two MSE bound uses posterior sampling and a squared-error
distortion. It is not a numerical bound on mel-SSIM, Audiobox PQ, FAD, or the
SonicMaster codec, and provides no value for the project's allowed PQ drop.

## Application to SC203

Audiobox PQ is a learned per-clip quality estimate, not the exact distribution
divergence in Equation 10. Mel-SSIM is a task-specific full-reference proxy.
Neither these two scores nor FAD establish that the plotted methods reach a
population optimum. Section 6's dominance/admissibility is relative to the
compared algorithms and the chosen metrics. A finite sample adds uncertainty.

The mel-SSIM/PQ figure must be described as an empirical metric comparison.
If nondominated points are marked, label them "nondominated among evaluated
methods (point estimates)". Any connecting line is a visual guide only.
Include every preregistered method and comparator; show source-bootstrap
uncertainty and separately evaluate all seven locked win criteria. A method
passing the allowed PQ noninferiority margin can still have lower PQ, so a
protocol win is not automatically strict two-axis Pareto dominance.

Report flagged/unflagged timing strata only as diagnostics under any explicitly
approved amendment; no stratum selection is authorized by this theoretical
audit. A fidelity gain with PQ loss would be an observed metric tradeoff, not
proof that B1 maps the optimal perception-distortion frontier. Listening and
the edit-specific guard remain necessary checks of different properties.

Original Step0/parity gates, all success thresholds, original D1 bytes and
all prior failures remain unchanged. No official audio or metric was read.
Evidence: `outputs/v16_20261108T162135Z/perception-distortion-review/result.json`.
