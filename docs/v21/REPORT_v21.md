# SC203 v21 report — preparation, results pending

This report separates saved descriptive evidence, the pending registered causal experiment, and prospective FGD work. It is not a completed experiment or a freeze. Append dated result sections after their sealed receipts; preserve this preparation snapshot.

## Current evidence and decision boundaries

The forty-source Phase R result has not yet been analyzed. All eight ablation source owners must finish and pass the completeness/cache audit before the single registered analysis. SAME-L, DAC and EnCodec scoring belongs to those jobs, so no second comparator pass is needed. H1–H4/Holm, the registered branch, R0 versus R2 ViSQOL and sensitivity findings remain **pending**.

The separate, already-sealed dev-2 descriptive table uses 24 official-train sources and 168 variants. It motivates the experiment but cannot stand in for the forty-source causal result:

| Branch | Mel-SSIM | PQ |
|---|---:|---:|
| X | 0.779553 | 6.918122 |
| V | 0.534483 | 6.780075 |
| S | 0.606978 | 7.694870 |
| Cv | 0.643652 | 7.782104 |
| C | 1.000000 | 7.788718 |

Evidence: `outputs/v16_20261108T162135Z/v20b/codec-score-dev-2/collected/codec/result.json`, SHA256 `6020c23d48f2e1966b995fab0880ffee64541c152fd5d4d32b96110b925b4301`. The observed Cv−S Mel-SSIM gap is 0.036675; this is not a mathematical ceiling over all decoder inputs.

## Required Phase R result insertions

| Result | Current status | Required evidence |
|---|---|---|
| Forty-source support and cache integrity | Pending | audit_ablation PASS across eight disjoint owners |
| H1, H2, H3, H4 | Pending | source-cluster effects, intervals, thresholds and Holm values |
| Decision-tree branch | Pending | single analyze_ablation result; measurement/extension gates |
| Full result confirms initial X/V/S/Cv pattern | Unresolved | full train tables, with support explicitly stated |
| Codec loss also appears in ViSQOL | Unresolved | paired R0/R2 contrast; no inference from PQ alone |
| ViSQOL Spearman and metric sensitivity | Pending | all registered conditions and correlation limitations |
| SAME-L/DAC/EnCodec | Pending | existing source-owned ablation rows, no rescore |
| Train descriptive codec table | Pending | 48 sources, 336 variants; separate from causal support |
| Official-test descriptive codec table | Pending | existing 200-source/1,400-variant jobs only; never selection |

The causal source support is 40; the descriptive dev codec support is 48. Never label one as the other. Preserve deterministic R3 seed repetitions without treating them as independent sources. Test-only tables cannot choose a branch, threshold or method. Reports are generated from stored results with zero new metric requests.

## FGD preparation and conditional experiments

The scoped novelty review and design are in FGD_NOVELTY.md, RESEARCH_ALTERNATIVES.md and FGD_DESIGN.md. The adapter has an exact off path and zero-initialized residuals. Eight synthetic tests passed in the pinned Kaggle runtime; six local provenance/loss tests passed. These are software checks, **not F0/F1 quality evidence**.

Prospective v2 manifests contain 570/64/32 official-train sources, seven variants each, all 19 degradation types and no prior-cohort overlap. The first version is preserved but its mixed-split shard retrieval is parked. v2 pins 474 pure-train shards and 126,385,151,584 stored bytes. Audio has not been retrieved by this preparation. Size, runtime, decoded receipts and session feasibility must be verified before use.

| Gate | Required result | Observed |
|---|---|---|
| Phase R | Audited codec branch, no unresolved measurement/extension gate | Pending |
| F0.1 | ΔMel-SSIM vs Cv ≥0.05, source-bootstrap CI >0, ViSQOL not lower | Not run |
| F0.2 | X=C ≥0.90; RMS-matched noise ≥Cv−0.01; w=0 exact | Real-audio checks not run |
| G-F1 | All quality/per-type gates below | Not run |
| F2 | Preregistered config/hash/family/Holm, committed freeze | Not reached |

| G-F1 measure | Threshold vs S | Estimate / CI |
|---|---|---|
| Mel-SSIM | ≥+0.03 and CI >0 | Not run |
| ViSQOL | ≥0 | Not run |
| PQ | ≥−0.10 | Not run |
| KL×1000 | ≤+0.15 | Not run |
| FAD | ≤10% worse | Not run |
| Per-type attribute errors | ≤0.05 worse, all 19 types | Not run |

Report no-gate, w=0/0.5/1, oracle-only weights, low-band replacement, M1, B1-0 and secondary normalized dynamics if reached. All choices use fgd-select only. A scientific failure parks that branch and keeps independent section-5e work active; no gate is waived.

## Accounting and reproducibility

Final per-account T4-hours must be recomputed from terminal receipts in registry/v20-gpu-ledger.jsonl, with CPU jobs and reserved quota distinguished from measured runtime. Do not copy an old total as current quota. List every attempted remote recovery, bootstrap, provenance restriction and local tooling repair with its evidence. The original collector 13589 is reconciled through its own receipt, never a second collection. Keep the private draft PR open; no merge, publication or fresh-test scoring.

Prepared figures: report-preparation-v1/plot_sealed_phase_r.py validates committed audit/result hashes and all source support before plotting. It makes no metric or analysis calls, and has not yet rendered actual causal figures. Existing report_ablation/report_codec helpers supply the primary registered reports. No mock scientific figures are presented as results.

## 2026-11-10T21:39:59.246860+00:00 — complete-support report execution prepared

The four-stage entry point is archived in `outputs/v16_20261108T162135Z/v21/phase-r-tools-v1`. It requires every original collection/hash receipt before the complete-support audit, commits an exclusive intent before the sole analysis, and refuses to replace an existing generated report. Its codec report resolves the documented same-payload recovery owner and keeps descriptive test data separate. The full-train interpretation will explicitly compare X/V/S/Cv ordering and R0/R2 ViSQOL. Only compilation and command-interface checks ran; no group statistics or metrics were computed.

## 2026-11-10T23:33:28.784103+00:00 — verified terminal GPU accounting

All 16 original v20/v21 GPU sessions have terminal receipts; no unresolved reservation is inferred from this ledger. Receipt, log and budget hashes and per-device arithmetic pass. This is a timestamped estimate, not Kaggle billing or current quota. CPU jobs are excluded.

| Account | Terminal sessions | Logged T4-h | With original margins | Retained reservation T4-h |
|---|---:|---:|---:|---:|
| aajayagh | 7 | 5.202848272 | 7.536181605 | 27.833333333 |
| lquangnhtt | 6 | 4.315863622 | 6.315863622 | 22.833333333 |
| sirvesta128 | 0 | 0.000000000 | 0.000000000 | 0.000000000 |
| mnhcutephoomaique | 1 | 0.647909413 | 0.981242747 | 4.666666667 |
| vientaifjs | 1 | 0.737497375 | 1.070830709 | 5.166666667 |
| tietietie | 1 | 0.633154529 | 0.966487863 | 4.666666667 |

Evidence: `outputs/v16_20261108T162135Z/v21/resource-accounting/2026-11-10T233328.783804+0000/receipt.json`. Failed GPU sessions remain included. No historical reservation credit is released and no new GPU launch is authorized by this snapshot.

## 2026-11-11T00:38:54.001810+00:00 — full forty-source interpretation

Evidence: `outputs/v16_20261108T162135Z/v21/phase-r-final-v1/analysis.json`, SHA256 `87fdaf7ec50385cb66584f376b700c53d4f960c3803dbc078c010f0067eab334`. Full train Mel-SSIM: X=0.761023, V=0.532584, S=0.609379, Cv=0.652537. The full-support point estimates confirm the initial dev-2 ordering X > Cv > S > V. This compares ordering on forty causal sources; the descriptive codec cohort contains forty-eight.

R0 clean ViSQOL=4.732101; R2 clean-codec ViSQOL=4.022076; R2−R0=-0.710025. Thus ViSQOL also declines at the full-support point-estimate level. Source-bootstrap row intervals are in the registered table; these are objective metric observations, not a human listening verdict. Cv is a measured reconstruction reference, not a bound on every possible D(z).

Registered branch: **REGISTERED_EXTENSION_REQUIRED**. Measurement diagnosis required: False; extension required: True.

## 2026-11-11T09:22:14.589606+00:00 — single registered Phase R extension closed

All 100 official-train sources passed the complete-support audit and unchanged registered analysis. Recorded branch: **CODEC_G2_ALLOWED**. Final report `docs/v22/PHASE_R_FINAL.md`, SHA256 `a7672443066360d49456334a996b1beda7e902244dcedbb9acc8e36d58b1e0bf`. Original forty-source sensitivity/codec supplements and descriptive train/test cohorts stay separate. No fresh-test score, duplicate metric or F0 result is implied.
