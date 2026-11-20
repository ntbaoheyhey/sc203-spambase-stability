# C2 learning record
Status: IN PROGRESS. This is not a preregistration. Every claim below names evidence actually opened; unknowns remain unknown.

## L5 — orchestration guards (local sources opened)
Question: what protects a private submission and prevents duplication?
Sources read: scripts/v25/job.py, dispatch_mentor_cpu.py, account_pool.py, live_capacity.py, dispatch_io.py; scripts/v24/kaggle_access.py. The first combined terminal read was truncated, then the dispatcher header and job tail were reopened.
Understanding: a PREPARED manifest does not prove remote absence. An exact-ref status plus fully paginated authenticated owner inventory is required before a save. Script and manifest bytes must match committed bytes; privacy, source hash, image, accelerator and metadata require readback. Reconcile uncertain acceptance without another save. SUBMISSION_REJECTED is terminal for admission. Live session counts include QUEUED and sessions outside local manifests; read real GPU quota immediately before GPU admission.
Design consequence: copy guard logic to the C2 prefix, preserve atomic receipts and exception redaction, enforce current leases.C2 at final save, keep C1 manifests read-only, and never use root-wide historical STOP semantics in place of the current C2 STOP contract.
Open issue: ensure_inputs currently requires historical onboarding readiness; two C2 accounts need a separately guarded bootstrap path with mount/private/manifest evidence before scientific jobs. No readiness claim yet.

## L1 — repo history
Pending selected TRAIN and design-only sources. Do not open LOCALISATION_REPORT.md wholesale or partial test60 output.

## L2 — architecture and dataset
Search located official AMAAI-Lab repository, dataset card, arXiv 2508.03448 and PMLR publication. Search snippets are discovery only; factual claims will follow actual source opening.

## L3 — prior art
Search located arXiv 2601.04343 and 2603.16926 and the authors' repository. Verification pending.

## L4 — methodology
Pending paired design, source-level split, power, non-inferiority and distribution-shift analysis.

## L6 — metrics
Pending exact implementation and applicability audit. No metric selected yet.

### L5 guard implementation readback
Independent copies now live under scripts/lanes/c2/. Thirteen metadata-only behavioral tests passed (outputs/lanes/c2/guard_tests_receipt.json): reject wrong lane/ref, re-read transferred leases, current STOP files, path escape, duplicate lease, scientific admission before prereg, accidental GPU/test mounts, uncertain intent, existing exact-ref and 403 ambiguity, live QUEUED/C1 residual/foreign-session capacity. Dispatcher preserves SUBMITTING bytes and holds that account; SUBMISSION_REJECTED is not retried. All child Python calls disable bytecode to preserve shared interpreter/code read-only use.
Five actual quota reads and thirty private resource metadata readbacks are saved in outputs/lanes/c2/account_checks/. New-account bootstrap packages are CPU-only and pin the known K0 stage manifest hash; no audio or score files are opened. CUDA is intentionally not tested by a CPU session and must be checked at first actual GPU use. Input grants retain private owner/version and additive viewer readback guards; only current C2 recipients can be granted.

### L2 exposure warning under investigation
Actually opened Hugging Face dataset revision 04cc0dd51ff748b41373308d9ee152796c840233 through its API and the live splits endpoint. Both advertise only a single train split. A2-D1 claims three published splits and a fresh validation set; these claims are not accepted. Its cited upstream source revision returned HTTPError for both training/config files; this alone does not prove the code does not exist. Independent exact-source follow-up is required before cohort design.

### L5 shared IAM correction
Canonical IAM locks must serialize all lanes on the same resource inode. Per-lane locks cannot do that. Adopted C1-005: read-only open of C1-owned existing lock plus exclusive flock; missing lock requires C1 creation. Evidence: outputs/lanes/c2/guard_tests_receipt_20261120T0202.json (15 tests PASS).
