# v19 S2 third-attempt stop

2026-11-10T01:33:49.743625+00:00

The sole v19 official S2 invocation is attempt 0002. It completed full collection verification, imported the numerical libraries, created the statistical-runtime and empty group-cache binding, then failed at b1_official_analysis.py line 117 with KeyError: ready_for_B1. The stored Step 0 summary has no ready_for_B1 field. The authorized protocol gates pass through their separate gate-report path; this legacy convenience-field lookup is independent of that gate check.

No group computation occurred: groups_computed=0 and groups_reused=0. No analysis.json, decisions.json or report figures exist. Every scientific criterion is NA; this is an execution failure, not evidence of scientific failure. No fourth attempt, data repair, summary edit or scientific source change is permitted in this v19 run. Part A is stopped.

Why preflight missed it: the requested zero-numerical preflight stopped at the numerical-import boundary. The missing field is accessed after those imports. The synthetic end-to-end fixture supplied the convenience field in its invented Step 0 stub, so it did not expose the official receipt schema mismatch. Both checks genuinely passed their stated scope, but were insufficient to detect this downstream compatibility defect. The fixture is not proof of official end-to-end readiness.

Evidence: outputs/v16_20261108T162135Z/v19/s2-official-intent.json, v19/s2-run-result.json, b1-official-analysis/attempts/0002/collection-evidence.json and result.json. No test number was used to choose, tune or route C*.
