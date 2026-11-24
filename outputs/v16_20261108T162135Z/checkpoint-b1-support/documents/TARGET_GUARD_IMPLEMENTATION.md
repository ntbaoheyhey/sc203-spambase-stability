# Target-degradation guard: verified arithmetic, no new method result

The implementation in `scripts/v16/target_guard.py` reproduces the teammate's guard from the existing 280-sample, 40-source official-validation VRG table. All **1,299 checks passed**, including every reported non-clipping attribute's mean errors, normalization, sample/source counts, eligibility and failed-attribute list across the saved grid. The cached selection scores are reused solely as an arithmetic contract; no configuration is chosen or new waveform scored.

For each target-labelled attribute, average the candidate and SonicMaster absolute errors on the same samples. Take the positive part of their difference, then divide by the mean input error for that attribute. Average the resulting worsening across present, included attributes. The positive part follows the attribute mean; improvements on one attribute cannot cancel worsening on another. The overall limit remains 0.02, and the 0.05 attribute limit applies only with at least ten samples from five sources. Smaller and absent groups remain visible.

The function rejects duplicate/missing sample identities, missing source identities, incomplete or additional target-attribute scores, negative errors and nonfinite inputs. It requires an explicit clipping inclusion flag. Clipping was excluded for the VRG arithmetic reconstruction to match that original table; canonical clipping will be included in a future v16 evaluation only with the existing unified-evaluator evidence attached.

For selected-configuration evaluation, denominators must be frozen from official validation. Missing denominators or values at/below `1e-6` are unresolved, not an automatic pass or a reason to borrow test normalization. The parameter-free descriptive table can use the same-cohort input-error definition already registered. These scopes are recorded explicitly in every result.

Synthetic cases verify source counts, the two threshold conditions, positive-part ordering, nonfinite rejection, incomplete attributes and missing/zero validation normalization. These checks validate software behavior; they do not establish that B1 preserves SonicMaster's edits. Step0 and parity remain closed, and no frozen selected method exists.

Evidence: `outputs/v16_20261108T162135Z/target-guard-contract/{intent,result,reconstructed_guards}.json`; `scripts/v16/audit_target_guard.py`. The original VRG report and scoring protocol remain authoritative for the cached comparison.
