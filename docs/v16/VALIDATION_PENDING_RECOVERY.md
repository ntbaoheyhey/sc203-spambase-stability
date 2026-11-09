# Validation interruption: pending slot 7

The third capacity refusal stopped the original validation campaign with eight
allocated slots: five COMPLETE, two FAIL (slots 0 and 4), and one pending slot 7.
The original remote error kept only the exception type, so its precise historical
cause is unknown and is not retroactively claimed to be diagnosed.

The read-only preflight verifies the original journal and every prior ambiguous
metric intent. Of 232 requests for the pending slot, 212 have complete reusable
results and 20 have no launched metric intent. The two ambiguous requests from
failed slots remain preserved and are disjoint from slot 7. The pending-only
continuation permits zero new trials and retains the sampler and original config.

The wrapper adds detailed budget refusal receipts without changing any bound
scorer, renderer, study or formula. It requires committed source and rechecks the
journal, old intents and complete-campaign storage allowance before continuing.
No failure is erased. No scientific result or permission expansion follows from
this source review. User approval of the KL/PQ/lag amendment remains active.

Evidence: pending-slot7-preflight/result.json, validation-third-capacity-audit/result.json,
and pending-resume-source-review/result.json under the v16 output directory.

## Allocation correction, 2026-11-09T01:30:40.750119+00:00

The pending-only controller completed slot7 then allocated slot8 despite its zero-new-trial request. The total150 and fold30 caps were not exceeded. The original execution remains intact. A prospective invocation guard passed11 synthetic journal controls; the new continuation preflight passed7 metadata cases. It refuses unresolved/new ambiguous calls and resumes only the original study with141 remaining slots after slot8 completes. The first preflight test fixture used pretty JSON instead of JSONL; its FAIL and launch source are preserved, and the corrected fixture PASS does not rerun any official metric. See validation-allocation-guard-controls/, bounded-validation-preflight-controls{,-v2}/ and scripts/v16/continue_validation_bounded.py.
