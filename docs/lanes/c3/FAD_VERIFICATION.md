# C3 independent FAD verification

Computed on Kaggle from losslessly transported whole-source embeddings. No waveform rescoring is claimed.
The relative point tolerance and 20-run MC tolerance in CLEAN_ROOM.md are unchanged.
H1 covers P5 minus S_off only. Outside-tolerance points require the third calculation before a FINDING.

| Study / mode | Point status | C3 point | C1 point | CI status | NI upper pass |
|---|---|---:|---:|---|---|
| k1/raw | MISMATCH | -0.0052191615633334631 | -0.0052178925436062729 | MATCH_WITHIN_MC | True |
| k1/aligned | MATCH_INDEPENDENT | -0.0043711499891583294 | -0.0043711499891648242 | MATCH_WITHIN_MC | True |
| h1/raw | MISMATCH | -0.0013536188531659832 | -0.0013531516852857695 | MATCH_WITHIN_MC | True |
| h1/aligned | MISMATCH | -0.00058406752384299043 | -0.00058329804693235676 | MATCH_WITHIN_MC | True |

## Third minimal covariance calculation

h1/raw: third point -0.0013536188535460125; matches C3 SVD=True; matches C1 point=False; absolute C1 difference=4.6716826024306712e-07.
h1/aligned: third point -0.00058406752424611241; matches C3 SVD=True; matches C1 point=False; absolute C1 difference=7.6947731375565098e-07.
k1/raw: third point -0.0052191615632040111; matches C3 SVD=True; matches C1 point=False; absolute C1 difference=1.2690195977382857e-06.

## Observed numerical-cutoff diagnosis

These jobs reproduce the observed C1 cutoff after the independent code was pushed. They are not independent statistical evidence.
h1/raw: observed-cutoff point -0.0013531516852903769; matches C1=True; absolute difference=4.6074255521943996e-15.
h1/aligned: observed-cutoff point -0.00058329804693385556; matches C1=True; absolute difference=1.4988010832439613e-15.
k1/raw: observed-cutoff point -0.0052178925436062729; matches C1=True; absolute difference=0.

The original C1 FAD estimator applies an eigenvalue cutoff. Mathematical-formula agreement and reproduction of that pinned numerical cutoff are separate checks. No original verdict has been changed.

## Hash-verified evidence

- outputs/lanes/c3/jobs/c3-fad-k1-raw-r1/collected/c3-fad/result.json; SHA256 56ce84261c7a86056caf7ce30799dba8e15059f02c14f27b5fa28072c12a9259; source commit b4815782254b4bc0f667b719122b1174da41bec3.
- outputs/lanes/c3/jobs/c3-fad-k1-aligned-r1/collected/c3-fad/result.json; SHA256 e2a660589a71098e87afe658edbe80506e5bf2e6d5348d6989d6ddb97adc0b69; source commit b4815782254b4bc0f667b719122b1174da41bec3.
- outputs/lanes/c3/jobs/c3-fad-h1-raw-r1/collected/c3-fad/result.json; SHA256 1c943d998fbc5fe2d7c40476be5849cf8532099ec7e0097fb4f020a204b29a91; source commit b4815782254b4bc0f667b719122b1174da41bec3.
- outputs/lanes/c3/jobs/c3-fad-h1-aligned-r1/collected/c3-fad/result.json; SHA256 0eff3ba9cc5842bb4e945c708aa554a8c7dd8d32482d331676942724e621787e; source commit b4815782254b4bc0f667b719122b1174da41bec3.
- outputs/lanes/c3/jobs/c3-fad-third-h1-raw-r1/collected/c3-fad-third/result.json; SHA256 323548c3379d41493253499461f7c9cd3643e64a1983b145dd8d0d6bb35ce226; source commit 4915f20007060d639290dca419b8b28df0008580.
- outputs/lanes/c3/jobs/c3-fad-third-h1-aligned-r1/collected/c3-fad-third/result.json; SHA256 f172131a7084f085da86f864f144c93881a22c6ba3bdb4622946f0ad7d88f002; source commit 4915f20007060d639290dca419b8b28df0008580.
- outputs/lanes/c3/jobs/c3-fad-third-k1-raw-r1/collected/c3-fad-third/result.json; SHA256 48ea28aa412bfb9e59fc66e80b68a678a9fbbd71912f0d5acf9b6c31ac6414da; source commit 64e0c66e20dd42d81e11e727d841583bdb2958fc.
- outputs/lanes/c3/jobs/c3-fad-cutoff-h1-raw-r1/collected/c3-fad-cutoff/result.json; SHA256 55804011c2affb35eec263ec737055c1d228f3bbf91c69b57107e01defb26e45; source commit 5332cfc7a1e724fa1bd42df225b74f5ca5037f01.
- outputs/lanes/c3/jobs/c3-fad-cutoff-h1-aligned-r1/collected/c3-fad-cutoff/result.json; SHA256 7d6e43e0f458808a2ac52f1cf7defe946d1f3a1a3650c1b026d8cad2f7630c20; source commit 64e0c66e20dd42d81e11e727d841583bdb2958fc.
- outputs/lanes/c3/jobs/c3-fad-cutoff-k1-raw-r1/collected/c3-fad-cutoff/result.json; SHA256 28ca0ce3d499da7a3d6c37b4af964dfedd4d248b2c78614b9c769e77f56bb58b; source commit 5332cfc7a1e724fa1bd42df225b74f5ca5037f01.
