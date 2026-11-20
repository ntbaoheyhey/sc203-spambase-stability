# Released test60 secondary verification

Authorization remains C1-006 VERDICT for independent verification only. No tuning or F8 extension.
All scientific calculations ran on Kaggle using committed C3 code. Local validation checks source/input/output hashes, partition coverage and saved comparison flags.

| Package | Table comparisons | Leakage comparisons | Status counts |
|---|---:|---:|---|
| core/htdemucs | 6720 | 70 | {'MATCH_INDEPENDENT': 6790} |
| supplement/htdemucs | 4368 | 0 | {'MATCH_INDEPENDENT': 4368} |
| supplement/mixture | 1008 | 0 | {'MATCH_INDEPENDENT': 1008} |

Available packages: 3/8. Saved comparison counts: {'MATCH_INDEPENDENT': 12166}.
Available results pass: True. All eight packages verified: False.
Coverage includes the saved vocal/no-vocal classes, six groups plus ALL, raw/aligned and whole/head/tail domains for each completed package. Missing and all-NA endpoints retain their original semantics; agreement does not turn unavailable measurements into observations.
These are aggregate and saved-row arithmetic checks. Waveform-to-metric validity, causal attribution, human perceptual validity and equivalence are not established.

## Pending packages

- c3-test60-secondary-core-melband-kj-r1
- c3-test60-secondary-core-mixture-r1
- c3-test60-secondary-core-scnet-small-r1
- c3-test60-secondary-supplement-melband-kj-r1
- c3-test60-secondary-supplement-scnet-small-r1

## Evidence

- outputs/lanes/c3/jobs/c3-test60-secondary-core-htdemucs-r1/collected/c3-test60-secondary/result.json; SHA256 9d305360b58f6765b1e76b6b6ff3e0e22efb7bca06c2c015a60ef8c18cb86e1c; submission edbb89c4743cc5e058514afa332ff18085704321.
- outputs/lanes/c3/jobs/c3-test60-secondary-supplement-htdemucs-r1/collected/c3-test60-secondary/result.json; SHA256 4ee60856117abf43531e4df5a3a9aff6a23cb8d1c156ce2581fccaa9b1db2934; submission edbb89c4743cc5e058514afa332ff18085704321.
- outputs/lanes/c3/jobs/c3-test60-secondary-supplement-mixture-r1/collected/c3-test60-secondary/result.json; SHA256 608ba0986dddda2976bbaf86fb0840b739902f649d0ed34bf104f62e217f26f4; submission 73d93bce6cefbe686f34753dc2c9a116b042366c.
