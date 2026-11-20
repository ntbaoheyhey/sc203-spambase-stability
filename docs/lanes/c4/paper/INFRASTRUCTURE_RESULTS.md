# Baseline and evaluation infrastructure — limited results

These are implementation and feasibility findings on fixed historical TRAIN inputs. They are not dev-selected baseline quality, confirm outcomes or a Method B improvement claim. C2's preregistered N disposition leaves the scientific comparison unrun.

| Component | Observed result | Receipt |
|---|---|---|
| C1-compatible scalar harness | Two sources × five arms × six raw/aligned regions; maximum absolute error0 for PQ, ViSQOL, Mel-SSIM and KL, with exact support/lag/binding | [Parity audit](../../../../outputs/lanes/c4/provenance/scalar_parity_audit.json) |
| Admission guards | Eight remote tests passed, including full pagination, QUEUED/residual counting and bounded transient-read retries | [Guard proof](../../../../outputs/lanes/c4/provenance/c4-guards-r3_verified.json) |
| Multi-Mel-SNR | Five numerical/input controls passed under the pinned MSRKit implementation | [MSR proof](../../../../outputs/lanes/c4/provenance/c4-msr-tests-r1_verified.json) |
| Current-source Zimtohrli | Seven controls passed; direct upstream-call equality; no challenge-era or MOS calibration claim | [Zimtohrli proof](../../../../outputs/lanes/c4/provenance/c4-zimtohrli-r2_verified.json) |
| MSR vocal BSRNN | Two finite30s stereo vocal outputs on one used Tesla T4; no quality scoring | [BSR proof](../../../../outputs/lanes/c4/provenance/c4-bsrnn-smoke-r1_verified.json) |
| Apollo, full-file author default | CUDA OOM on the first fixed TRAIN input; no completed output receipt | [Failed attempt](../../../../outputs/lanes/c4/jobs/c4-apollo-smoke-r1/manifest.json), [log](../../../../outputs/lanes/c4/jobs/c4-apollo-smoke-r1/kernel.log) |

BSR's worker reports25.682s setup,4.245s and0.766s synchronized inference, peak allocated2,069,152,768bytes and reserved2,894,069,760bytes. The first/second-input difference includes runtime warm-up effects; it is not a cross-system speedup. GPU reservation duration is unavailable, so attributable job GPU-hours remain unknown. These values come directly from the [worker receipt](../../../../outputs/lanes/c4/jobs/c4-bsrnn-smoke-r1/collected/c4-bsrnn-smoke/result.json); no Mac timing or audio processing was used.

The Apollo failure retains the default configuration. A second author-published chunk profile is registered before execution and will be reported separately. BSR's output is a vocal stem; the separator/restoration/residual pipeline and Apollo post-decoder adaptation need separate evidence. Published challenge/benchmark reproduction, FAD distribution parity, vocal scorer validation and independent C3 audit remain open. No metric on estimated vocals establishes ground-truth stem fidelity or human preference.
