# Prospective source CV implementation — no real trials

`b1_selection_cv.py` now evaluates source folds over cached score tables. It does not read audio, launch Optuna, select a real configuration or produce a freeze. Its public entry point rejects test scope and keeps the original real-data gates. The existing 64-source fold manifest is unchanged.

Each fitting partition estimates its own input-error normalizers and learns any eligible single-label route. The held-out partition cannot change either. Routing requires at least ten fitting samples from five fitting sources; ambiguous, mixed or under-supported labels retain S. Candidate routes obey the PQ/KL/target-guard constraints, with exact fidelity ties resolved S, B1-0, B1-C. Alpha zero uses the original S scores exactly.

For pooled out-of-fold guard arithmetic, each held-out sample uses the normalizer estimated from its fitting partition. For each attribute, average those signed normalized error differences with sample weights, then take the positive part. Average over present included attributes. This specifies the prospective protocol's pooled guard without taking positive parts separately in each fold. A missing or floor-level fitting normalizer leaves the aggregate unresolved; it is never replaced with the held-out input error. The original 0.02 mean and 0.05 eligible-attribute thresholds remain unchanged. With constant normalizers this reduces to the previously verified guard definition.

All 31 constructed-score controls passed. They verify source-disjoint folds, retention of all variants, feasible route selection, exact ties and alpha-zero identity, conservative routing with sparse labels, lack of influence from held-out scores on a route fit, training-only normalizers, pooled guard arithmetic, and rejection of incomplete, duplicate, nonfinite or test-scoped inputs. These are software controls, not validation outcomes or evidence of B1 efficacy.

The caller must still bind every cached score table to its complete transform configuration, waveform hashes and canonical scoring runtime. This arithmetic module does not verify that external provenance itself. The Optuna scheduler, persistent trial accounting, importance analysis and committed freeze checks remain separate work. The maximum remains 150 total real trials, split across five seeds.

Evidence: `outputs/v16_20261108T162135Z/b1-selection-cv-controls/{intent,result}.json`; `scripts/v16/test_b1_selection_cv.py`.
