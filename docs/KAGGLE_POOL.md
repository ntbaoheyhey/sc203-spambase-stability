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

All nine accounts passed the private GPU bootstrap: CUDA/Tesla T4, all seven attached input mounts, and both pinned stage manifest hashes. Recipient readback also passed for all 15 provisioned inputs on all nine accounts (135 checks).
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

## Observed ready pool

Account | Registration | Available Kaggle quota hours after bootstrap
--- | --- | ---:
`doanemily` | New profile | 5.95
`hngnguynqucc` | New profile | 8.03
`vyonle` | New profile | 6.20
`khanhvyk` | New profile | 3.92
`vanthinhh` | Existing exact duplicate | 5.60
`nthkhanh` | New profile | 29.99
`maitvng` | New profile | 29.99
`gianghuongtruong` | New profile | 2.79
`hoangan269` | New profile | 3.60

Observed at 2026-11-19T06:24:38.786795+00:00. Quota is Kaggle session time and is checked again before GPU submission.

The sole dispatcher was reloaded during an observed idle interval: PID 17735, caffeinate PID 17736. Remote jobs were preserved. New localisation scoring packages now choose a READY account by capacity; explicitly assigned inference jobs retain their owner. Other new lanes can use `choose_account` and `ensure_inputs` from `scripts/v25/account_pool.py`.

Evidence: `outputs/account-onboarding/20261119/verification.json`, `pool.json`, `routing_readback.json`, `dispatcher_reload.json`, and per-account bootstrap `result.json`. Registration and provisioning helpers are archived under the same receipt directory.
