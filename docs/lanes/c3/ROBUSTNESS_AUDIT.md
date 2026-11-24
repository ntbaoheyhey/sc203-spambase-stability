# Post-hoc robustness audit

All eight tail-effect vectors retain positive pointwise percentile lower bounds after every single-source deletion and after the recorded adverse deletions of the largest 1, 2, 4 or 8 effects. These are descriptive sensitivity analyses, not a new confirmatory decision or full five-gate WIN certification.

Source, input and output hashes were checked. All numerical work ran on Kaggle with 10000 draws and the seeds in V5_CONTRACT.md. The Mac only validated hashes and rendered saved fields.

| Study | Mode | Metric | Lowest LOO lower bound | Delete-largest-8 mean [lower, upper] |
|---|---|---|---:|---|
| k1 | raw | pq | 0.216326 | 0.206920 [0.163184, 0.250873] |
| k1 | raw | visqol | 0.180338 | 0.180542 [0.152767, 0.209588] |
| k1 | aligned | pq | 0.216237 | 0.206828 [0.162028, 0.250817] |
| k1 | aligned | visqol | 0.180503 | 0.180736 [0.152999, 0.209788] |
| h1 | raw | pq | 0.174753 | 0.170674 [0.133393, 0.206867] |
| h1 | raw | visqol | 0.158071 | 0.156215 [0.131336, 0.182485] |
| h1 | aligned | pq | 0.168835 | 0.165797 [0.126037, 0.204038] |
| h1 | aligned | visqol | 0.158267 | 0.156385 [0.131414, 0.182348] |

Removing sources chosen by their observed effects makes the deletion intervals unsuitable for post-selection coverage claims. The saved result retains all source identities and each deletion result. Raw and aligned endpoints show the same sign pattern in this audit; this does not establish equivalence between processing modes.

## n16 design sensitivity

| One-sided alpha | Power at standardized excess 0.5 | Excess for 80% power |
|---:|---:|---:|
| 0.02500000 | 0.464809 | 0.749466 |
| 0.00416667 | 0.193984 | 0.986331 |

These are iid Gaussian paired-t sensitivity calculations. They are not observed power, exact bootstrap power, or power of the OR/NI/composite decision. H3/H4 NULL does not establish equivalence.

## Limits

Metadata establishes 64 distinct source identifiers and clean-file byte hashes. Artist, album and same-recording membership remain unavailable; distinct bytes do not prove independent sampling units. No artist-cluster bootstrap was invented. Paired standardized effects measure variation across sources, not a perceptual noise floor; neither audibility nor a human just-noticeable difference is established.

Full NI-gate deletion sensitivity, checkpoint exposure and cluster dependence remain open. No locked estimator, margin, cohort or verdict was changed.

Result: outputs/lanes/c3/jobs/c3-robustness-r1/collected/c3-robustness/result.json
SHA256: b297025625957da858f35fce00002ccb11b9472eec81cb1741a4a321bd1e226c
Submission commit: 73be246817155b3e7133cf84e49336964b714275
