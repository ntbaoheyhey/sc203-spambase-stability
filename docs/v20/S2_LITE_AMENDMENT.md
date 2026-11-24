# S2-lite implementation amendment — authorized C2

## v20c FAD-only reproduction amendment — approval 2026-11-10 08:40Z

User approval recorded in AUTHORIZATION.md at commit 83f9c048 permits absolute error <= 1e-6 only for the nine Table 3 FAD baseline-reproduction cells. All 138 fidelity-budget points and confidence limits, and all 27 Table 3 KL/mel-SSIM/PQ means retain their original requirements (point error <= 1e-9; exact committed CIs). No scientific criterion, Holm family, bootstrap, metric request or official-test sample changes. The original stopped receipt remains immutable. Recompute baseline reproduction into v20c/baseline-reproduction.json and commit its passing receipt before the first fixed-B1 value is read. Official fixed-B1 and C* analyses each require an exclusive, non-replayable intent and per-group result seals; no audio scorer is invoked. C* stays EXPLORATORY, with validation-absent targets unresolved and separately reported.

Registered 2026-11-10T06:46:55.582091+00:00, before reading any fixed-B1 test value in v20b. C2 authorizes an independent minimal implementation of the existing specification, one official fixed-B1 run followed by one C* analysis. No metric request, audio render, threshold, scientific lock, sample or comparator changes. The v20a authorization is read and preserved; the complete v20b user instruction supplies C2/C3 scope. C* remains EXPLORATORY.

## Locked criteria, verbatim from PREREG_v16_B1.md

A B-variant **beats SonicMaster** on a test set if **all** hold:
1. mel-SSIM(B) − mel-SSIM(S): per-source bootstrap 95% CI lower bound > 0.
2. PQ(B) − PQ(S) ≥ −0.10 (point estimate). Also report the CI.
3. KL(B) ≤ 1.05 × KL(S).
4. B beats **both** copy-input X and the 0.5 blend on at least one fidelity metric among mel-SSIM, MR-STFT and LSD (CI-supported).
5. Reported for All **and** per degradation type, with no cherry-picking: every pre-registered breakdown is shown.
6. **Target-degradation guard** (the teammate's definition from VRG_PILOT_REPORT.md): mean normalized worsening of the degradation-specific attributes vs S is ≤ 0.02. Per-attribute worsening is ≤ 0.05 wherever the attribute has ≥10 samples and ≥5 sources; smaller groups are reported. Clip stays excluded until WS1 unifies the clipping evaluator.
7. B must beat **VRG-residual λ=1** on mel-SSIM or on the target guard without losing on the other. This is the proof that B1 is not just the additive residual.

Outcomes:
- **Partial win:** criteria 1–4 hold for a pre-registered subset of degradation types. This justifies B1-route, which must then be selected on val.
- **Stop B1 → B2/C:** mel-SSIM gain < 0.02 in every type, **or** PQ drop > 0.10 everywhere. The Fidelity Budget analysis is still delivered.


## Locked comparators and metrics, verbatim

- copy-input X;
- VAE roundtrip V;
- SonicMaster S;
- **0.5·X + 0.5·S** waveform blend (trivial-blend control);
- the teammate's post-hoc comparators, with coefficients fixed from their validation (not re-tuned): **blend α=0.1**, **VRG-residual λ=0.25**, **VRG-residual λ=1** (the additive form of B1);
- **oracle-best-of {X, S, B1-0, B1-C} per sample by mel-SSIM to C**, labelled **upper bound, not a method**.

**Metrics:**
- Table 3: FAD-CLAP (CPU v2), KL, mel-SSIM, Audiobox PQ.
- Table 1/2 attributes with the **canonical unified evaluator**.
- Plus MR-STFT and LSD.


## Exact registered analysis contract

23 groups: All, Single, Double, Triple, then attribute:clarity, boom, airy, bright, dark, mud, warm, vocal, mic, xband, comp, punch, small, big, mix, real, volume, stereo, clip. Every group and absent cell is retained. The canonical clipping evaluator was subsequently unified (CLIP_EVALUATOR_UNIFIED.md), so clip is included under that existing authorization; the original wording above is retained verbatim.

Five scalar metrics: ssim, pq, kl_x1000, mr_stft, lsd; the 19 named target-attribute errors; group-level fad_clap. Fixed Holm family: 23 × 25 × 2 methods × 4 comparators = 4600 slots. The frozen selected contract retains its separate 2300-slot C* family. Four inferential comparators: sonicmaster, input, blend_0p5, vrg_residual_1. All remaining registered branches and oracle upper bound are descriptive controls, not additional selected methods.

Source bootstrap: exactly 1000 resamples, seed 20261108, source IDs sorted as strings, draw N sources with replacement with every variant of a drawn source retained and multiplicities respected. Reinitialize the generator for each contrast/group, as b1_statistics.py; 95% percentile intervals use [0.025, 0.975]. Sample-weighted means and contrasts retain unequal numbers of group members per source. Scalar raw one-sided p uses the registered cluster-t approximation with source-count minus one degrees of freedom and cluster residual sums. Degenerate or absent contrasts remain nonestimable, reserving Holm slots at p=1. Stable ascending Holm step-down, cumulative maximum, capped at 1; report raw and adjusted p. Criteria 1/4 use their locked percentile CIs, not invented simultaneous intervals. Criterion 4 requires one common fidelity metric beating both X and blend0.5. Criterion 7 uses the registered point dominance (one strict improvement, neither point worse), with uncertainty reported separately.

Target guard: for each targeted attribute, positive part is taken AFTER averaging candidate-minus-S errors over the same labelled samples, then divided by the normalization denominator. Mean over all present included attributes; mean limit 0.02, supported-attribute limit 0.05 (at least 10 samples and 5 sources). Denominator floor 1e-6; missing or too-small denominator is unresolved, never imputed. Fixed B1 uses the same cohort's mean X error, explicitly descriptive; C* uses only the frozen official-validation denominators below, including in bootstrap draws. No test normalization is imported into C*. The seven validation-absent labels are reported separately with raw errors and unresolved normalized guards.

Frozen C* normalizers: `{"airy": 0.0023584498998768886, "boom": 0.2532524313442534, "bright": 0.009668725142631526, "clarity": 0.009732495043271316, "comp": 0.03792459151975412, "dark": 0.08221109796006085, "mic": 0.16624506852691967, "mud": 0.4915200201115779, "punch": 0.14009073671336947, "vocal": 0.24012273437051201, "warm": 0.4797339895638736, "xband": 0.14558531991492693}`.

FAD uses stored canonical CPU-v2 CLAP vectors and the locked paired/repeated-clean reference, with source resampling and no new encoder call. All FAD family slots remain present. The group-level aggregate and guard bootstrap definitions are those in b1_aggregate_statistics.py / b1_selected_aggregates.py; implementation equivalence is validated on synthetic data before official values are read.

The approved KL/PQ/lag amendment remains exactly active: preserve original failed receipts and external discrepancies, canonical unchanged upstream functions on the 1320960-frame prefix at 44100 Hz stereo, original relative timing, no shifting/warping/discarding samples, lag-flagged/unflagged descriptive strata outside the Holm family, no tuning or choosing on test. Preserve the 139 KL discrepancies, four PQ discrepancies and 387 lag flags. Sources: GATE_AMENDMENT_AUTHORIZED.md/json and the exact pinned proposal/addendum. Prior failed S2 attempts remain untouched.

Validation order: (a) planted synthetic effects, clustered bootstrap, Holm, every criterion's pass/fail/unresolved logic; commit receipt; (b) original-support published fidelity-budget and Table 3 X/V/S reproduction from the original stored scores, point tolerance 1e-9 and exact committed CIs or explained RNG consumption; commit receipt; (c) one fixed-B1 canonical analysis; (d) one C* canonical analysis. Original reproduction and canonical comparison tables are kept separate. No result is a selection decision.

Source hashes are recorded in `outputs/v16_20261108T162135Z/v20b/preparation.json`. Source documents and canonical numerical files remain unchanged.
