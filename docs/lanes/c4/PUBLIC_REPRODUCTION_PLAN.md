# Public released-baseline reproduction: prospective scope

This implements E3 of REQUEST_C4_v32.md, independently of C2. C2's N disposition remains binding. Public MSRBench validation is not SC203 TRAIN, C2 dev/confirm, test60 or an official test. No training, prompt/checkpoint/configuration search, method comparison or tuning toward published numbers is permitted.

## Evidence and limits

The [MSRBench paper, sections2 and3.4/Table1](https://arxiv.org/html/2510.10995v1) describes250 vocal clips,10s/48kHz stereo,13 conditions and per-clip inference without extra windows. Its DT0 vocal BSRNN row gives SI-SNR−10.5dB/FAD0.32. The [CUP paper, section3/Table1](https://arxiv.org/html/2603.16926v1) labels its table validation and gives baseline vocal MMSNR1.3365/FAD0.3476. It does not bind the table to an exact condition list, checkpoint digest or evaluator environment. These two tables are distinct protocol references, not optimization targets.

The [pinned MSRKit README](https://github.com/yongyizang/MSRKit/blob/70b715d9f543993d458a6f5fa1600c8b9b2b1c35/README.md) links the public challenge baseline weights and inference.py. The checkpoint card itself only declares its license. The pinned evaluation code uses transformers CLAP, whereas its README setup note says laion-clap. Its MMSNR implementation was added after the MSRBench paper v1 date; that paper describes SI-SNR. Thus exact historical published-number parity is unresolved. Keep the released checkpoint/configuration fixed and report any future reproduction attempt's differences honestly.

## Stage1: archive inventory only

Admit only phase `public-reproduction-intake` with official_split=`validation`, the exact authority in guards.py, and passing remote tests of that current guard source. The separate stage is limited to downloading/hashing the public archive on Kaggle, validating ZIP membership and hashing the preselected files. It makes no waveform decoding, model, metric or training calls. No large file comes to the Mac.

Dataset: yongyizang/MSRBench revision1b7087548d99cda8cec39be8525532bf67cce2af; Vocals.zip3398309544bytes; SHA2563127ab0cb665a95dce7de35b945b40cec36d23c1ff66f764c55f148d4795ff85; CC-BY-NC-4.0. The exact card identifies this as public validation. Select all250 DT0 mixtures and their250 same-ID targets by archive filenames, lexicographically ordered, before any waveform/model/metric outcome. Require250 targets and13 degradation members for every source; retain every selected source. No replacement, score-driven subset or silent missingness.

Preserve the complete private Kaggle archive and a small cohort receipt with member SHA256/size/CRC, not decoded audio. Reject duplicate/traversing ZIP paths, encrypted members, missing pairs or unexpected membership. Public input access is a frozen URL and archive digest; it does not alter private SC203 IAM. Usual STOP/disk/lease/full-owner-capacity/exact-ref guards still apply.

## Stage2: separate fixed released-baseline authority

The intake authority does not admit inference or scoring. After inspecting its metadata, prospectively bind a separate released-BSRNN inference/metric protocol and its guard tests to the exact cohort receipt. Use the existing author default once, preserve failures and report runtime/export/environment differences; no checkpoint, seed or training search. A partial or current-release reproduction is never labeled exact historical paper parity without its missing bindings. FAD requires the complete declared population; two-file or two-channel controls cannot substitute for a published cohort score.

The separate phase public-reproduction-baseline is restricted to PUBLIC_BSR_PROTOCOL.md: full250 DT0 vocal pairs, one fixed released BSRNN source/config/checkpoint, seed0 and author-default FLAC export. It requires a complete pre-outcome archive/cohort receipt, six verified current-source SI-SNR controls and a new remote guard proof covering the baseline helper and all19 authority tests. Its only mounts are the verified intake kernel and pinned metric-runtime wheels. A layout diagnostic, incomplete cohort, changed source, extra dataset or C2 mount is rejected. Until every prerequisite is verified and committed, inference remains inadmissible; the inventory phase itself is unchanged.

Source readbacks: outputs/lanes/c4/provenance/reproduction_sources/. No external waveform or outcome was read when this plan was written.

Further source review before any public waveform/outcome: the preceding MSRKit revision2b2771c849905ee92a5e41f1cec40a5b4a5c8b5e (2025-10-02) uses torchmetrics ScaleInvariantSignalNoiseRatio and the same transformers CLAP/Frechet function bodies. The weight repository revision reports last-modified2025-10-02 and the already pinned vocal weight digest. This makes the pre-MMSNR script a prospective historical-recipe candidate, but does not prove the paper used these exact bytes or library versions. The metadata and original source are retained; no scores were selected or read.
