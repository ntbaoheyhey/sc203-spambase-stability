# SC203 — Bản tổng hợp xin TA duyệt paper và đề tài

**Cập nhật sau góp ý TA tối03/11/2026:** phần train/validation trên MUSDB trong bản này đã được rút khỏi phương án tiếp theo; MUSDB chỉ còn là ứng viên đánh giá bổ sung. Xem [dataset follow-up](DATASET_FOLLOWUP_20261103.md) trước khi gửi bản này hoặc chạy. Train dataset/subset và budget mới chưa chốt; không suy ra đã được duyệt chạy.

Ngày tổng hợp: **03/11/2026 (Asia/Ho_Chi_Minh)**. Trạng thái: đề xuất để duyệt, **chưa chạy baseline, training hoặc HPO thật**.

Nhóm hiểu yêu cầu là **chọn paper gốc đã xuất bản tại venue A/A*, có baseline mạnh và còn hạn chế có thể cải thiện**, sau đó mới xây dựng đề tài. Rank dưới đây là rank venue của paper gốc; không phải cam kết về venue nộp bài của nhóm.

## 1. Paper gốc và các link công khai

**SonicMaster: Towards Controllable All-in-One Music Restoration and Mastering** — Jan Melechovsky, Ambuj Mehrish, Abhinaba Roy, Dorien Herremans; **ICML 2026**. [VERIFIED] Proceedings xác nhận publication; CORE2023 và ICORE2026 ghi **ICML A***.

| Nội dung | Link / mục đích |
| --- | --- |
| Publication chính thức | [PMLR — SonicMaster](https://proceedings.mlr.press/v306/melechovsky26a.html) |
| PDF xuất bản | [Full paper](https://raw.githubusercontent.com/mlresearch/v306/main/assets/melechovsky26a/melechovsky26a.pdf) — Table 3, PDF p8; limitations Section 6 và Appendix A.10 |
| Preprint | [arXiv:2508.03448](https://arxiv.org/abs/2508.03448) |
| Rank của venue | [CORE2023 — ICML](https://portal.core.edu.au/conf-ranks/?search=ICML&by=all&source=CORE2023); [ICORE2026 — ICML](https://portal.core.edu.au/conf-ranks/?search=ICML&by=all&source=ICORE2026) |
| Code baseline | [AMAAI-Lab/SonicMaster](https://github.com/AMAAI-Lab/SonicMaster) |
| Checkpoint baseline | [amaai-lab/SonicMaster](https://huggingface.co/amaai-lab/SonicMaster), revision `93c7fa73c4dd446c9e656af34524b5f6a416afda` |
| Dataset tác giả | [SonicMasterDataset](https://huggingface.co/datasets/amaai-lab/SonicMasterDataset) — tham khảo protocol; không đề xuất tải toàn bộ |
| Dataset nhóm đề xuất dùng | [MUSDB18-HQ — Zenodo](https://zenodo.org/records/3338373) |
| Dependency cần xác minh thêm | [Stable Audio Open 1.0 VAE](https://huggingface.co/stabilityai/stable-audio-open-1.0) — README/LICENSE trả HTTP 401 ở lần truy cập; access/terms chưa được xác minh |

Các nguồn chính đã mở ngày **02/11/2026 UTC**; exact `accessed_utc`, HTTP status và hashes có trong [access receipts](sources/access.jsonl). [VERIFIED] nghĩa là đã kiểm chứng nguồn/metadata; [REPORTED] là số tác giả báo cáo; [ASSUMED] là thiết kế hoặc mục tiêu chưa được đo.

## 2. Vì sao baseline đủ tốt nhưng còn gap?

SonicMaster là baseline generative music restoration có text control, code và checkpoint public. Bài báo có objective evaluation và listening evaluation. Nhóm chọn vì giữ đúng domain music restoration và có hạn chế fidelity được bài báo thừa nhận; **chưa kết luận đây là global SOTA trên mọi task restoration**.

**[REPORTED] Table 3, PDF p8, snippet evaluation, cột “All”:**

| Metric | Degraded input | SonicMaster | Ý nghĩa |
| --- | ---: | ---: | --- |
| FAD-CLAP ↓ | 0.106 | 0.073 | Perceptual distribution distance giảm |
| SSIM trên 128-bin mel spectrogram ↑ | 0.777 | 0.609 | Fidelity theo metric này giảm |
| Audiobox Production Quality ↑ | 7.026 | 7.705 | Điểm production quality tăng |

Các số cùng protocol cho thấy **trade-off giữa restoration/perceptual quality và fidelity**. Section 6 và Appendix A.10 còn mô tả robotic vocals, muted instruments và hạn chế consistency. Đây là căn cứ tìm hướng cải thiện, chưa chứng minh mức gain mà nhóm có thể đạt.

SSIM có giá trị lý tưởng 1: khoảng cách lý thuyết `1 − 0.609 = 0.391` được suy ra từ số paper, **không phải phần cải thiện chắc chắn đạt được**. Reference PQ 7.886 trong bảng cũng không phải trần toán học. Baseline/gap trên dữ liệu MUSDB của nhóm phải được đo riêng sau duyệt; không lấy số headline của paper làm baseline score trên dataset khác.

## 3. Đề tài, input và output

**Đề tài đề xuất:** *Selective Residual Refinement for Content-Preserving Music Restoration with Frozen SonicMaster* — bổ sung module nhỏ để phục hồi nhạc mà hạn chế biến đổi nội dung không cần thiết.

**Câu hỏi:** Có thể giữ lại phần lớn hiệu quả restoration của SonicMaster, đồng thời cải thiện fidelity tốt hơn copy-input hoặc scalar blend đơn giản không?

| Thành phần | Input | Output |
| --- | --- | --- |
| Tạo dữ liệu có kiểm soát | Clean stereo music mixture từ MUSDB18-HQ; recipe EQ/compression và seed cố định | Degraded snippet `x`, clean reference `r`, prompt `p`, song ID và degradation metadata |
| Baseline frozen | `x` + text prompt `p` | Restored stereo waveform `y = SonicMaster(x, p)` |
| Module nhóm đề xuất [ASSUMED] | `x`, `y`, features của residual `y−x` và frozen prompt embedding | Bounded residual correction có gate, tạo restored waveform cuối `z` |
| Training module | Các input trên + clean reference `r` để tính loss | Checkpoint của head nhỏ, mục tiêu ≤2M trainable parameters |
| Evaluation | `x`, `y`, `z`, reference `r`, song ID | Per-item/per-song metrics, paired differences, CI, runtime và intermediate gate statistics |

**Khi inference, hệ thống chỉ cần degraded audio và prompt; không nhận clean reference.** Clean reference chỉ phục vụ training/evaluation. Đầu ra là bản nhạc stereo đã restoration, không phải các stems vocals/drums/bass.

Backbone SonicMaster được freeze và cache output; chỉ train head. Design cụ thể là prompt-conditioned residual correction trên multi-resolution STFT, init tại output baseline, có preservation loss và clean/no-op controls. **Head/runner chưa được triển khai.**

Đóng góp dự kiến: (1) phân tích restoration–preservation trade-off của baseline trên protocol kiểm soát theo song; (2) kiểm tra module refinement có chọn lọc cùng hyperparameter importance và ablation. Novelty/hiệu quả còn là giả thuyết; không tuyên bố residual learning, conditioning hoặc preservation là ý tưởng hoàn toàn mới.

## 4. Dữ liệu và ngân sách xin duyệt

- **Core data:** MUSDB18-HQ, khoảng **22.66 GB**, 150 songs. Dùng 86 adaptation-train / 14 validation theo danh sách validation của musdb package / 50 official test. Mọi crops và degradation variants của cùng bài thuộc cùng split.
- **Scope:** tối đa bốn đoạn 30 giây không chồng lấn mỗi bài; trước hết EQ và compression/dynamics, kèm clean/no-op. Dùng music mixtures cho restoration. Đây là **extension/OOD protocol**, không phải reproduction headline trên SonicMasterDataset.
- **Quyền sử dụng:** MUSDB18-HQ có educational/noncommercial và per-track terms. Phải audit song identity và công khai phần chưa biết về pretraining overlap trước chạy thật.
- **Checkpoint:** SonicMaster khoảng **3.45 GB**, model card Apache-2.0. VAE có terms/access riêng chưa xác minh; không suy rộng license của SonicMaster sang VAE.
- **Author dataset:** metadata tổng khoảng **505.60 GB**; không nằm trong core download plan. Dung lượng VAE và cache phát sinh còn phải tính riêng.
- **Compute [ASSUMED]:** một GPU 16 GB; **92 GPU-giờ**, gồm baseline/cache/calibration 30, HPO 24, ablation/seeds 18, final evaluation 8, reserve 12. VRAM và runtime chưa đo; cap tổng dự kiến 100 GPU-giờ. Sau duyệt phải calibration trên train/validation trước khi chạy quy mô lớn.

## 5. Đầu ra và tiêu chí đánh giá dự kiến

**Các ngưỡng sau là [ASSUMED] mục tiêu đăng ký trước, không phải kết quả:**

1. Primary: tăng song-aggregated mel-SSIM **≥0.03** so với frozen baseline, lower 95% CI > 0, đồng thời giữ **≥95% attribute restoration benefit** của baseline.
2. So với scalar blend đã chọn trên validation dưới cùng constraint, mục tiêu tăng SSIM **≥0.02**. Nếu chỉ tăng fidelity bằng cách bỏ restoration hoặc không hơn control đơn giản, chưa đủ bằng chứng cho method contribution.
3. Secondary: per-attribute errors, FAD-CLAP, production quality, MRSTFT, no-op harm, stereo/onset measures và runtime. Retained benefit tính từ mức giảm attribute error so với degraded input; mẫu số quá nhỏ hoặc âm phải báo riêng.
4. Hyperparameter importance: **32 fixed trials**, fANOVA + PED-ANOVA, bootstrap uncertainty, interactions và stability giữa ít nhất hai degradation groups; ablation cấu hình quan trọng với **≥3 seeds**. Với 32 trials/10 biến, đây là exploratory screening; surrogate yếu thì báo inconclusive.
5. Thống kê paired theo **song**, cluster bootstrap CI 95%, Wilcoxon + Holm cho họ so sánh đã khai báo. Chọn cấu hình bằng validation; test một locked batch sau receipt. CI chứa 0 thì kết luận chưa phân biệt được.

Sản phẩm dự kiến gồm code/checkpoint head, config và manifests tái lập; bảng baseline–ours cùng CI; audio trước/sau để kiểm tra; importance plots, interaction heatmap, learning curves, ablation/failure analysis; run registry cho cả run thành công và thất bại. Mọi số thực nghiệm trong report phải truy về log bằng recall.

## 6. Những gì đã có để TA kiểm tra

| Hồ sơ | Link |
| --- | --- |
| So sánh và lý do chọn paper | [PAPER_SELECTION.md](PAPER_SELECTION.md) |
| Đề tài và controls chi tiết | [TOPIC_PROPOSAL.md](TOPIC_PROPOSAL.md) |
| Hyperparameter importance + budget | [HPARAM_PLAN.md](HPARAM_PLAN.md); [search space](../../configs/v4_search_space.yaml) |
| Giả thuyết/split/seed/test lock | [PREREGISTRATION_v4.md](PREREGISTRATION_v4.md) |
| Logging và recall | [LOGGING.md](LOGGING.md) |
| Prompt Codex deep search dùng lại | [CODEX_DEEP_SEARCH_PROMPT.md](CODEX_DEEP_SEARCH_PROMPT.md) |
| Literature và score sources | [bibliography.csv](bibliography.csv); [sota_table.csv](sota_table.csv) |
| Trạng thái và lịch sử lệnh lỗi | [HANDOFF.md](HANDOFF.md); [command_errors.jsonl](session/command_errors.jsonl) |
| Hồ sơ thay đổi trước | [PR #3](https://github.com/ntbaoheyhey/sc203-spambase-stability/pull/3), từ `research-v4-rescope` vào `orchestrator-sc203`; GitHub hiện ghi MERGED lúc 10:40:20 ngày 03/11/2026 (UTC+7), không còn draft |
| Bản xin duyệt hiện hành | [TA_APPROVAL_BRIEF.md trên research-v4-rescope](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v4-rescope/docs/v4/TA_APPROVAL_BRIEF.md) — tài liệu bổ sung sau PR #3 |

**[VERIFIED] Đã có:** 47 references verified; 118 score rows đã xác minh nguồn/vị trí, tất cả vẫn là REPORTED; 2 candidates unverified bị loại. Hạ tầng logging có **41 pytest tests pass, exit 0, 7.06 giây**, cùng smoke thành công/thất bại có chủ ý trên fixture CPU. [Test receipt](session/test_receipt.json). Đây là kiểm tra hạ tầng, không phải kết quả model.

**Chưa có:** model run, local baseline score, measured improvement, trained refiner, HPO/importance kết quả thật hoặc GPU profiling. Không tải dataset/checkpoint. Repo là private: nếu TA chưa có quyền đọc, gửi nội dung bản này hoặc file Markdown đính kèm; các link paper/rank/model/data ở mục 1 là nguồn công khai. Không cần đổi quyền repo để xin duyệt.

## 7. Các quyết định xin TA duyệt

1. **Paper gốc:** SonicMaster, ICML 2026 (A*), có phù hợp yêu cầu môn học không?
2. **Đề tài:** frozen backbone + selective residual refinement, với fidelity gain dưới constraint restoration và controls nêu trên, có đủ scope nghiên cứu không?
3. **Protocol:** chấp nhận MUSDB18-HQ mixtures làm extension/OOD evaluation, hay yêu cầu ưu tiên reproduction trên dataset tác giả?
4. **Tiêu chí:** primary metric, ngưỡng useful gain, hyperparameter importance và cách kiểm định đã hợp lý chưa?
5. **Nguồn lực:** duyệt tải 22.66 GB dataset + 3.45 GB checkpoint + VAE/cache sau khi xác minh terms; duyệt tối đa 100 GPU-giờ, kế hoạch hiện tại 92 GPU-giờ?

Sau khi được duyệt, bước đầu là xác minh dependency/license, khóa dataset/config/metric, rồi đo feasibility và baseline gap trên train/validation. Nếu không đạt VRAM, budget hoặc gap hữu ích, nhóm sẽ đề xuất amendment trước HPO/test.

**Phase v4-A/B/C/D xong; chờ nhóm chọn hướng và duyệt ngân sách trước khi chạy baseline.**
