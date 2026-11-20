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
