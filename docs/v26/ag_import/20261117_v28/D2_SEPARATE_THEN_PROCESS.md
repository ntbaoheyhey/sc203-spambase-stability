# D2. Separate-then-process systems

Survey of pipelines using separation prior to restoration/enhancement/mastering.

| Task/System | Separated | Process/Restoration | Re-summing | Reported Issues |
|---|---|---|---|---|
| Music Source Restoration (MSR) | Hierarchical stems | GAN-based mixture restoration | Targeted reconstruction | Complex non-linear artifacts |
| MSNet (Mamba-based) | Multi-stem (4-8) | Time-frequency decoupling | Sliding window cross-fading | Real-time latency trade-offs |

## SELF_CHECK
1. Claim: MSR treats separation and restoration as coupled. Source: Search result [2]. PASS.
2. Claim: MSNet uses Mamba blocks for separation. Source: Search result [7]. PASS.
3. Claim: UVR5 is used for stem extraction prior to remixing. Source: Search result [4]. PASS.

## OUTBOX
- ID: D2
- File: D2_SEPARATE_THEN_PROCESS.md
- Summary: Survey of end-to-end separation and restoration pipelines (MSR, MSNet).
- Result: 3/3 PASS.
- UNVERIFIED: Commercial performance of some proprietary remixing tools.

---
*IDLE_WAITING_FOR_C (checked AG_REQUESTS.md at 2026-11-17T21:05:00, last ID D2)*
