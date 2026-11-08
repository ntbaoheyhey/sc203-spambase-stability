# v15 completion: receipts ingested, P1 remains descriptive official test

The existing R2 and P1 controllers finished at08:38Z and10:14Z on08/11. Their eight stage-receipt hashes match. No controller was killed or duplicated, and this ingestion launched no inference or scoring.

All2,961 P1 metric receipts match their recorded hashes and cover329 sources. Joining their identities to `outputs/v11_20261107T134644Z/split-final.json` confirms **329/329 official-test sources**. The labels247train/82val are internal subdivisions of that official-test cohort. They do not create an official validation set.

The historical `scalar_oracle_pq` gate remains PASS in its original receipt; the independent audit checked1,554 values with maximum absolute error1.60e-14. This result is target-dependent, descriptive/exploratory headroom evidence only. It cannot authorize fitting M3, selecting a route, tuning a threshold or freezing a checkpoint on these sources. The historical `test_scored=false` flag referred to the internal83-source holdout, not the official dataset split.

The current P1 report and v15 status indexes now carry that correction. Their previous bytes are archived alongside immutable snapshots of the corrected versions, so prior statements and their provenance remain reviewable. The delivered Monday addendum and all raw scores/receipts are unchanged. The current continuation is governed by `HANDOFF_v16.md`.

Evidence: `outputs/v16_20261108T162135Z/v15-completion-ingestion/{intent,result}.json` and its `historical/` / `current/` snapshots; original completed receipts remain under `outputs/v15_20261107T234821Z/`.
