# Learning C4
## 2026-11-20 — infrastructure and sparse checkout
Question: isolate checkout and preserve the other lanes?
Opened https://git-scm.com/docs/git-worktree (CONFIGURATION FILE) and https://git-scm.com/docs/git-sparse-checkout (set/non-cone).
Worktree config is separate only with extensions.worktreeConfig; it was already enabled. Set only C4 core.sparseCheckout and core.sparseCheckoutCone. Full C1 path inventory identical before/after; C1 advanced its own HEAD concurrently.
Consequence: keep all tracked paths except outputs, re-include only outputs/lanes/c4. Never use sparse commands on C1.
## E-L5 — repository guards read
Read scripts/v25/job.py, dispatch_mentor_cpu.py, account_pool.py, live_capacity.py, dispatch_io.py, scripts/v24/kaggle_access.py, docs/v30/H3_IMPLEMENTATION.md and docs/v29/LOCALISATION_IMPLEMENTATION.md (implementation contract, not results).
Guards: committed run+manifest bytes; source SHA; private image pin/readback; exact-ref reconciliation before save; uncertain save is not retried; real paginated account capacity including QUEUED; fresh GPU quota; terminal-only metadata collect; <5MB files; never collect audio/stems; URL redaction; lock for dispatcher and grants; quota delta is account-wide.
Consequence: copy C1 job/dispatcher into C4 prefix; replace authority, roots and candidates, retain protections. No mutation outside C4. Input grant needs shared lock and owner/version readback.
## E-L2 — MSR candidates opened
Opened https://arxiv.org/html/2603.16926v1 sections 2 and 3, https://github.com/xinghour/Music-source-restoration-CUPAudioGroup README install/weights/inference, https://github.com/yongyizang/MSRKit README pretrained/evaluation, and https://msrchallenge.com/ system descriptions.
CUP chains separation and pretrained stem-specific BSRNN restoration. Its public README links weights, but release/checkpoint permissions and T4 feasibility still require verification. Validation table is distinct from final challenge results. Neither is an SC203 result.
Consequence: use validation author-reproduction only with allowed validation data, never their official test. Consider standalone BSRNN plus separator+BSRNN; do not label a vocal-only adaptation as the complete CUP system.

## E-L3 — metric identity and sample-rate hazards
Opened official MSRKit calculate_metrics.py at commit70b715d9f543993d458a6f5fa1600c8b9b2b1c35, functions multi_mel_snr/load_audio/get_clap_embeddings/calculate_frechet_distance/main.
It rescales prediction by reference dot prediction divided by prediction energy, uses three power-mel configurations, and averages per-channel SNR. The loader ignores unequal sample rate instead of resampling. FAD uses transformers laion/clap-htsat-unfused, one embedding per stereo channel; it is not C1's lukewys CLAP mean-window representation.
Consequence: fail on invalid/missing audio, resample explicitly to48kHz once with pinned algorithm, retain channel policy, and use separate metric IDs. Do not silently swallow errors as the CLI does. Noise-floor/self-reference and version parity tests remain remote pending.
Opened google/zimtohrli README at bca3c9cdaa505b2c1c2c4ef083c514db9f5f1d94: float samples[-1,1],48kHz; current implementation has internal temporal warping. Challenge-era revision remains unknown; report this, do not assume current package reproduces challenge values.
## E-L2 — assistant cross-check
Imported three A4 files with matching SHA, checked three claims each against primary sources. Found code/weight license confusion, wrong CLAP identity, and validation/test attribution errors. AG_REVIEW.md documents exact dispositions; one correction round only.

## E-L1 — reporting fair search budgets
Opened [Dodge et al., Show Your Work, abstract](https://aclanthology.org/D19-1224/). A best test score alone hides how much validation search produced it; ranking may depend on search budget.
Consequence: log every default/alternative attempt, dev-selection rule and elapsed compute. Keep the predeclared maximum3 author configurations per eligible arm, report C2's method search effort separately, and never tune to a published number or inspect confirm while choosing.
## A4 final correction review
Imported the three corrected deliveries and R01 with matching hashes. Checked three claims/file. Corrected license/CLAP/validation attribution partly improved; invented entrypoints, the wrong Zimtohrli package, and unsupported validation numbers remain. AG_REVIEW.md is the acceptance ledger; there will be no second correction loop.

## E-L4 — separator controls and domain limits
Opened [official Demucs README](https://github.com/facebookresearch/demucs), model descriptions and Separating tracks. HTDemucs outputs44.1kHz stereo; its segment limit is7.8s. The fine-tuned variant costs four separate model passes. Default file export may independently rescale stems to avoid clipping, which changes relative level.
Consequence: pin API tensor outputs and export policy, checkpoint and overlap; do not treat an integer-PCM CLI output as the unchanged stem signal. Separator estimates remain proxies on degraded mixtures. Report separator-only control and assess multiple fixed separators only if preregistered.
## E-L6 — elapsed GPU time and memory
Opened [PyTorch CUDA semantics](https://docs.pytorch.org/docs/2.15/notes/cuda.html), Asynchronous execution and Memory management. GPU calls enqueue work; wall-clock measurements need synchronization before and after the measured region. Allocated tensor memory differs from reserved allocator memory and process-level VRAM.
Consequence: record cold setup/load, synchronized inference, transfer/save and end-to-end elapsed separately. Report GPU model, visible/used device counts and both allocated/reserved peaks after reset. Compute attributable GPU-hours from explicitly stated device allocation and duration; account quota deltas are not job cost. A dual-T4 reservation is not a single-T4 speed result.

## E-L3 follow-up: CLAP preprocessing and distribution identity
Question: does MSRKit FAD match C1 CLAP, and is its preprocessing deterministic?
Opened the public laion/clap-htsat-unfused model card, transformers CLAP docs, exact transformers4.57.1 feature_extraction_clap.py and the already-pinned MSRKit get_clap_embeddings body.
The model card declares Apache-2.0. MSR uses two channel embeddings and a different checkpoint from C1. The pinned feature extractor random-crops long input; MSRKit passes padding=True, which zero-pads short input at this version despite the saved repeatpad string. C4 records paired per-source RNG seeds and exact crop locations before outcomes; this is an explicit adaptation, not published-challenge parity. Complete paired source/channel records and singular small-cohort warnings protect interpretation.
Evidence: CLAP_CONTRACT.md; src/lanes/c4/eval/msr_clap_pin.json; outputs/lanes/c4/provenance/clap_source_readback.json.
URLs: https://huggingface.co/laion/clap-htsat-unfused ; https://huggingface.co/docs/transformers/model_doc/clap ; https://raw.githubusercontent.com/huggingface/transformers/v4.57.1/src/transformers/models/clap/feature_extraction_clap.py .

## E-L2/E-L3 — Apollo full-file and published chunk policy
Opened exact inference.py and README Evaluation at https://raw.githubusercontent.com/JusperLee/Apollo/e84bcacc59d5455f05d86a5c97dd4aeb3c14dbb6/README.md . The author default is full-file; the explicit bounded-memory example uses6s chunks,1s overlap,1s context padding and batch2, and the text acknowledges changed context. After full-file smoke OOM, register that exact second candidate before any quality outcome; retain the default failure. C4 does not follow the README listening suggestion because the user prohibits listening.

## E-L3/E-L5 — source records and SonicMaster defaults
Question: can the original paired-score entrypoint consume the saved1320960-frame vocal exports? Read byte-pinned paired_score_worker.py, k4_contract.py, metric_runtime.py and segments.py from c1_sources.json. It cannot: entry validation requires original1323000-frame files. A new exact-support wrapper calls unchanged metric functions, preserves raw/aligned support, and records missingness. H1 head stops at19.9s; substituting the localisation10s region would change the endpoint.
Question: are the source and all weight licenses identical? Opened exact-revision SonicMaster and FLAN-T5 README files, both Apache-2.0; fetched only VAE LICENSE.md from existing SC203 frozen-assets and matched the C1 asset hash. VAE uses the July2024 Stability AI Community agreement; read research/non-commercial and attribution sections. Source URLs/hashes and runtime limitations are in sonicmaster_pins.json. Source defaults also enable TF32 and clamp/export audio, so a source pin alone does not prove the H1 adapter matches upstream CLI behavior.
Question: does the CUP paper establish our separator+BSR adaptation? Opened https://arxiv.org/html/2603.16926v1 sections2.1/2.2/3. It uses an ensemble and instrument-specific restoration; our one-separator/vocal-only residual pipeline would be an explicitly different adaptation. Table1 reports validation rather than blind-test scores. Opened https://huggingface.co/datasets/yongyizang/MSRBench:250clips, thirteen versions,48k stereo, per-stem archives and CC-BY-NC-4.0. Dataset preview failure is not evidence the archive is unusable. A small subset can check execution but cannot numerically reproduce the full published table; no tune-to-match.

## Source review and import isolation, 2026-11-20
Question: does reusing C1 FAD functions also preserve the original point execution policy? Read exact H1 aggregate package outputs/v25/jobs/v30-h1-aggregate-r1/run.py at hashb9bd3102b0e17243cceadf4dd49cf535ea240d83972ab458629d39e1114f6aec and the already pinned metric bundle. The two function ASTs match; cohort points execute before the two-thread bootstrap block. Preserve default point threading and record runtime, while keeping the original C4 pre-output tolerance. Evidence: provenance/fad_source_review.json; no local numeric execution.
Question: why did SEP_BSR fail before inference? Read its private r1 kernel log and the pinned MSRKit MelRNN imports. The separator bundle has a regular models package, while MSRKit models is a namespace directory. Resolve the unchanged restorer by exact file path and check dependency origins; preserve r1 and all inference settings (DVT006).

## Unchanged SonicMaster CLI source and runtime boundary, 2026-11-20
Read infer_single.py/model.py/utils.py/configs at the locked SM0/SM5 GitHub commits and PR5 fullsong_chunking.py; exact URLs and hashes are in provenance/sonicmaster_cli_source_binding.json. The complete local import closure is pinned. The author requirements_sonic.txt differs from the established C1 runtime, so an unchanged-source smoke is not an author-environment or score reproduction. Offline cache refs/snapshots and readback follow https://huggingface.co/docs/huggingface_hub/v0.36.0/en/guides/manage-cache (Refs, Snapshots, try_to_load_from_cache sections opened). Use original given TRAIN prompts, no default argument changes, and retain SM0 output length instead of quietly cropping it.
