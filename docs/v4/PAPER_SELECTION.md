# Chọn paper gốc trước, rồi chọn đề tài — bản sửa đúng ý TA

**Chọn: SonicMaster: Towards Controllable All-in-One Music Restoration and Mastering (ICML 2026).** Đây là paper gốc A*, không phải venue nhóm dự định nộp. Tác giả theo proceedings: Jan Melechovsky, Ambuj Mehrish, Abhinaba Roy, Dorien Herremans. [PMLR chính thức](https://proceedings.mlr.press/v306/melechovsky26a.html), [bản PDF xuất bản](https://raw.githubusercontent.com/mlresearch/v306/main/assets/melechovsky26a/melechovsky26a.pdf), [arXiv 2508.03448](https://arxiv.org/abs/2508.03448). PMLR xác nhận ICML 2026; [CORE2023](https://portal.core.edu.au/conf-ranks/?search=ICML&by=all&source=CORE2023) và [ICORE2026](https://portal.core.edu.au/conf-ranks/?search=ICML&by=all&source=ICORE2026) đều ghi ICML A*. Access UTC và hash lưu trong `sources/access.jsonl`.

## Vì sao chọn, và vì sao không chỉ nhìn rank

| Candidate paper | Publication/rank đã xác minh | Baseline và headroom | Quyết định |
|---|---|---|---|
| SonicMaster | ICML 2026 / A* | Public model all-in-one music restoration; mạnh trên restoration/perceptual measures, nhưng fidelity và artifacts chưa giải quyết hết | **Chọn**, có gate VRAM/download |
| BEATs | ICML 2023 / A*; PMLR v202, pp5178–5193 | Strong audio representation, paper báo ESC-50 98.1% (abstract; downstream protocol trong paper); chỉ còn 1.9 percentage points tới 100%, chưa tính label ambiguity | Backup nếu chuyển sang recognition; clean benchmark gần saturation, corruption gap chưa đo |
| Soft Mixture of Adapters for AST | INTERSPEECH 2024 / A | Table 1 PDF p3: S-MoA bottleneck/Pfeiffer ESC-50 89.08%, US8K 84.88%; 535K trainable params, backbone 85.5M | Rẻ và phù hợp importance; paper không đủ chứng minh baseline gần global SOTA ngoài matched PEFT regime |
| FRITO | ICME 2023 / A, accepted comment trên arXiv 2307.09723 | Frequency-regularized Transformer cho OOD sound classification | Related-work/backup; exact checkpoint–score mapping chưa kiểm chứng đầy đủ, đổi task xa restoration |

[VERIFIED] BEATs publication: https://proceedings.mlr.press/v202/chen23ag.html. Soft-MoA publication: https://www.isca-archive.org/interspeech_2024/cappellazzo24_interspeech.html. INTERSPEECH A được xác minh ở CORE2023/ICORE2026. Không suy ra rằng tất cả paper ở A* đều có baseline phù hợp ngân sách. Không xếp BEATs/Soft-MoA và SonicMaster trong cùng một metric column.

[ASSUMED judgment] SonicMaster phù hợp nhất vì giữ domain music restoration, có accepted A* paper thật, code/model/data metadata public, và có failure mode được chính bài thừa nhận. Không gọi nó là global SOTA 2026 cho mọi loại restoration: paper không bao phủ đầy đủ mọi contemporary specialist. Apollo, RESTORE và các phương pháp chuyên biệt vẫn cần comparator trên task giao nhau nếu có artifact/evaluation tương thích.

## Baseline đủ tốt, nhưng không hoàn hảo

**Tất cả số dưới đây là [REPORTED], từ Table 3, PDF xuất bản p8; chưa chạy lại.** Cùng protocol snippet evaluation, cột All:

| Metric | Degraded input | SonicMaster | Cách hiểu |
|---|---:|---:|---|
| FAD-CLAP ↓ | 0.106 | 0.073 | Distributional perceptual distance cải thiện; không là metric từng clip |
| SSIM trên 128-bin mel spectrogram ↑ | 0.777 | 0.609 | Fidelity giảm trong khi restoration/perception tăng; không tự suy ra người nghe thích input hơn |
| Audiobox Production Quality ↑ | 7.026 | 7.705 | Gần reference PQ 7.886 trong cùng bảng; reference không phải mathematical upper bound |

Cùng bảng, single-degradation: SonicMaster SSIM **0.624** so với input **0.838**, PQ **7.743** so với **7.321**, FAD **0.069** so với **0.061**. Vì vậy baseline mạnh không đồng nghĩa thắng mọi metric/mọi subset. Table 1 (PDF p7) cho EQ boom AAE input **0.3601** → model **0.0834**; đây là cải thiện rõ nhưng error chưa về 0. Không cộng hay lấy trung bình các metric khác đơn vị.

Gap có ba tầng cần phân biệt:

1. **[VERIFIED mathematical definition]** SSIM(reference,reference)=1 và attribute absolute error=0 là điểm hoàn hảo theo metric. Gap SSIM All của số paper là 1−0.609=0.391 [DERIVED from REPORTED], nhưng không phải 0.391 chắc chắn cải thiện được.
2. **[REPORTED failure]** Section 6 p8 và Appendix A.10 pp21–22 nêu lossy latent representation có thể gây robotic vocals/muted instruments, và chaining có thể làm volume thiếu nhất quán. Đây là bằng chứng failure mode; chưa có tần suất artifacts định lượng đủ để coi là measured hallucination rate.
3. **[ASSUMED feasible headroom]** Kiểm tra trên validation liệu có thể lấy lại ≥0.03 SSIM mà không mất hơn 5% lợi ích attribute restoration. Đây là mục tiêu cải thiện nhỏ, có ràng buộc, phải được chứng minh bằng pilot sau duyệt. Không coi metric maximum là oracle đạt được bởi module nhỏ.

## Artifact và compute gate

Baseline weights: `amaai-lab/SonicMaster`, revision **93c7fa73c4dd446c9e656af34524b5f6a416afda**, `model.safetensors`, **3,452,039,648 bytes**, SHA256 `d6af20753f79824321b62a797780ff04ff277590804793f56bd83a2f3b7a5ed4`. HF metadata ghi **862,987,328 F32 parameters**, card Apache-2.0. Không tải weights, optimizer hoặc dataset. Code: https://github.com/AMAAI-Lab/SonicMaster .

Upstream inference dùng thêm `stabilityai/stable-audio-open-1.0` VAE: license/access/size của dependency phải kiểm tra riêng trước tải, không suy ra Apache-2.0 của SonicMaster áp dụng cho VAE. Script upstream có paths hardcode và `load_state_dict(strict=False)`; reproduction wrapper phải xuất resolved config, ghi missing/unexpected keys và từ chối mismatch không giải thích. Không chạy nguyên script rồi coi là tái lập đúng.

[REPORTED] Paper train 40 epochs trên 5 L40S, batch tổng 80. **Không tái train backbone** trong ngân sách nhóm. Đề tài dùng frozen backbone, cache outputs, train head nhỏ. 16GB fit và GPU-hours **chưa đo**; gate đầu tiên sau duyệt là batch-1 inference/VRAM/RTF trên validation. Checkpoint vượt 2GB nên tuyệt đối chưa tải trong phase này. Nếu không thể vừa VRAM/budget, paper này không đạt feasibility thực nghiệm của nhóm; chuyển backup bằng amendment, không cố khẳng định khả thi.

## Dataset feasibility và protocol được chọn

Core evaluation dùng **MUSDB18-HQ mixtures** làm clean reference cho music restoration (không tách stems): 100 official train songs, trong đó 14-song validation list của musdb package để lại86 adaptation-train; official test50songs. Mỗi song chọn bốn non-overlapping30-s windows theo policy cố định trước score, hoặc ít hơn nếu không đủ duration; không pad để tăng n. Group theo canonical track/song ID; mọi crops/degradations cùng song giữ cùng split.

Đây là **protocol mở rộng/OOD so với SonicMasterDataset**, không reproduction headline0.609/0.073 của paper. Phải đo frozen baseline trên cùng MUSDB protocol trước khi claim gap/improvement. Jamendo training declarations giảm sự trùng nguồn hiển nhiên nhưng không chứng minh VAE/backbone pretraining không overlap; audit identities và disclose uncertainty.

Training/validation core có EQ và compression theo recipe/parameter definitions của SonicMasterTable 6, với phiên bản code/params/seeds được khóa; thêm clean/no-op controls. Miền severity và split recipe phải đăng ký trước calibration quality, không chọn corruption bằng test scores. Stereo và original mixture reference được giữ; không gọi processed MUSDB mixture là raw stem.

MUSDB18-HQ archive22.656664047GB, educational/noncommercial/per-track terms; metadata/source đã ở datasets.csv. Full SonicMasterDataset metadata cho505.595694715GB (1894parquet files, revision04cc0dd51ff748b41373308d9ee152796c840233), nên **không tải full release** trong core budget. Author dataset chỉ là optional external validation nếu được duyệt selective source-level subset và metadata audit; top-levelHFtrain không thay meta.split/source_id. Không lấy tùy tiện một shard rồi gọi là official full test.


## Đề tài được chọn từ paper

**Selective Residual Refinement for Content-Preserving Music Restoration with Frozen SonicMaster** — cải thiện bảo toàn nội dung khi phục hồi nhạc bằng module residual nhỏ có conditioning theo yêu cầu chỉnh sửa. Chi tiết giả thuyết, method, controls, metric và budget ở `TOPIC_PROPOSAL.md`. Đây là đề xuất nghiên cứu, chưa phải phát hiện hay kết quả. Bản H2/Sony BS-RoFormer cũ được thay thế vì không đáp ứng đúng yêu cầu **anchor paper A/A*** của TA.
