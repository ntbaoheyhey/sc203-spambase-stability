# KL arithmetic diagnostic — original parity gate remains FAIL

This analysis uses the saved mean log-mel vectors from the existing 50-sample Kaggle CPU baseline check. It reads no new waveform, computes no B1 score and changes no metric or threshold. All 150 input/VAE/SonicMaster-to-clean pairs are retained.

For each fixed float32 vector pair, the unchanged algebra was evaluated in float32, float64, and decimal arithmetic with 50 and 80 digits. Decimal inputs are exact representations of the stored binary floats; the small additive constant is decimal `1e-10`. The decimal calculations agree after conversion to a reported double. Float64 differs by at most `2.84e-14` in KL×1000. These checks validate the high-precision diagnostic for these cached vectors; they do not reconstruct the original GPU-run scorer's full mel arrays.

| Quantity | Result |
|---|---:|
| Samples / branch pairs | 50 / 150 |
| Float32 error exceeds the original `1e-6` relative tolerance | 146 / 150 pairs |
| Median absolute float32 arithmetic error, KL×1000 | 0.0000421065 |
| Maximum absolute float32 arithmetic error, KL×1000 | 0.000189590 |
| Maximum float32 normalization-sum deviation from one | 0.000000124797 |
| Pairs improved by a float32 `log1p` rewrite | 68 / 150 |
| Slightly negative KL values in original exported table | 2 |

The relevant observation is about precision: even with the mel means held fixed, float32 downstream arithmetic error usually exceeds the requested cross-runtime tolerance. The normalization and signed log terms are sensitive to rounding, especially for similar distributions. Rewriting just the logarithm is not a general resolution. The actual upstream measure normalizes mean log-mel values; this audit preserves that definition rather than substituting a conventional energy-distribution KL.

This is **not** proof of which compiled library, FFT, reduction order or CPU instruction caused the original mismatch. It is also not a justification to report the original gate as passed. The original 139 failures out of 150 KL checks, unchanged input hashes, identical function ASTs and all previous dispatch probes remain the evidence for reproduction parity. A new canonical-runtime comparison still requires the explicit amendment described in `PROPOSED_GATE_AMENDMENT.md`; that proposal is pending.

Evidence: `outputs/v16_20261108T162135Z/kl-precision-audit/{intent,records,result}.json`, `scripts/v16/kl_precision_audit.py`. No replacement metric, fitted correction, new GPU time, parameter selection or test-method score was produced.
