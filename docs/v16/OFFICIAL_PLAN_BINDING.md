# Official identity binding — metadata and refusal checks

The inherited audit finished at 2026-11-08 23:02:31Z: **42/42 controls passed**. It binds the 1,400 official-test samples (200 sources, seven variants each) and 64 official-val samples (64 sources) to their original IDs, prompts, target attributes, folds and four waveform descriptions. All 5,856 descriptions retain the existing SHA256 pins and common-prefix specification. Test and validation are source-disjoint. No waveform payload was read and no model, metric, selection trial or GPU allocation ran.

`b1_official_plan.py` requires current and staged metadata bytes to match committed evidence, verifies the preregistration ancestor and rejects changed membership, source/variant identity, aliases, split labels, folds, waveform paths, hashes and format descriptions. Both execution entry points read the actual scientific receipts and refuse before numerical/model imports or waveform IO. They do not accept a caller-supplied PASS or an override flag.

The refusal retains all three original failures: 387 lag flags versus 14 allowed; 139 external KL checks; four external PQ checks. A metadata PASS is not a scientific PASS or execution authorization. Generated fixture aliases remain confined to software tests and cannot represent official sources.

The returned plans are deterministic specifications for a later controller. They do not yet prove successful official execution, and no official score table exists. Each permitted payload read must still verify its file hash and header; this metadata audit did not rehash the large WAVs. A changed protocol requires its own explicit decision and committed evidence.

Evidence: `outputs/v16_20261108T162135Z/official-plan-binding-audit/{intent,result,test-plan,val-plan}.json`; implementation and driver: `scripts/v16/{b1_official_plan,audit_official_plan}.py`. Original preflight and closed-gate receipts remain unchanged.
