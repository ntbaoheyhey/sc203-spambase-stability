# Paper B baseline plan — pre-outcome v0
Status: design before C2 results; cohort and source/checkpoint pins pending. This is not FREEZE.
## Eligibility written before any cohort scores
Directly relevant to music/vocal restoration; public source and downloadable weights; independently verified code and checkpoint permissions; author defaults; demonstrated execution on one T4 16 GB. Missing eligibility is recorded, never silently replaced after results.
## Candidate arms
| ID | Comparator | Initial policy | Pending evidence |
|---|---|---|---|
| SM0 | original SonicMaster | same prompt/input/seed as cohort contract, author default inference | existing repository source/weights pins |
| SM5 | SonicMaster upstream PR5 | exact upstream PR5 commit, same controls as SM0 | source patch and default pin |
| BSR | MSRKit pretrained vocal BSRNN | author checkpoint/config; no training | checkpoint SHA, license, validation and T4 smoke |
| SEP_BSR | separator then vocal BSRNN (CUP-inspired adaptation) | published separator and stem restoration defaults; residual accompaniment preserved for mixture rendering | actual CUP scripts, code/weight licenses, smoke |
| POST | post-decode music enhancer | Apollo candidate; Resemble only if applicability/license support vocal domain | author default and known H3 pins/limitations |
| OTHER | general restoration | AudioSR considered for bandwidth loss only; OOM history must be resolved without quality tuning | T4 feasibility and eligible degradation match |
Do not call SEP_BSR a reproduction of full eight-stem CUP competition submission. Keep separator-only control if cohort has pseudo-reference vocal scores.
## Adjustment budget (fixed before dev)
Per eligible arm: author default plus at most two explicitly author-published configurations (maximum 3 total). No training, checkpoint fishing, prompt search, seed search, test-driven repair or custom blend search. If only one author config exists, use one. Runtime repair may change paths/install/bootstrap only, with receipt; any inference-semantic change becomes a new preregistered dev candidate within the same budget.
C2 must disclose method search budget without result values; report asymmetry and compute explicitly rather than assert equal tuning.
Select on dev only using the metric order agreed before cohort execution; until it is fixed in EVAL_CONTRACT, no dev selection is authorized. All candidates and failures retained.
## Cohort and freeze
C2 supplies dev/confirm IDs, byte hashes, split provenance, degradation, paired input/reference waveform hashes and prompt/seed contract. Rehash on Kaggle. C4 sends FREEZE with final config and harness commit before reading C2 method results. Confirm only after both freezes; one pass per arm, same metric/support configuration, no rerun based on score.
## Reporting
Per-number receipt links; candidate/checkpoint/source versions; successful and failed attempts; wall time, setup and inference separately, GPU model/count and memory peak. Account quota deltas are not job GPU-hours. Vocal metrics on estimated stems are proxy quality and separator-sensitive, not true-source ground truth.
