# Canonical runtime controls before B1

The user-approved KL/PQ/lag protocol was committed at356e9f90 before this audit. The amended experiment is a same-runtime comparison, not exact reproduction of every teammate score.

Verified:50fixed baseline samples /150branch pairs were rechecked;15/15internal checks pass, including common-prefix scalar, PQ and CLAP repeatability; unchanged upstream/file adapter; PCM identity; zero-effect scalar controls; unchanged numerical implementation and runtime. No B1 was rendered or scored by this audit.

External differences remain139KLchecks and4PQchecks at1e-6relative. Maximum absolute KL×1000 discrepancy0.00018225424; PQ8.58307e-6. No additional metric failed. Historical original failures/values are retained, not relabelled PASS. The original387raw-lag flags remain unresolved diagnostics. All comparison branches will use the same original relative timing and1320960-frame common prefix, with all original23groups and additional descriptive lag strata.

The first audit setup failed before model import because the received CSV has a UTF8 BOM. That failure/source remains; the corrected audit took207.664seconds and succeeded. Evidence: `outputs/v16_20261108T162135Z/canonical-runtime-audit-v2/{intent,runtime,controls,result}.json` and50sample records. New GPUhours0.
