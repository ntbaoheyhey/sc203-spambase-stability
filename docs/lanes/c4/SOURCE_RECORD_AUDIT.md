# Fixed-TRAIN source-record audit

Both private v1 jobs are VERIFIED: source1430325 (`c4-source-records-p0-r1`) and source1622914 (`c4-source-records-p1-r1`). Each remote receipt reports48/48 valid records, four passing contract controls and exact equality on six raw C/X mixture rows for PQ, ViSQOL, Mel-SSIM and directional KL. Source, packaged code, remote version and collected-output hashes were checked locally; all metric computations and controls ran on Kaggle.

The records cover mixture and three pseudo-vocal streams, C/X, raw/aligned, and whole/head/tail. Evaluated input support remains1320960 frames, head0:877590 and tail882000:1320960. The aligned C/X intersection is deliberately distinct from the earlier five-arm panel. Exact mixture parity applies only to raw rows; no aligned five-arm parity is inferred.

The two jobs reuse the saved extractor outputs and make no new restoration or separation calls. Reported CPU wall times are1478.544514265s and1344.013863025s respectively. Endpoint construction requires all three extractors; missingness never changes the denominator. Pseudo-vocals remain separator-dependent estimates, not true reference stems.

Evidence: [combined hash audit](../../../outputs/lanes/c4/provenance/source_records_audit.json), [p0 proof](../../../outputs/lanes/c4/provenance/c4-source-records-p0-r1_verified.json), [p1 proof](../../../outputs/lanes/c4/provenance/c4-source-records-p1-r1_verified.json). These are infrastructure checks on two fixed TRAIN sources, with no comparative quality claim or C2 dev/confirm/FREEZE admission. Independent C3 source-record verification remains open.
