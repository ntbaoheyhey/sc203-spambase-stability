> **Cập nhật 03/11/2026:** TA/nhóm đã đồng ý đề tài và chọn official SonicMasterDataset, GPU Kaggle T4 ×2. Nội dung MUSDB/chờ duyệt/ngân sách dưới đây là lịch sử, không dùng để chạy. Protocol và code hiện hành: [Kaggle runbook](../kaggle/README.md), [amendment](../kaggle/AMENDMENT.md).

# Preregistration v4 — SonicMaster refinement, chưa chạy thật

Bản hiện hành thay H2 preregistration trước clarification. **Anchor paper: SonicMaster, ICML 2026, A***. Rank áp dụng cho paper gốc. Commit proposal không cấp phép chạy baseline/model. Chưa có training/inference experiment cho hướng này.

## Hypotheses và scope

H1: refiner trên frozen SonicMaster tăng song-level mel-SSIM ít nhất 0.03, lower 95% CI > 0, đồng thời giữ ≥95% baseline attribute restoration benefit. H2: dưới cùng constraint, refiner hơn best validation-tuned scalar blend ≥0.02 SSIM. H3: preservation loss có lợi so với matched head bỏ loss này. Các ngưỡng là ASSUMED targets, không phải effect đã đo.

Core là 30-s music snippets, ưu tiên EQ/dynamics; compound conditions dùng để kiểm stability/transfer. Không claim raw-stem MSR, source separation, live restoration hoặc whole-song consistency. Head ≤2M trainable parameters, không train backbone từ scratch.

## Model/data identity lock

Baseline: amaai-lab/SonicMaster, revision 93c7fa73c4dd446c9e656af34524b5f6a416afda; file/hash/size trong YAML. Model card Apache-2.0; VAE dependency phải audit terms/access riêng. Verify repo revision, config và missing/unexpected checkpoint keys trước inference; không dùng strict=False để âm thầm bỏ mismatch.

Core evaluation dùng **MUSDB18-HQ mixtures** làm clean reference cho music restoration (không tách stems): 100 official train songs, trong đó 14-song validation list của musdb package để lại86 adaptation-train; official test50songs. Mỗi song chọn bốn non-overlapping30-s windows theo policy cố định trước score, hoặc ít hơn nếu không đủ duration; không pad để tăng n. Group theo canonical track/song ID; mọi crops/degradations cùng song giữ cùng split.

Đây là **protocol mở rộng/OOD so với SonicMasterDataset**, không reproduction headline0.609/0.073 của paper. Phải đo frozen baseline trên cùng MUSDB protocol trước khi claim gap/improvement. Jamendo training declarations giảm sự trùng nguồn hiển nhiên nhưng không chứng minh VAE/backbone pretraining không overlap; audit identities và disclose uncertainty.

Training/validation core có EQ và compression theo recipe/parameter definitions của SonicMasterTable 6, với phiên bản code/params/seeds được khóa; thêm clean/no-op controls. Miền severity và split recipe phải đăng ký trước calibration quality, không chọn corruption bằng test scores. Stereo và original mixture reference được giữ; không gọi processed MUSDB mixture là raw stem.

MUSDB18-HQ archive22.656664047GB, educational/noncommercial/per-track terms; metadata/source đã ở datasets.csv. Full SonicMasterDataset metadata cho505.595694715GB (1894parquet files, revision04cc0dd51ff748b41373308d9ee152796c840233), nên **không tải full release** trong core budget. Author dataset chỉ là optional external validation nếu được duyệt selective source-level subset và metadata audit; top-levelHFtrain không thay meta.split/source_id. Không lấy tùy tiện một shard rồi gọi là official full test.


## Config và execution lock

Giữ frozen inference theo published protocol, đối chiếu source defaults Euler/10 steps/guidance1 trước reproduction. Không tự cho rằng full-song script tương đương snippet protocol. Cache theo checkpoint/config/prompt/seed/hash; không chọn generation seed. HPO model seed203; confirm seeds203/1203/2203. Python, NumPy, torch, CUDA, dataloader workers, degradation RNG và bootstrap seeds đều xuất rõ.

Head init tại baseline output. Không target-based alignment/normalization lúc inference. Phase cancellation và padded tails phải kiểm tra bằng fixture trước audio thật. Log gate/correction statistics, residual bound saturation, features, timing/RTF và memory; không có knob ngoài resolved config.

32 fixed trials theo YAML, không pruning/replacement. Failed/OOM giữ registry và traceback. Không dùng test để sửa domain. Versioned campaign config/registry cho refiner.* phải được nối trước real run; không rewrite header hoặc lịch sử smoke hiện có. Hiện phase này chỉ có logging infrastructure, chưa có refiner runner.

## Metrics, controls và selection

Primary: mean source-paired mel-SSIM gain so với frozen baseline, đúng 128-bin mel implementation của paper đã pin. Secondary: per-attribute AAE, retained restoration benefit, MRSTFT, FAD-CLAP, Audiobox PQ, onset/stereo fidelity, no-op harm và runtime. Không trộn metric/scale; reference PQ không phải mathematical ceiling.

Controls: degraded input; frozen baseline; clean/no-op; VAE round-trip diagnostic; best scalar blend/global gain/EQ khi phù hợp; matched no-preservation head. No-prompt head là diagnostic khi budget cho phép, thiếu nó thì không claim causal prompt benefit. Specialist comparators chỉ dùng protocol giao nhau đã khóa.

Retained benefit = (E_input − E_ours)/(E_input − E_baseline). Denominator threshold phải khóa từ training scale trước validation; denominator nhỏ/âm ghi undefined hoặc baseline failure, không clamp thành success. Báo raw AAE theo từng attribute để tránh aggregate che giấu lỗi. Chọn winner trên validation dưới constraint ≥95% benefit; tie SSIM≤0.005 ưu tiên ít parameters rồi thấp RTF. Không chọn theo test hoặc lucky seed.

## Statistics và success criteria

Một source/song là cluster; giữ các variants, conditions, methods và seeds đi cùng nhau khi bootstrap. Dùng 10,000 resamples, seed3203, 95% CI. Wilcoxon hai phía + Holm alpha0.05 cho family3: ours−frozen, ours−scalar blend, ours−no-preservation. Báo paired mean/median và rank-biserial; all-zero test p=1, effect undefined để NA.

Success chính cần H1 đủ useful threshold/CI và restoration constraint. Muốn claim vượt simple tuning cần H2. CI chứa0 ⇒ không phân biệt được, không phải equivalence. Nếu chỉ tăng fidelity bằng cách bỏ restoration, reject method contribution. FAD-CI phải recompute distributional metric theo source-cluster resamples, không có per-clip FAD giả. Listening study cần thiết kế và nhóm duyệt riêng, không tự gán MOS.

## Test receipt, budget và amendments

Trước test, exclusive-create test_receipt.json trong run directory: git/config/data/evaluator/checkpoint hashes, seeds, final methods, comparison family và UTC. Commit lock. Chỉ một locked test batch cho mọi methods/replicates đã khóa. Không sửa config sau test reveal. Crash trước reveal được resume cùng receipt/hash, log parent run; không retry để chọn kết quả đẹp.

Budget 92 GPU-h ASSUMED, hard group cap100; xem HPARAM_PLAN. Chưa đo VRAM/RTF. Nếu calibration không fit16GB hoặc projection vượt budget, dừng và amend trước HPO. Download3.45GB weights + VAE + data cần nhóm duyệt; phase hiện tại không tải và không chạy model.

Mọi amendment ghi UTC, lý do, ai quyết định, scores đã xem và scope thay đổi. Trạng thái: paper đã chọn và đề tài đã đề xuất; chưa có kết quả nghiên cứu thực nghiệm, chờ nhóm duyệt.
