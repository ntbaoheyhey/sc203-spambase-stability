# C4 independent transport and installation diagnosis

Initial independent source was committed and pushed at9f4b2fac2478c7f96c023398ed6b84f56b30e3ce before opening the merged C4 wrapper/source bundle. The bundle imports the pinned C1 scorer unchanged. Its logmel/SSIM/KL arithmetic matches the public-author recipe, while scalar(wave,clean) passes candidate first to directional KL. The public author's application presents clean first. r2 explicitly uses candidate-to-clean to audit the requested native profile; this is disclosed protocol binding, not outcome-based metric selection.

r1 reached only package installation and failed because its scikit-image wheel was cp311 while the immutable Kaggle image runs Python3.13. No scientific output exists. The original run.py, manifest and log are retained. Remedy1 uses the same scikit-image0.25.2/librosa0.11.0 with a hash-pinned cp313 wheel. No sample, support, estimator tolerance or scientific gate changes.

The C4 source wrapper and original functions were inspected only after the independent source push. No C1/C4 module is imported by the independent scorer. Raw numeric checks, aligned support/lag validation, PQ/ViSQOL, FAD and other extensions retain separate status.
