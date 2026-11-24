# M1: prompt-routed DSP projection (before dev results)

Authorized C3; 48 official-train sources with seven variants, fixed 24/24 dev-1/dev-2 split and manifests in DATA.md. No official-test outcome enters any choice. The 100-source fresh-test pool is generation-only; G4 requires separate approval. Code, environment and manifests are hashed before each run.

| Prompt labels | Fixed chain |
| --- | --- |
| airy, boom, bright, clarity, dark, mud, warm, vocal, mic, xband | six-band parametric EQ and broadband gain |
| volume | broadband gain without ratio clamp |
| comp, punch | compressor/expander and gain |
| stereo | M/S width and gain |
| small, big, mix, real, clip | use S unchanged |
| multiple | EQ, dynamics, width, gain; any non-invertible label routes to S |

Fit theta on V and S only using Adam, multi-resolution log-magnitude STFT, loudness and frame-envelope losses; output f_theta(X), clipped only at the common PCM16 export boundary. Clean C is used only for scoring. Initial step budget 40, Adam learning rate 0.05, loudness/envelope weights 0.1/0.1; identity initialization. EQ center frequencies 80, 250, 750, 2200, 6500, 14000 Hz, Q=0.7071; fit gains, dynamics threshold/slope and width as relevant, with broadband gain unrestricted. DSP bounds for numerical stability and convergence definition are committed in code before G1. No fit uses a target metric.

Pre-G1 implementation detail: fixed first/middle/last two-second V/S windows for fitting, then apply the fitted chain to the entire X prefix. STFT sizes 512/1024/2048, quarter-window hops; log-power loudness and 2048-frame RMS envelopes. EQ gains bounded to +/-24 dB; dynamics slope and width span 1/4 to 4, threshold -60 to 0 dB and dynamic gain +/-40 dB. Broadband log gain is unrestricted. These fixed numerical choices precede all dev outcomes; only the three declared knobs may change at G3. Five invented-wave controls passed on Mac CPU; Kaggle G1 runtime remains unverified.

G1 uses the first ten dev-1 source IDs ordered by SHA256(seed 20261110, source ID): at least 90% of invertible samples must have finite fits with decreasing objective (or identity already within numerical tolerance); each fit must finish within 60 seconds on Kaggle CPU. No efficacy claim. A failed G1 stops development pending diagnosis, never silently skips samples.

Before G2, from those ten sources estimate the SD of paired source-mean mel-SSIM(M1-S) and PQ(M1-S), and normal-approximation N=ceil((1.959964+0.841621)^2 SD^2/delta^2), delta=0.02 and 0.10 respectively. Report limitations and whether N exceeds 24; never enlarge dev silently.

G2 on all dev-1 invertible samples requires delta mel-SSIM >=0.02 with source-bootstrap 95% CI entirely above zero, PQ noninferiority margin 0.10, normalized target worsening <=0.05 for each supported attribute, and lower volume target error than B1-0. Futility: upper mel-SSIM CI <0.02 stops Phase B. Bootstrap uses 1000 source-cluster draws, seed 20261108. Target denominators use only this train dev-1's X error, floor 1e-6, support >=10 samples and >=5 sources; unresolved cells are NA. Criteria/23 groups/Holm remain the existing locked specification; no official-test criterion is amended.

G3, only if G2 passes: at most three knobs, step budget {20,40,60}, loudness weight {0.05,0.1,0.2}, envelope weight {0.05,0.1,0.2}, successive halving on dev-2 (6/12/24 sources), fixed hash order and seed. Rank feasible configurations by source-mean mel-SSIM, then PQ, then fewer steps; retain the top ceil(n/3) each rung. Cheap metrics first; PQ/CLAP only for survivors. Report fANOVA and its limited support before freezing configuration, implementation, environment and manifests in FROZEN_M1_v20.json. No fourth knob or data-dependent routing table.

Comparators: X, V, S, B1-0, B1-C, frozen C*, blend 0.5, residual lambda=1, M1; oracle-C only where true EQ parameters are available, otherwise explicit NA. Metrics: locked KL, mel-SSIM, PQ, MR-STFT, LSD, 19 attributes, FAD-CLAP and seven criteria. Secondary dynamics: frame RMS standard deviation in dB after matching clean integrated loudness; report as secondary, never replace dynamic_range_std. Include RMS note. Codec analysis is descriptive; its test subset cannot change this method. A poor clean roundtrip is evidence of reconstruction loss, not a mathematical upper bound for every decoder output.

Read ITO-Master and LOUDAR fully and record related-work boundary before G3. All Phase B tables use one pinned Kaggle CPU metric runtime, with a descriptive 50-sample X/V/S calibration against the Mac. Generation uses T4 only, ab32b2d, seed 0, Euler 10, guidance 1, fp32, encode.mode(), per-WAV SHA256. Reserve every session before dispatch and stop at 12 new T4-hours or total ledger 58. One diagnosed restart per distinct operational error, no repeated persisted metric request.

Operational authorization supersession: the v20c addendum in AUTHORIZATION.md removes the earlier 12-hour and ledger-58 caps and authorizes six explicit accounts. Actual weekly quota, complete-job feasibility, private assets, ledger recording and all scientific gates remain mandatory.

Prospective G3 fANOVA implementation (before G2/G3): use the exact uniform finite-grid functional decomposition of the complete 3×3×3 first-rung response tensor on the same six dev-2 sources. Report three main effects, three pair interactions and the three-way interaction, with their variance fractions; constant responses are NA. Do not pool selectively retained configurations from higher fidelities or train a surrogate. Source order is SHA256(20261110:source_id), prefixes 6/12/24. The decomposition describes this grid/support only. Four planted-effect/support controls passed; no dev outcome was read for this implementation.

Prospective G3 execution details, still before G2/G3: the gated packer requires a committed codec-branch causal decision and PASS_G2 receipt. Each rung runs once on CPU and inherits all prior sealed requests and surviving fit receipts. Feasibility uses the same G1 conditions (90% converged invertible fits, at most 60 seconds per fit); no new threshold is introduced. The cheap primary rank retains all exact SSIM ties at the halving boundary for the PQ tie-break; CLAP is computed only for the final survivors. After SSIM, PQ and fewer steps, any remaining exact tie follows the already declared Cartesian grid order. Fits use only V/S, outputs use X, and only train dev-2 clean references enter scoring. Four planted selection/source-support controls pass; no G3 bundle or research score has been launched.

The complete three-rung synthetic file/seal fixture also passes: earlier fits and metric requests are inherited, each added source is handled once per surviving configuration, and one candidate remains after 27/9/3 configurations. Five worker controls now pass, including boundary ties and this integration check; no research waveform, model or outcome was used.
