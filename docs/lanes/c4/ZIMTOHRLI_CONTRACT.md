# Current upstream Zimtohrli extension — preregistered implementation checks
Not challenge-era parity. No C2 score or confirm data used.

Build google/zimtohrli commit bca3c9cdaa505b2c1c2c4ef083c514db9f5f1d94 and its pinned Highway submodule7fff3c667fb62475cdfb2b6c441452c8223c1a67 on Kaggle CPU. setup.py declares pyohrli0.2.1; the PyPI metadata endpoint returned404, so there is no assumed pip release. Record compiled binary and Python wrapper hashes and runtime versions.

Raw Pyohrli.distance, original parameters and temporal warping; do not map to MOS. Explicit arithmetic-mean mono after the same pinned48kHz resampling as MMSNR. Input support/channels must match, be finite and at least1s. Samples outside[-1,1] are missing with a reason, not clipped or normalized. Exactly silent downmixed references are also missing with a reason.

Technical tests written before output: self-reference absolute distance<=1e-6, deterministic repeat, fixed-seed noisy candidate distance greater than self-reference, explicit silent/out-of-range missingness, support mismatch rejection. These test implementation sanity, not scientific margins or human judgments. No borrowed challenge numbers as test targets.
