# Baseline and evaluation infrastructure — limited results

These are implementation and feasibility findings on fixed historical TRAIN inputs. They are not dev-selected baseline quality, confirm outcomes or a Method B improvement claim. C2's preregistered N disposition leaves the scientific comparison unrun.

| Component | Observed result | Receipt |
|---|---|---|
| C1-compatible scalar harness | Two sources × five arms × six raw/aligned regions; maximum absolute error0 for PQ, ViSQOL, Mel-SSIM and KL, with exact support/lag/binding | [Parity audit](../../../../outputs/lanes/c4/provenance/scalar_parity_audit.json) |
| Admission guards | Nine remote tests passed, including full pagination, QUEUED/residual counting, bounded transient-read retries and N-disposition rejection of dev/confirm | [Guard proof](../../../../outputs/lanes/c4/provenance/c4-guards-r4_verified.json) |
| Multi-Mel-SNR | Five numerical/input controls passed under the pinned MSRKit implementation | [MSR proof](../../../../outputs/lanes/c4/provenance/c4-msr-tests-r1_verified.json) |
| Current-source Zimtohrli | Seven controls passed; direct upstream-call equality; no challenge-era or MOS calibration claim | [Zimtohrli proof](../../../../outputs/lanes/c4/provenance/c4-zimtohrli-r2_verified.json) |
| MSR CLAP wrapper | Seven controls passed; repeated embedding and exact official-function parity on fixed seeded FLOAT input; two-source FAD is a numerical control only | [CLAP proof](../../../../outputs/lanes/c4/provenance/c4-msr-clap-r2_verified.json) |
| MSR vocal BSRNN | Two finite30s stereo vocal outputs on one used Tesla T4; no quality scoring | [BSR proof](../../../../outputs/lanes/c4/provenance/c4-bsrnn-smoke-r1_verified.json) |
| Apollo, full-file author default | CUDA OOM on the first fixed TRAIN input; no completed output receipt | [Failed attempt](../../../../outputs/lanes/c4/jobs/c4-apollo-smoke-r1/manifest.json), [log](../../../../outputs/lanes/c4/jobs/c4-apollo-smoke-r1/kernel.log) |
| Apollo, published chunk configuration2 | Both fixed TRAIN outputs finite, stereo and exact FLOAT export on one used T4 | [Apollo proof](../../../../outputs/lanes/c4/provenance/c4-apollo-smoke-r2_verified.json) |
| Apollo after P5 decode | Both exact saved P5 inputs yield finite stereo outputs under the same configuration2; no quality scoring | [Post-decoder proof](../../../../outputs/lanes/c4/provenance/c4-apollo-post-p5-smoke-r1_verified.json) |
| Three residual extractors | HTDemucs, SCNet-small and Mel-Band RoFormer each process C/X for both sources; native vocals unchanged, residual reconstruction control passes | [Extractor proof](../../../../outputs/lanes/c4/provenance/c4-extractors-smoke-r1_verified.json) |

BSR's worker reports25.682s setup,4.245s and0.766s synchronized inference, peak allocated2,069,152,768bytes and reserved2,894,069,760bytes. The first/second-input difference includes runtime warm-up effects; it is not a cross-system speedup. GPU reservation duration is unavailable, so attributable job GPU-hours remain unknown. These values come directly from the [worker receipt](../../../../outputs/lanes/c4/jobs/c4-bsrnn-smoke-r1/collected/c4-bsrnn-smoke/result.json); no Mac timing or audio processing was used.

Apollo configuration2 uses the preregistered6s chunk/1s overlap/1s context/batch2 policy. Its receipt reports19.533s setup,23.148s and11.944s inference, allocated6,896,290,816bytes and reserved9,592,373,248bytes. The receipt also retains actual TF32 flags (matmul false, cuDNN true); FP32 does not imply TF32 was disabled in every backend. Full reservation GPU-hours remain unknown. [Worker receipt](../../../../outputs/lanes/c4/jobs/c4-apollo-smoke-r2/collected/c4-apollo-smoke/result.json).

The extractor worker uses one T4 sequentially,37.563s setup and115.068s total worker wall time. Allocated peaks are653,499,904bytes (HTDemucs),881,402,880bytes (SCNet-small), and1,841,500,160bytes (Mel-Band RoFormer). This validates execution and unchanged vocal mapping; accompaniment reconstruction is an algebraic control. Prior saved-stem parity remains unvalidated. [Worker receipt](../../../../outputs/lanes/c4/jobs/c4-extractors-smoke-r1/collected/c4-extractors-smoke/result.json).

The Apollo failure retains the default configuration and counts alongside configuration2. The post-decoder job verifies input/output binding and feasibility only; its setup is12.341s and inference18.259s/12.087s, with the same memory peaks as the direct-X smoke. Full reservation GPU-hours remain unavailable. [Post-decoder receipt](../../../../outputs/lanes/c4/jobs/c4-apollo-post-p5-smoke-r1/collected/c4-apollo-smoke/result.json).

BSR's output is a vocal stem; the separator/restoration/residual pipeline needs separate successful evidence. Its first job failed before inference due to an import-name collision (DVT006). Published challenge/benchmark reproduction, FAD distribution parity, vocal scorer validation and independent C3 audit remain open. No metric on estimated vocals establishes ground-truth stem fidelity or human preference.
