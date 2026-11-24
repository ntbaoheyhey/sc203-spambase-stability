# H5 source-receipt replay

Target: one original H5 six-claim table, using unchanged source at0312f24e0a1d0192b0995553d70daed64072c0e3, script SHA2560db5c07e58d67a7b88bf546a7b3d16a9abb2fabf6f764485df38c515a62647bc. Original path: outputs/v25/jobs/v30-h5-holm-r1/run.py. This is reproduction of the original implementation, separate from C3's completed independent H5 calculation.

On Kaggle CPU, mount lquangnhtt/sc203-v21-pinned-metric-wheels-20261110. Preserve the original script as original_run.py. It contains the compressed source and fixed TRAIN score payload, checks its own source/payload hashes, and installs the pinned offline runtime. In a fresh clone with no generated files, run:

```sh
python -B original_run.py
```

Compare h5-holm/table.json and source-deltas.json byte hashes with the original result receipt; compare all scientific fields of result.json while separating elapsed runtime. No model/metric inference, official test, or new method selection occurs.

Transport restriction: the GitHub repository is private (authenticated repository metadata checked). No credentials are included. C3 creates a tiny source snapshot repository on Kaggle and clones that repository into a new directory before executing the command. This meets isolated replay of the transported receipt, but does not certify a full fresh clone of the private GitHub repository or the root README route. No new local checkout or large local archive is created. Record this limitation in REPRO_GAPS.md.
