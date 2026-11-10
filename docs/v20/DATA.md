# v20 source manifests

Metadata audit PASS at dataset revision 04cc0dd51ff748b41373308d9ee152796c840233: 25,000 sources, including 23,500 train, 500 validation and 1,000 test; seven variants each. All 1,894 pinned metadata files match their hashes. After excluding prior cohorts, 353 untouched test sources remain. Seed 20261110 selects 100 fresh-test sources (700 samples), stratified using degradation metadata; generation only is authorized, scoring is forbidden in this run.

VRG's 280/140 samples are respectively official validation/test, so neither is reused for development. A new 48-source train manifest (336 samples) is source-disjoint from all recorded cohorts and fresh test. Its 24/24-source halves both contain all 19 types; full-dev coverage is at least eight distinct sources per type. The deterministic metadata-only swap and exact per-half coverage are in the audit. No efficacy value, audio render or metric was used to select these manifests.

Evidence: `outputs/v16_20261108T162135Z/v20b/data/audit.json`, `dev.json`, `fresh-test.json`, `official-test-sources.json`. Every manifest has a SHA256 in the audit; each sample has a metadata-row SHA256. Generation receipts now contain every WAV hash.

The earlier usable-audio assumption is now verified by complete generation. GPU caps were removed by the v20c authorization; reservations and terminal session times remain recorded. G1's ten-source power estimate gives source SD 0.0567168 for paired Mel-SSIM and 0.261208 for paired PQ, requiring approximately 64 and 54 sources respectively for 80% power at the registered margins. Each fixed development half contains 24 sources and is underpowered by that approximation; it is not enlarged. This is a prospective normal-approximation estimate, not a power guarantee.

Generation metadata audit PASS: all 336 train clips and 700 fresh-test clips have V/S SHA256 receipts (2,072 outputs), all 148 sources retain seven variants, no missing or duplicate IDs. Input receipts show no fresh-test clean target access and zero metric requests. Evidence: outputs/v16_20261108T162135Z/v20c/generation-completeness.json.
