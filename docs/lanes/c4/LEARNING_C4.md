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
