# C3 secondary aggregate verification

All numerical checks ran on Kaggle using prereg-derived C3 code committed before execution. All input and collected output hashes were rechecked locally. No C1 analysis imports or changed tolerances.

| Study | Comparisons | Status counts |
|---|---:|---|
| H2Q | 144 | {'MATCH_INDEPENDENT': 144} |
| H3 | 48 | {'MATCH_INDEPENDENT': 48} |
| H4 | 72 | {'MATCH_INDEPENDENT': 72} |
| H7 | 12 | {'MATCH_INDEPENDENT': 12} |

H3: both configured implementations remain NULL under the reproduced scalar rules. Resemble whole ViSQOL fails NI in raw and aligned modes. This does not establish equivalence or verify Apollo structural identity, FAD or runtime.
H4: P, C and I remain UNRESOLVED; the adjusted intervals reproduce NO_RESOLVED_MECHANISM. No causal mechanism was established.
H2-Q: all six lengths reproduce the scalar superiority and four scalar NI checks. The three longer lengths have tail superiority, but their full five-gate WIN requires independent FAD and is not certified here.
H7: all channel-to-distance RMS checks and all twelve sign-concordance labels agree. This verifies aggregation of saved distances, not waveform-to-Zimtohrli metric scoring or human validity.

## Evidence

- H2Q: outputs/lanes/c3/jobs/c3-secondary-h2q-r1/collected/c3-secondary/result.json; SHA256 750a0339509cb50d6387360eb081deee797790091d08b9ce94b66d496ac6d559; submission da5a5135509f31c00c380b83aaf761d928fbf1e4.
- H3: outputs/lanes/c3/jobs/c3-secondary-h3-r1/collected/c3-secondary/result.json; SHA256 19d8c568f1da9f4f00cd1eea4588a6c63be59edfb8c5e5aed6da3ff6f7d87e4b; submission da5a5135509f31c00c380b83aaf761d928fbf1e4.
- H4: outputs/lanes/c3/jobs/c3-secondary-h4-r1/collected/c3-secondary/result.json; SHA256 de3193525921a4240d0929617ef259ac159b8cb4bdb76df92c4a0717bb3197f3; submission da5a5135509f31c00c380b83aaf761d928fbf1e4.
- H7: outputs/lanes/c3/jobs/c3-secondary-h7-r1/collected/c3-secondary/result.json; SHA256 d992f499077c5ce0e47808e83a1e298d4796e291a07ece8d6ff0ff65225d6d60; submission da5a5135509f31c00c380b83aaf761d928fbf1e4.
