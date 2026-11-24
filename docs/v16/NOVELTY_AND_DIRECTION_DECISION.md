# Direction decision v16

## Recommendation and evidence boundary

**Keep B1 as the primary controlled hypothesis, but do not claim a method win or begin selection while Step0/evaluator gates fail.** Complete the alignment and numerical provenance investigation, retain the fixed formulas and every test source, and report the honest result. B1-learned is a later conditional pilot; B2 remains design-only. C is an official-val oracle for reversible effects while B1 waits. No alternative is authorized for a large run by this document.

The mandatory reading requirement is complete: fifteen new full-text sources, eleven first posted in 2024–2026; details in `LIT_REVIEW_v16.md` and the research receipt. Committing both documents satisfies the reading gate G-R. It does not override Step0, validation-only selection, GPU limits or the freeze-before-test rule.

Verified empirical premise: the baseline roundtrip loses fidelity, and S is spectrally closer to V than X. That is evidence to investigate a shared codec contribution, not proof that the error is multiplicative. The teammate's residual λ=1 improves SSIM but fails the edit-preservation guard; the ratio must outperform this comparator without concealing undoing corrections. No B1 score exists at this decision.

## Comparison of directions

All gains and costs below are **assumptions/planning estimates**, not pilot measurements. Existing run1400 and val64 caches require zero additional inference T4-hours. Metric runtimes still need measurement.

| Direction | Expected fidelity gain | PQ risk | Novelty against read literature | New T4-h | Main risk | Possible A/A* argument |
|---|---|---|---|---|---|---|
| B1 fixed spectral quotient | Potential gain for EQ/gain; unknown for phase/noninvertible effects | Moderate–high: artifacts and under-correction | Narrow paired restored/roundtrip edit estimate; masking itself established | 0 for cached audio; CPU metrics | Alignment, unstable bins, reconstruction consistency, guard failure | Demonstrated edit-preserving recovery with mechanism and strong controls; current evidence insufficient |
| B1-learned ≤5M post-net | Potentially learns reliable edit/detail paths; unmeasured | High if ideal-latent training differs from real S | Generic learned masks not novel; codec-paired constraints might be | Pilot ≤2 approved, only within ledger and conditional gates | Domain mismatch; overfit a small train sample; loss gaming | Consistent gains beyond ratio/residual with held-out edit fidelity and listening |
| B2 input-conditioned decoder | Potentially higher ceiling than fixed postprocessing | High: bypass may copy degradations or ignore edited latents | Direct precedent Asymmetric VQGAN; audio decoder fidelity already studied | 0 for design; training cost UNVERIFIED and not launched | Frozen latent compatibility; memory; stereo/phase losses | An edit-aware audio decoder that preserves changes, with evidence beyond generic skips |
| C parametric/generative hybrid | High ceiling for known reversible EQ/gain; limited for clipping/mono/reverb | Low for exact reversible oracle; higher for estimated effects | Blind DDSP and diffusion inverse effects already established | 0 CPU oracle; learned cost unmeasured, not approved at scale | Wrong effect family/order; unknown normalization; noninvertibility | Joint operator uncertainty and restoration evidence; oracle alone is not a method |
| D content-preserving sampling guidance | May prevent content drift; cannot recover information already discarded by decoder | Moderate: guidance may suppress valid edits | Substantial precedent in v12 guidance and 2026 RSB | Cost unmeasured; no launch under v16 | Full flow/model changes; guidance tuning; decoder floor remains | Only a new audio-specific constraint with strong measured gain could justify it |
| E analysis-only paper | No method improvement | None from new audio processing | Codec controls, FAD bias and trade-offs already known; dataset-specific synthesis | 0 GPU | Descriptive analysis insufficient for target venue | Strong reproducibility/measurement study; useful deliverable, not the requested method contribution |
| F latent restructuring (Re-Bottleneck) | May improve representation structure, not necessarily fidelity | High compatibility risk with frozen flow | Direct 2025 precedent | Published variant <48 L40S-h plus downstream retraining; T4 conversion unknown | Latent mismatch; still passes through original decoder | Requires a different compatibility mechanism; lower priority than B1 |
| G global latent mean shift | Task-dependent in bandwidth-extension precedent; unmeasured on SonicMaster tasks | Unknown on these tasks | Direct ISMIR 2026 precedent, not a new method here | Unestimated; no pilot launched | Requires a fitted clean/degraded train statistic; decoder remains; task dependence | Comparator or representation analysis; not an independent B1 novelty claim |

## Rubric audit

The prompt calls v12's rubric seven criteria out of 21. The actual v12 document has six scored criteria out of 18 plus a separate seventh “prior pilot does not refute it” column. For v16 we explicitly include that existing seventh column, each 0–3: literature support, preliminary evidence, feasibility, verified novelty, TA fit, low risk, and not refuted by prior pilots. This is a prospective judgement, not a measured outcome.

| Direction | Literature | Evidence | Feasibility | Novelty | TA fit | Low risk | Prior pilot | /21 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| B1 | 3 | 2 | 2 | 1 | 3 | 1 | 2 | **14** |
| B1-learned | 3 | 1 | 2 | 1 | 3 | 1 | 2 | 13 |
| B2 | 3 | 1 | 1 | 1 | 3 | 1 | 2 | 12 |
| C | 3 | 1 | 2 | 1 | 3 | 1 | 2 | 13 |
| D | 3 | 0 | 1 | 0 | 3 | 1 | 1 | 9 |
| E | 3 | 3 | 3 | 0 | 2 | 3 | 3 | 17 |
| F | 3 | 0 | 1 | 0 | 2 | 1 | 1 | 8 |

**Method-direction threshold ≥15/21: FAIL at present.** B1's feasibility is reduced by unresolved Step0/parity gates and novelty remains unproven; increasing scores to clear the threshold would not create evidence. E's 17/21 reflects feasibility of an analysis deliverable, and does not meet the user's method-improvement goal or establish A/A* readiness. The recommendation is to finish the authorized B1 falsification experiment if its technical gates can be resolved; do not substitute a paper-readiness claim. C oracle and B2 design remain useful bounded work during waiting. No B1-learned training is recommended before these uncertainties are reviewed.

## Defensible claim and closest precedents

Candidate claim, explicitly **unverified** until the locked test criteria hold: “A paired restored/roundtrip estimate from a frozen music generative codec can transfer intended mastering edits to the original signal while retaining detail, outperforming direct additive residual and input blending under fidelity, perceptual-quality and target-attribute constraints.” The exact S/V construction is the hypothesis; the claim is not that generative masks, input preservation or conditional decoders are new.

Closest required citations are Bando et al. (2018, VAE-derived Wiener mask applied to observations), Liu et al. AudioSR (2023, reliable input-band replacement), Zhu et al. Asymmetric VQGAN (2023, source-conditioned decoder), Evans et al. Stable Audio Open (2024, codec-only controls and decoder training), Wang et al. Back to Ear (2025, audio VAE fidelity/phase), Bralios et al. Re-Bottleneck (2025, post-hoc latent adaptation), Yao et al. RSB (2026, fidelity-preserving training guidance), Peladeau–Peeters (2024) and Moliner et al. (2025, inverse effects). Richter et al. (2025) motivates independent quality checks; Chong–Forsyth (2020) and Gui et al. (2024) pre-empt FAD∞ novelty. Full citations and read sections are in the review.

## What would change the recommendation

Resolve alignment without using C or choosing a favorable test subset; reproduce the baseline evaluator at the locked tolerance; evaluate fixed B1-0/B1-C plus all registered controls; then select parameterized configurations only on official val, with five-fold source CV, importance and a committed freeze. Report every degradation type, source-clustered intervals, multiplicity and the edit guard. Training needs an official-train manifest, measured memory/runtime and a real-S validation mismatch check. Listening remains necessary evidence of artifacts and preference; recruiting belongs to the human.

If a fixed B1 result fails, preserve that negative result and the fidelity budget. The technical gates currently prevent a result; a blocked experiment is not scientific evidence that B1 loses. This distinction must remain in the TA addendum.

## Additional precedent read after the original decision

Koops, Tan and Quinton, *On the Geometry of Music Bandwidth Extension in Latent
Spaces of Audio Codecs* (ISMIR 2026; arXiv:2608.03721v1), is archived and discussed
in `LIT_REVIEW_v16_SUPPLEMENT.md`. Its global displacement is estimated from
paired training latents, then applied before decoding. B1 estimates a sample's
edit from S/V after decoding and applies it to X. Those are materially different
constructions, but cheap codec arithmetic and probing representation geometry
are established precedents. The additional source does not establish efficacy,
justify increasing B1's 14/21 rubric, or authorize executing G. The fifteen-source
reading gate and original recommendation are retained.
