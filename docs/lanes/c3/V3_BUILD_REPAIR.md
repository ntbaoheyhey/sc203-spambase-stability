# Independent ViSQOL build transport repair

The preserved c3-waveforms-raw-r2 log establishes an Armadillo dependency download failure (HTTP404), before any scoring. The original ViSQOL source commit remains c3aa2e498e0f7f14202643594335a0b9ee40bdd9 and Bazel remains5.1.0.

Opened the pinned [official WORKSPACE](https://raw.githubusercontent.com/google/visqol/c3aa2e498e0f7f14202643594335a0b9ee40bdd9/WORKSPACE) and [upstream issue126](https://github.com/google/visqol/issues/126). The original SourceForge archive endpoint is unavailable. A bounded streaming hash check of the [MacPorts distribution mirror](https://distfiles.macports.org/armadillo/armadillo-9.860.2.tar.xz) returned200 and4718760 bytes, SHA256 d856ea58c18998997bcae6689784d2d3eeb5daf1379d569fddc277fe046a996b, exactly the original WORKSPACE pin. No archive was saved locally.

Revisionr3 replaces only that one URL in the Kaggle checkout. Bazel still enforces the original dependency checksum. Both WORKSPACE hashes are recorded. No library version, metric formula, source sample, support, waveform, threshold or original verdict changes. The original failed package and compressed log remain preserved. This is the first build remedy after the original failure; any further failure must be diagnosed before another revision.

## Second build remedy: explicit standard header

Both c3-waveforms-raw-r3 and c3-c4-pq-visqol-r1 failed before scoring in Abseil's strings/internal/str_format/extension.h: uint8_t and uint64_t are undeclared. The compiler explicitly identifies cstdint as the missing header. Full original JSON logs are preserved as kernel-original.log.gz, with original-byte SHA256 5815045c97073006f1c85fe8a78e7fed114680de72cf0c0726c6eb41c01999f2 and cbd2ecebc0b3a838570d3defd3bf8c06478c7fefb6f277063dec2675bd5b3fe3 respectively. Decompressed bytes were checked against manifest.remote_log. Readable excerpts label runtime paths; they do not replace the originals.

Opened the [GCC header-dependency porting note](https://gcc.gnu.org/gcc-13/porting_to.html), [GCC preprocessor option documentation](https://gcc.gnu.org/onlinedocs/gcc/Preprocessor-Options.html), and [Bazel C++ option documentation](https://bazel.build/docs/user-manual#cxxopt). These support explicitly including the missing standard header. The GCC note explains the general compatibility issue; it does not establish the failed image's exact compiler version.

Fresh r4 (V3) and r2 (C4) packages add only --cxxopt=-include, --cxxopt=cstdint and their host_cxxopt counterparts to the previous build. The actual compiler version and flags are logged. Source/dependency pins, optimization mode, model bytes, metric implementation, fixture payloads and tolerances remain unchanged. Build success and score agreement are still unverified. This is remedy2 of at most3; preserve any new failure before considering another remedy.
