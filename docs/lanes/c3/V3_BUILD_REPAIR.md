# Independent ViSQOL build transport repair

The preserved c3-waveforms-raw-r2 log establishes an Armadillo dependency download failure (HTTP404), before any scoring. The original ViSQOL source commit remains c3aa2e498e0f7f14202643594335a0b9ee40bdd9 and Bazel remains5.1.0.

Opened the pinned [official WORKSPACE](https://raw.githubusercontent.com/google/visqol/c3aa2e498e0f7f14202643594335a0b9ee40bdd9/WORKSPACE) and [upstream issue126](https://github.com/google/visqol/issues/126). The original SourceForge archive endpoint is unavailable. A bounded streaming hash check of the [MacPorts distribution mirror](https://distfiles.macports.org/armadillo/armadillo-9.860.2.tar.xz) returned200 and4718760 bytes, SHA256 d856ea58c18998997bcae6689784d2d3eeb5daf1379d569fddc277fe046a996b, exactly the original WORKSPACE pin. No archive was saved locally.

Revisionr3 replaces only that one URL in the Kaggle checkout. Bazel still enforces the original dependency checksum. Both WORKSPACE hashes are recorded. No library version, metric formula, source sample, support, waveform, threshold or original verdict changes. The original failed package and compressed log remain preserved. This is the first build remedy after the original failure; any further failure must be diagnosed before another revision.
