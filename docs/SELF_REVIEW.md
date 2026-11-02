# Hostile self-review of the current generated paper

Reviewed on 2026-11-02 for T014 / GOAL criterion 5. These are three distinct
adversarial reviewer perspectives written by the same worker, not three
independent people, external peer reviews, listening sessions or new experiments.
Scores are editorial judgments on readiness as a research paper: 1 means unusable
and 10 means ready. They are not measured research outcomes or a rubric override.

The initial reading was of the preserved T010 report at repository commit
`09c00e3ec19eaf7e445f579061cad41de997c0af`. The reviews below assess the revised
current [PDF](../results/v3/t014-paper-20261102T141321Z/main.pdf),
[Vietnamese Word report](../results/v3/t014-paper-20261102T141321Z/Bao_cao_MSR.docx)
and [generated source](../paper/main.tex), and identify the corrections made
during review. The artifact hashes at the end bind these reviews to that build.
All paper numbers remain retrospective and exploratory. The shared
[CSV ledger](../results/v3/t014-paper-20261102T141321Z/paper_values.csv) records
the original CSV row, column, hash and producer command for every scientific
value quoted here. No test inference or new analysis was performed for this review.

## Reviewer 1 — Statistical validity and leakage

**Score: 3/10. Recommendation: reject as confirmatory evidence; retain as an
honest exploratory audit.** The Abstract reports the adverse validation result
and does not turn the positive historical test mean into a success claim. Those
are necessary safeguards, but disclosure cannot create an independent sample.

Concrete weaknesses:

- **S1 — Unknown experimental unit.** The Abstract and first results table give
  12 validation clips and 8 pilot test clips, not verified songs. Repeated
  source-clip labels across conditions and unknown cross-split song overlap
  invalidate any interpretation of these counts as independent replication.
  The revised Methods now makes the repeated-condition dependence explicit;
  the underlying identity problem is still open.
- **S2 — Intervals and tests can invite inconsistent readings.** The pilot test
  mean is 0.135995 dB with CI [0.055504, 0.245294], yet Holm p is 0.656250.
  The Methods correctly identifies unadjusted bootstrap intervals and a
  retrospective Holm family. The positive interval is not a license to claim
  significance after multiplicity, practical benefit, or prospective success.
  Neither proxy grouping nor a broad methodological citation establishes
  calibrated song-level coverage here.
- **S3 — Sensitivity is not independent replication.** The paper reports saved
  leave-one-proxy-group-out sensitivity. It does not contain the newer full
  validation-only clip/seed diagnostic tables. The separate T006 analysis is
  useful, but deleting a clip or changing a bootstrap seed cannot establish
  robustness to removing an independently verified song. It would be misleading
  to replace the current interval with whichever diagnostic looks narrower.
- **S4 — The main research questions remain unanswered.** The Hypotheses
  section has no eligible cohort, prospective power result or fitted gate.
  The split means differ in sign, but the datasets and degradations differ too.
  The paper cannot identify when restoration changes performance in a song
  population, and cannot repair this by selecting a gate from seen test scores.

Questions to the authors:

1. What primary-source crosswalk proves song identities, cross-split exclusion
   and exclusion of previously observed test songs from a future cohort?
2. Which registered song-level estimand and multiplicity family would govern
   confirmation, and what validation-only evidence would lock power and gate?
3. Will every seed and resampling unit remain visible, including diagnostics
   that weaken the apparent effect, without being promoted to confirmation?

## Reviewer 2 — Audio methods and causal interpretation

**Score: 4/10. Recommendation: major revision; no mechanism or perceptual claim
is established.** A CSV audit is useful, but it is not enough to explain why a
restorer behaves differently across inputs or whether a listener prefers it.

Concrete weaknesses:

- **M1 — Order ablations initially hid an intervention difference.** The
  original order table did not explain the fixed RMS-collapse bypass or that
  dereverberating a mixture applies a vocals-trained model outside its intended
  domain. The revised Methods and pre-table prose now disclose both and define
  each pipeline in words. This fixes the reporting omission; guarded aggregate
  scores still cannot isolate a causal effect of module position.
- **M2 — Metric implementation and condition interpretation were underspecified.**
  The revised Methods now specifies zero-mean SI-SDR with a shared stereo
  projection and no target-based shifting or gain adjustment. It also warns
  that condition labels do not supply measured input noise or reverberation
  levels. The paper still lacks measured acoustic moderators; inferring them
  from a condition label would be a new unsupported assumption.
- **M3 — Failure evidence is selective within the short paper.** Failure
  analysis reports 215_DT0 at -11.445084 dB but no per-case diagnostic figure.
  A large adverse delta is not an explanation of a mechanism. The separate
  validation report reviews all 12 clips, including nonnegative comparisons;
  those feature and archived spectral records support inspection, not a
  listening result or controlled acoustic explanation.
- **M4 — The keyboards control does not repair the demo.** The reported demo
  RMS of -102.309422 dBFS fails the saved silence check. A different input with
  an active target can test that the adapter emits signal, but cannot prove
  source presence or correctness in the original demo. No listening test was
  run, and SI-SDR cannot establish perceived restoration quality.

Questions to the authors:

1. Which rows actually applied dereverberation and which invoked the fixed
   bypass? Can a reader distinguish bypass equality from position equivalence?
2. What controlled evidence could separate leakage, removed vocal energy and
   domain mismatch for the worst case without tuning on the historical test?
3. Where are verified demo references and a prospective listening design that
   would permit a perceptual conclusion?

## Reviewer 3 — Reproducibility, contribution and publication readiness

**Score: 5/10. Recommendation: useful internal audit, not submission-ready.**
The shared CSV registry and honest limitations are strengths. A successful
typesetting build does not close the scientific or publication requirements.

Concrete weaknesses:

- **P1 — Rebuilding a table is not reproducing inference.** The Reproducibility
  section provides a reporting command; it does not rerun raw audio through
  pinned checkpoints. A fresh machine still needs the permitted audio,
  checkpoint provenance and a compatible locked runtime. CPU software tests
  and green CI cannot substitute for raw-inference reproduction. The revised
  section explicitly retains that gap and describes this review as internal.
- **P2 — A page count is not page-limit compliance.** The current PDF has
  4 pages including References; the rendered Word report also has 4 pages.
  Neither `docs/RUBRIC.md` nor the supplied state contains an authoritative cap
  or counting rule. The existing human action in BLOCKERS must stay open.
  The publication checker also still hard-codes `self_review_pass=false`;
  it does not machine-validate this review. Its stale pending-review message
  must not be presented as a new independent reviewer verdict.
- **P3 — The contribution remains narrower than the research question.**
  Related work correctly makes no architecture novelty claim. The paper
  documents a retrospective pilot, an adverse case and order/control summaries;
  it has neither a validated restoration policy nor a prospective model/cohort
  comparison. A broad literature list cannot fill that empirical gap.
- **P4 — Access and contamination remain unresolved prerequisites.** The
  Limitations and Ethics sections disclose checkpoint training overlap and
  component-specific data rights. Preserving legacy demos is not evidence of
  redistribution permission. A new named-song dataset alone would not prove
  independence from either checkpoint's training material.

Questions to the authors:

1. What artifact and command would reproduce raw-audio inference, and what
   portion of that claim has actually been run on the declared runtime?
2. Which authoritative page/layout/counting rule applies, and where will its
   source be recorded before anyone marks page compliance PASS?
3. What is the defensible contribution today, and which primary sources would
   establish the rights and training-overlap status of a future cohort?

## Disposition of every substantive finding

"Addressed in reporting" means the text now tells the truth clearly; it does
not mean the missing scientific evidence has been obtained. Scores above were
not raised merely because caveats or this response table were added.

| ID | Action and evidence | Remaining disposition |
|---|---|---|
| S1 | Added repeated-condition dependence to both Methods sections; retained clip/proxy and overlap disclosures in both Abstracts and Limitations. [Identity evidence](SONG_IDS.md). | Reporting addressed; verified identities and independence deferred. |
| S2 | Rechecked the shared ledger against both outputs; retained the explicit unadjusted-CI/historical-Holm explanation and inconclusive language. No p, CI, grouping or family changed. | Interpretation addressed; song-level inference deferred. |
| S3 | Cross-referenced the existing [validation sensitivity report](../results/v3/t006-exploratory-20261102T132947Z/REPORT.md) here. Kept the paper's inherited sensitivity values rather than substituting a selected seed or unit. | Evidence location addressed; integrating the larger diagnostic appendix and verified-song sensitivity deferred. |
| S4 | Kept Hypotheses unassessed and confirmation BLOCKED in both reports; [preregistered decisions](PREREGISTRATION.md) and [readiness boundaries](V3_SOFTWARE.md) remain unchanged. | Research deferred; no test-driven selection. |
| M1 | Added all order definitions, the fixed bypass and mixture domain-transfer caveat to both reports, from [ORDER_VALIDATION](ORDER_VALIDATION.md) and its saved timing/score evidence. | Reporting omission fixed; causal position effect deferred. |
| M2 | Added the metric convention and warning about unmeasured acoustic moderators to both Methods sections, matching [PROTOCOL](PROTOCOL.md). | Metric reporting fixed; measured moderators deferred. |
| M3 | Linked [all validation case reviews](../results/v3/t006-exploratory-20261102T132947Z/REPORT.md) and [archived worst-case diagnostics](FAILURE_215_DT0.md). Retained the worst score and explicit non-causal wording. | Evidence location addressed; new spectrograms, paper figures and controlled mechanism deferred. |
| M4 | Retained measured public silence failure, separate-control qualification and no-listening disclosure. [Control evidence](KEYBOARDS_CONTROL.md). No pilot WAV altered. | Reporting addressed; demo correctness and perception deferred. |
| P1 | Rebuilt both reports from the same CSVs in a fresh run, rechecked values/claims/build, and explicitly retained the raw-audio reproduction gap in both outputs. | Reporting/build addressed; inference reproduction deferred. |
| P2 | Measured actual pages, inspected every rendered page and bound the evidence to current artifact hashes. Preserved the existing [page-limit blocker](BLOCKERS.md#t010--thiếu-giới-hạn-trang-có-thẩm-quyền) without rewriting or duplicating its human action. | Build/visual QA addressed; cap compliance and automated self-review validation deferred. J remains FAIL. |
| P3 | Retained the retrospective-audit title and the no-novelty/generalization claims; this document gives explicit reject/major-revision recommendations. | Scope addressed; prospective empirical contribution deferred. |
| P4 | Retained licensing, contamination and no-redistribution assurances; [DATA](DATA.md), [SONG_IDS](SONG_IDS.md), [BLOCKERS](BLOCKERS.md) and [PREREGISTRATION](PREREGISTRATION.md) remain the prerequisite records. | Disclosure addressed; rights/identity/contamination evidence deferred. |

## not fixed and why

- **S1, S2, S4, P4:** verified independent songs, cross-split exclusion,
  pretraining overlap, cohort rights, adequate sample size, prospective power,
  gate and metric/device locks are unavailable. Existing exact human actions
  remain in BLOCKERS. Rewriting labels, placeholders or the rubric would not
  supply evidence. Confirmation stays CLOSED; its test is not consumed.
- **S3, M3:** the existing T006 diagnostics are cited rather than folded into
  this short reporting snapshot. A fuller appendix needs deliberate shared
  CSV-registry integration and figure provenance; it must not silently replace
  historical proxy estimates with a preferred clip/seed interval. Verified-song
  sensitivity cannot be computed while identities are unresolved. New audio
  spectrograms were not run; T006 documents unavailable WAVs and uses saved
  features/spectra. No new analysis is required to correct the prose omissions.
- **M1, M2, M3:** guard-aware causal experiments, measured acoustic moderators
  and a controlled mechanism study were not run. They require suitable data
  and a prospective design; post-hoc changes to the fixed guard or targets
  would change the experiment, not repair its reporting.
- **M4:** verified targets for the original demo and human listening evidence
  are missing. A separate positive control is insufficient; raising gain or
  editing a silent WAV would conceal the unresolved failure.
- **P1, P3:** raw-audio reproduction, the prospective cohort/model/gate study
  and external peer review were not performed. This task changes reporting,
  not checkpoints or inference. A software check is not a scientific result.
- **P2:** the authoritative cap is absent. The measured count remains **4 PDF
  pages including References**, with **4 rendered Word pages**; `page_limit`
  remains null. The original human request is retained verbatim in BLOCKERS,
  not duplicated here. No invented limit, layout assumption or PASS is used.
  Automated review-content validation remains a conservative unimplemented
  checker subcheck; the manual, hash-bound acceptance record is separate.
  Changing that flag alone would not satisfy the page cap or make J PASS.

No inference, training, test-audio access, new listening, data download,
confirmation, threshold adjustment or submission occurred. The review does
not replace RED_TEAM or claim ALL PASS. Overall research remains **CHƯA DONE**.

## Build and review evidence

The generator command was `make paper PYTHON=python3
PAPER_OUT=results/v3/t014-paper-20261102T141321Z`, with the locked packages and
`PYTHONPATH=src`. Its [run receipt](../results/v3/t014-paper-20261102T141321Z/run.json)
records the actual command, dirty-source state, input hashes, hardware,
versions and wall time. [Build metadata](../results/v3/t014-paper-20261102T141321Z/build.json)
records all compiler passes and the page count. The source changes are prose
only; the new `paper_values.csv` is byte-identical to the preserved T010 ledger.
The [visual receipt](../results/v3/t014-visual-20261102T141340Z/visual_qa.json)
records direct inspection of PDF pages 1–4 and Word pages 1–4.

The task verification receipt records actual number/claim checks, CPU tests,
fast final check, readiness and preservation checks. G/H PASS and a readable
build do not imply J or research completion. The exact rubric remains in the
fresh fast-check output and the corresponding PROGRESS entry.

Reviewed artifact SHA256 values:

- main.tex: 32637cbada551597581c4c33b4fb0e429218e36984732f5c81697dc42ab72337
- main.pdf: 5ad61638101330e544a2ab892c1bafdf768616e069cdca42350d9b1ecccb874a
- Bao_cao_MSR.docx: 19daf1f7da49fb8356e1cca82837a946ac8809c6a9b1adbd6bd1b3d31ace0b28
- paper_values.csv: c734e79c68a56f9c2ef88a8f4084c16569dd11a4fe9187eecdcfe4a0b2ec6600
