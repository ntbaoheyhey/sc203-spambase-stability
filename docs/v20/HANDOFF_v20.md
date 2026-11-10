# v20b handoff

Updated 2026-11-10T08:10:22.944398+00:00. Authorization C1-C3 unchanged. C* 1400/1400 audit PASS, never rescored. A2 stopped at strict FAD baseline tolerance; fixed-B1/C* verdicts NA, zero official analysis runs.

Pilot completed 70/70 dev-1 clips, mean 7.830182 seconds per clip. Calibration completed 50 samples/150 branch pairs; scalar MAE SSIM 7.8478e-9, KLx1000 1.9583e-5, PQ 3.4014e-7; CLAP maximum coordinate deviation 0.00114609. One namespace recovery only; original failure preserved. Both CPU input shards are complete, 1036 total clips.

Prepared immutable G1 (ten dev-1 sources), two remaining GPU shards excluding every pilot ID, and CPU clean-codec generation for all 200 baseline plus 48 train sources. Consult submission-intent and latest-status before dispatch or collection. Budget is reserved before each GPU submission: pilot 1.5 plus two 4.0 T4-hour bounds = 9.5 new, historical 35.49552038198444. No fresh-test scoring or clean-target retrieval.

Watcher 66705 alive, status-only; root STOP absent. Every commit holds the shared git lock. Next: dispatch prepared jobs, collect G1/power and codec results, then G2 if feasible, G3 only if G2 passes. Do not use descriptive codec test results to tune the method. Preserve unrelated dirty artifacts.

Resume SC203 v20b. Read docs/v20/HANDOFF_v20.md, docs/v16/WATCH_STATUS.md and WAKE flags, then continue CODEX_PROMPT_v20b from the first unfinished step. Authorizations C1–C3 are as recorded in docs/v20/AUTHORIZATION.md. Do not duplicate running PIDs or Kaggle kernels; never rescore a sample with an existing result.
