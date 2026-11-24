# Independent verification contract, written before C3 compute
C1 analysis code has NOT been opened. The only implementation reads are the authorized Kaggle job/dispatcher/account/access infrastructure and its IO/capacity/hook helpers.
Specifications: docs/v26/prereg/K1plus.md, K1PLUS_SCALE_IMPLEMENTATION.md, HELDOUT_SCALE_STATISTICS.md, K7_SCALE_ANALYSIS.md; docs/v30/prereg/H1.md through H7.md; docs/v29/PREREG_LOCALISATION.md (text only; test60 sealed).

## Tolerance
Machine scalar points on identical per-source tables: abs(a-b) <= 1e-9*max(abs(a),abs(b)); when both are zero equality is required. No added absolute tolerance. Printed report values are checked for correct rounding separately, never used to relax machine tolerance.
Bootstrap: exact seed, RNG, source ordering, resampling and quantile scheme are recorded. Exact matches are MATCH_INDEPENDENT. If implementations differ, estimate endpoint MC SD from20 independent complete10000-draw runs (seeds20263200 through20263219). For two independent10000-draw estimates, MC SE of their difference is sqrt(2)*SD across replications. MATCH_WITHIN_MC requires both endpoints within3 times this SE; report observed differences and this bound. This is numerical reproduction tolerance, not proof of inferential coverage.
Outside tolerance is provisional MISMATCH. Before sending a numerical FINDING, run a third minimal calculation on Kaggle and inspect pairing, order, support, units and rounding. Never adjust a locked verdict.
H5 integer exceedance count under exact draws and all Holm factors should match exactly; alternate RNG differences need binomial MC uncertainty and documented scheme, not an arbitrary p tolerance.
Finite-cohort counts and integer geometry must match exactly. FAD must be recomputed from embeddings for MATCH_INDEPENDENT; reusing C1 FAD draws gives provenance-only verification.

## Execution
Scientific arithmetic, source sampling, influence, bootstrap, census and tests involving numerical methods execute on Kaggle. Mac only metadata/hash/AST/package/render and infrastructure guard tests explicitly requested by the user.
Runtime verification checks the chosen estimator and metadata; a numerical match does not establish hardware parity.
Structural NULL requires verified execution/alias/plan metadata, not merely scores near zero.
A V3 RNG sample of8 K1+ sources must be generated and committed before reading those selected per-source scores. Seed20263203 and original cohort order; sample will be drawn on Kaggle.

## Committed clean-room boundary
Independent source and tolerance commit acee90574a40fba0bfebd1ddcae15524f1118bc3 pushed to origin/lane/c3-verify before any C1 analysis implementation read. Infrastructure-copy exceptions listed above.
