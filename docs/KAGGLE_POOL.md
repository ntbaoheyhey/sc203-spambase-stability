# Kaggle account expansion — 19 November 2026

The user explicitly supplied nine credentials and requested duplicate checks,
live verification, the same SC203 input access as prior accounts, and additional
capacity for the running lanes. This extends the historical eight-account limit
only to these nine verified identities. Credentials remain owner-only outside Git.

Eight new profiles: `doanemily`, `hngnguynqucc`, `vyonle`, `khanhvyk`,
`nthkhanh`, `maitvng`, `gianghuongtruong`, `hoangan269`.
`vanthinhh` is an exact duplicate of the existing credential and is reauthorized.
There are 18 stored profiles; 17 are currently authorized for SC203 compute.
The historical `annguynvn9205` profile is not enabled by this request.

Live identity and quota checks passed for all nine. Receipt:
`outputs/account-onboarding/20261119/registration.json`.

Onboarding is in progress. Do not infer runtime readiness from credential validity.
Only accounts with `status=READY` and `bootstrap_pass=true` in
`outputs/account-onboarding/20261119/pool.json` may be selected by the new pool.
Private input grants preserve resource owners, versions, code, and existing IAM.
Remote bootstrap verifies CUDA, mounted inputs and pinned stage manifest hashes;
it does not decode audio or run research metrics.

Pool integration: `scripts/v25/account_pool.py`; active authentication allowlist:
`scripts/v24/kaggle_access.py`. Existing active or completed job assignments are
preserved. Additional capacity is for new packages, subject to actual quota,
the existing 2 GPU / 5 CPU per owner limits, exact-ref guards, committed packages,
and all existing scientific gates.
