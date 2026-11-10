# v20b handoff

Updated 2026-11-10T08:33:58.302950+00:00. Authorization C1-C3 unchanged. C* 1400/1400 audit PASS, never rescored. A2 stopped at strict FAD baseline tolerance; fixed-B1/C* verdicts NA, zero official analysis runs.

Pilot completed 70/70 dev-1 clips, mean 7.830182 seconds per clip. Calibration completed 50 samples/150 branch pairs; scalar MAE SSIM 7.8478e-9, KLx1000 1.9583e-5, PQ 3.4014e-7; CLAP maximum coordinate deviation 0.00114609. One namespace recovery only; original failure preserved. Both CPU input shards are complete, 1036 total clips.

Prepared immutable G1 (ten dev-1 sources), two remaining GPU shards excluding every pilot ID, and CPU clean-codec generation for all 200 baseline plus 48 train sources. Consult submission-intent and latest-status before dispatch or collection. Budget is reserved before each GPU submission: pilot 1.5 plus two 4.0 T4-hour bounds = 9.5 new, historical 35.49552038198444. No fresh-test scoring or clean-target retrieval.

Watcher 94995 alive, status-only; root STOP absent. Every commit holds the shared git lock. Prepared jobs were each submitted once and verified private with the pinned image. G1 and both codec CPU jobs are running; remaining GPU shard 1 is running and shard 2 running. Next: collect G1/power and generation results, then codec scoring with cache reuse, G2 if feasible, G3 only if G2 passes. The codec-score-dev-1 cache must precede G2 to avoid repeating X/V/S requests. Do not use descriptive codec test results to tune the method. Preserve unrelated dirty artifacts.

Resume SC203 v20b. Read docs/v20/HANDOFF_v20.md, docs/v16/WATCH_STATUS.md and WAKE flags, then continue CODEX_PROMPT_v20b from the first unfinished step. Authorizations C1–C3 are as recorded in docs/v20/AUTHORIZATION.md. Do not duplicate running PIDs or Kaggle kernels; never rescore a sample with an existing result.

Watcher refresh: fourteen controls passed; status-only remote WAKE after 45 minutes of unobservable progress. Old PID 66705 stopped cooperatively; exact stop bytes and released-lock receipt are in v20b/watcher-stall-refresh. PID 94995 is the sole current watcher.
