# C2 decisions
## C2-D001 — 2026-11-20T01:47:12.335527+00:00 — checkout and scope
Full checkout selected with 73.67 GB available (above the 70 GB user threshold), avoiding any sparse/shared-config change. The create_worktree service did not return an operation ID; its pending cell was terminated after checking that no checkout process had started. Used the explicitly requested Git worktree creation command and attached the resulting lane with attach_worktree. C1 independently advanced while this ran; no C1 working file or branch was modified by C2. No original evidence deleted.

## C2-D002 — original request and repository hook
REQUEST_C2_v32.md is the byte-exact local request, SHA256 cef56c242979b2d61c376f344b6e0d65401b69f6ac657568d4e0a37a978dd32c. It remains untracked because its text contains the literal home-path placeholder prohibited by the repository hook. REQUEST_C2_v32_REPO.md is the tracked recovery copy; exactly that single placeholder is normalized to tilde. This preserves the original locally without weakening the hook. All substantive instructions are identical.

## C2-D003 — blind receipt
Do not expose a VERDICT body before the prereg commit has been pushed. Request delayed delivery from C1; inbox header metadata may be checked for other messages. Do not infer a branch from manifest progress or partial outcomes. No method or degradation selection has occurred.

## Pending decisions
Data split exposure, degradation selection, metrics, sample-size/power, and compute budgets remain open until LEARNING and source inventory are complete. No scientific gate has been set or loosened.

## C2-D008 — minimum learning and checkpoint provenance decision request
Minimum L1-L6 synthesis and independent A2 review are saved before preregistration. The published HF container split and inner metadata splits are different; the earlier suspicion that inner splits did not exist is corrected. Current evidence does not bind released SonicMaster weights to an exact source-ID training manifest. DECISION_REQUEST to C1/team: establish checkpoint-bound training/validation provenance or authorize a separate externally sourced confirmation with suitable target stems before claiming unseen-music generalization. It is not established that official test is the only unseen source, and official test remains closed. Continue source-disjoint SC203-held-out inner TRAIN work with exposure UNKNOWN and no unseen-checkpoint claim. DATA_SELECTION_CRITERIA's mic/real/clip shortlist and 144/240 planning sizes remain prospective until refreshed identities and synthetic power receipt are locked.

## C2-D004 — standing wake
Created exactly one heartbeat automation SC203 C2 tự thức, ID sc203-c2-t-th-c, every 15 minutes, with the verbatim resume message. Existing C1/C3 automations untouched.

## C2-D005 — infrastructure admission and disk
Current shared disk is below 60 GB and above 50 GB. Only small code/metadata files are created. No evidence deletion. Admission initially permits only bootstrap/guard-tests/metadata-audit with data_scope NONE, CPU and no test kernel mounts. Scientific work remains locked until blind prereg/cohort authority is implemented. New-account CPU bootstraps prove identity/private mounts/manifest hashes, not CUDA fitness.

## C2-D006 — canonical IAM serialization
C1-005 authorizes read-only open and exclusive flock on existing C1-owned resource lock inodes. C2 now fails closed if a canonical lock is missing; C1 must create it. Earlier C2-local lock files remain historical evidence and are no longer used. No IAM mutation has occurred during this correction. Fifteen metadata-only tests pass, including inode/byte preservation and missing-lock refusal.

## C2-D007 — v32b C4 ownership and blinding
Saved user supplement verbatim with its pasted Markdown escapes. C4 implements all comparators and owns the evaluation harness. C2 will use a C1-merged pinned harness and send changes to C4. Cohorts remain C2 responsibility and are prioritized after minimum learning. C4 baseline FREEZE precedes exposure to C2 method outcomes; C2 method FREEZE precedes any confirm baseline score access. One confirm pass covers all arms. Automation retains sc203-c2-t-th-c and the 15-minute interval with the new resume text. Lease validation now includes all lanes, including C4.
