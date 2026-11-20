# Paper B baseline plan — pre-outcome v0
Status: baseline design before C2 quality outcomes. Cohort/prereg metadata are locked, but C2's preregistered N disposition prohibits C2-dependent dev/confirm. Independent fixed-TRAIN feasibility and harness work continue; this is not FREEZE.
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

## Source/default decisions recorded before smoke or dev
- BSR: MSRKit70b715d9f543993d458a6f5fa1600c8b9b2b1c35, MIT; official MSRChallengeBaseline revision e3d2e56b96ff861468492a0eac1b7694edb83a9d, Apache-2.0. Vocals.pth SHA7206d45c657f02b10becfa1f0d5626636793a5529ece5dcd23e89b383a4c1e6c. Exact author config is pinned in src/lanes/c4/baselines/msr_bsrnn_pins.json. First smoke: full30s two fixed TRAIN X files, FP32, singleT4, channels as independent batch rows, explicit44.1↔48kHz resampling. No quality selection or tuning. Output is a vocal stem, not a full mixture; its final panel/reintegration rule waits for the common cohort/output contract.
- SEP_BSR: do not copy or claim full CUP reproduction while its code permissions are unresolved. The licensed MSRKit implementation permits a separately named separator+vocal-restorer adaptation. A selected separator must have its own verified weight/code licenses and default pin. Preserve mixture residual for any reintegrated output, with separator-only control; do not compare a bare vocal output against a full-mixture reference.
- SM5: PR5 head cdf43061f2474e54ec91bd0b4903eb3e5d15a229, base c4c0869c14bada6c5cb7d3decbcdc00e6a3050f5. infer_single.py publishes Euler10, guidance1, seed0 and mode-VAE encoding. Its TF32/clamp/file-export behavior must be recorded; C1's H1 adapter is not automatically the full upstream CLI. Original SM0 and all VAE/text weights still require their own exact pins and license readback before eligibility.
- Apollo: source e84bcacc59d5455f05d86a5c97dd4aeb3c14dbb6 and weights c68bd80fdd9c0d93d2f4a833cb154624f660a561, checkpoint SHA99d9af7f1ff20e63c393035513a655392818d66b4d7fc23d658175c1f15e8d76. Both the source LICENSE and model card say CC-BY-SA-4.0; A4's source MIT assertion is rejected. Source-default full-file inference is the first candidate; published chunk controls require exact configuration pre-registration, not arbitrary repair after quality scores.
- Resemble: source8e978149bfe8abab3eb77d965d579a111afdb0ff is MIT, as is its pinned model card. Its speech domain limits music applicability. Keep as optional coverage, never substitute silently for a strong music baseline.
- AudioSR: general bandwidth-restoration candidate only; weight card for pinned audiosr_basic says Apache-2.0. H3's prior T4 memory issue remains an explicit eligibility risk; no hidden precision/chunk tuning.
License file readbacks: outputs/lanes/c4/provenance/baseline_code_licenses.json. These source decisions do not change the maximum3 published-config budget or unlock dev/confirm.

## Fixed-TRAIN feasibility intake, 2026-11-20
- BSR author configuration: privatev1 c4-bsrnn-smoke-r1 verified; both fixed30s TRAIN X inputs produce finite stereo vocal estimates on one visible T4. No quality metrics or whole-mixture restoration claim. Proof: outputs/lanes/c4/provenance/c4-bsrnn-smoke-r1_verified.json. The SEP_BSR pipeline still needs its own separator/input/residual binding and execution.
- Apollo default full-file FP32: private c4-apollo-smoke-r1 fails with CUDA OOM on the first input; preserve failure. Register the exact same-commit README alternative6s/overlap1s/context1s/batch2 as configuration2 before its execution. See APOLLO_SMOKE_CONTRACT.md and DEVIATIONS.md DVT003. No quality-driven choice, precision search or hidden default replacement. This direct-X smoke does not yet validate a post-decoder adaptation.
- Published-benchmark numerical reproduction remains NOT_VALIDATED for both systems. Neither smoke nor C2's N disposition permits a superiority claim or a replacement confirm study.

## SonicMaster source/default/license intake
Exact source/model-card and VAE-license hashes are now recorded in src/lanes/c4/baselines/sonicmaster_pins.json. SM0 sourceab32b2d456e461b6bbc188d666caf2eabefa2f31 and SM5 sourcecdf43061f2474e54ec91bd0b4903eb3e5d15a229 share the pinned config. Both CLIs publish Euler10/guidance1/seed0, mode-VAE, batch10 and enable both TF32 flags. They clamp decoded chunks and use soundfile's default WAV/FLAC subtype. SM0 uses30s/10s chunk/overlap and does not finally trim to original length; SM5 uses VAE-native geometry and final trimming. Inference padding is distinct from evaluated-support padding, which remains forbidden.

SonicMaster and FLAN-T5 model cards state Apache-2.0 at their locked revisions. The exact VAE LICENSE.md was read from the existing private SC203 frozen-assets dataset and matches its locked SHA; section2 grants research/non-commercial use subject to the agreement. Its license is Stability AI Community License Agreement (July5 2024), not Apache-2.0. No model or audio was downloaded locally. Independent unchanged-CLI T4 execution and complete source/runtime binding remain NOT_VALIDATED; historical C1 H1 adapter execution is not silently renamed as CLI reproduction.
