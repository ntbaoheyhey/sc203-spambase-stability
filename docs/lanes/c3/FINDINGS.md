# C3 findings

The three point discrepancies below exceed the frozen relative tolerance and have independent third-calculation confirmation. They are MINOR numerical discrepancies: all four tested FAD confidence intervals match within MC tolerance and their independently calculated NI upper checks pass. No original verdict was changed.

## C3-FAD-k1-raw — MINOR — inbox C3-007
C3 SVD point -0.0052191615633334631; C1 point -0.0052178925436062729; absolute difference 1.2690197271902903e-06.
Third covariance point -0.0052191615632040111; matches C3=True, matches C1=False under the unchanged1e-9 relative tolerance.
CI status MATCH_WITHIN_MC; independent NI upper pass=True. Observed pinned eigenvalue-cutoff reproduction pending; cause not yet established for this mode.
Scope: point reproducibility/estimator description, not a demonstrated gate failure or evidence of scientific misconduct.
Evidence: outputs/lanes/c3/jobs/c3-fad-k1-raw-r1/collected/c3-fad/result.json SHA256 56ce84261c7a86056caf7ce30799dba8e15059f02c14f27b5fa28072c12a9259; outputs/lanes/c3/jobs/c3-fad-third-k1-raw-r1/collected/c3-fad-third/result.json SHA256 48ea28aa412bfb9e59fc66e80b68a678a9fbbd71912f0d5acf9b6c31ac6414da.
Requested owner action: describe the numerical cutoff and reconcile displayed/machine point claims; retain locked evidence and record any correction as a deviation.

## C3-FAD-h1-raw — MINOR — inbox C3-008
C3 SVD point -0.0013536188531659832; C1 point -0.0013531516852857695; absolute difference 4.6716788021372579e-07.
Third covariance point -0.0013536188535460125; matches C3=True, matches C1=False under the unchanged1e-9 relative tolerance.
CI status MATCH_WITHIN_MC; independent NI upper pass=True. Observed pinned eigenvalue-cutoff reproduction pending; cause not yet established for this mode.
Scope: point reproducibility/estimator description, not a demonstrated gate failure or evidence of scientific misconduct.
Evidence: outputs/lanes/c3/jobs/c3-fad-h1-raw-r1/collected/c3-fad/result.json SHA256 1c943d998fbc5fe2d7c40476be5849cf8532099ec7e0097fb4f020a204b29a91; outputs/lanes/c3/jobs/c3-fad-third-h1-raw-r1/collected/c3-fad-third/result.json SHA256 323548c3379d41493253499461f7c9cd3643e64a1983b145dd8d0d6bb35ce226.
Requested owner action: describe the numerical cutoff and reconcile displayed/machine point claims; retain locked evidence and record any correction as a deviation.

## C3-FAD-h1-aligned — MINOR — inbox C3-009
C3 SVD point -0.00058406752384299043; C1 point -0.00058329804693235676; absolute difference 7.6947691063367074e-07.
Third covariance point -0.00058406752424611241; matches C3=True, matches C1=False under the unchanged1e-9 relative tolerance.
CI status MATCH_WITHIN_MC; independent NI upper pass=True. Observed pinned eigenvalue-cutoff reproduction matches C1.
Scope: point reproducibility/estimator description, not a demonstrated gate failure or evidence of scientific misconduct.
Evidence: outputs/lanes/c3/jobs/c3-fad-h1-aligned-r1/collected/c3-fad/result.json SHA256 0eff3ba9cc5842bb4e945c708aa554a8c7dd8d32482d331676942724e621787e; outputs/lanes/c3/jobs/c3-fad-third-h1-aligned-r1/collected/c3-fad-third/result.json SHA256 f172131a7084f085da86f864f144c93881a22c6ba3bdb4622946f0ad7d88f002.
Requested owner action: describe the numerical cutoff and reconcile displayed/machine point claims; retain locked evidence and record any correction as a deviation.

