> **Cập nhật 03/11/2026:** TA/nhóm đã đồng ý đề tài và chọn official SonicMasterDataset, GPU Kaggle T4 ×2. Nội dung MUSDB/chờ duyệt/ngân sách dưới đây là lịch sử, không dùng để chạy. Protocol và code hiện hành: [Kaggle runbook](../kaggle/README.md), [amendment](../kaggle/AMENDMENT.md).

# Đề tài từ SonicMaster (ICML 2026, A*)

**Tên đề xuất:** Selective Residual Refinement for Content-Preserving Music Restoration with Frozen SonicMaster.

**Câu hỏi nghiên cứu:** Một module nhỏ học từ input và output của SonicMaster có giảm những biến đổi không cần thiết của nhạc, trong khi giữ phần lớn hiệu quả restoration theo prompt, tốt hơn copy-input/global blend/post-filter đơn giản không?

## Nền tảng và đóng góp dự kiến

[VERIFIED source] Paper gốc, rank và baseline mapping ở `PAPER_SELECTION.md`. [REPORTED] Table 3 p8 có perceptual–fidelity trade-off: All-snippet PQ 7.705 nhưng mel-SSIM 0.609; input tương ứng 7.026 và 0.777. Section 6/Appendix A.10 thừa nhận artifacts từ audio latent space. Điều này tạo lý do nghiên cứu **preservation dưới ràng buộc restoration**, không phải lý do tối đa SSIM đơn thuần.

Hai câu đóng góp [ASSUMED hypothesis]: (1) Đo trade-off restoration–preservation của một baseline A* public trên các mức degradation, dùng grouping theo bài và lưu mọi intermediate để recall. (2) Học một prompt-conditioned residual refinement module trên đầu SonicMaster freeze và kiểm tra liệu nó cải thiện Pareto frontier so với các controls đơn giản, kèm fANOVA/PED-ANOVA và ablation nhiều seed.

Không gọi “giảm hallucination” nếu chưa có annotation về thay đổi nội dung. Không gọi “safe/guaranteed” vì module không có bảo đảm lý thuyết. Không coi LoRA/FiLM/residual learning là kỹ thuật mới. Novelty dự kiến nằm ở formulation có ràng buộc, refinement có chọn lọc và bằng chứng trên benchmark cụ thể; còn phải đối chiếu đầy đủ prior art khi viết paper.

## Method có thể triển khai

Cho degraded waveform `x`, prompt `p` và output baseline frozen `y=F(x,p)`. Trên multi-resolution STFT, head nhỏ nhận features của `x`, `y`, residual `y−x`, feature về phase coherence và embedding prompt đã freeze. Nó dự đoán bounded residual correction cùng một gate theo time–frequency; output cuối qua iSTFT consistency projection. Init sao cho output đúng `y`, giúp so sánh fair với backbone. Giới hạn head **≤2M trainable parameters** [ASSUMED engineering target].

Không backprop qua SonicMaster. Cache baseline output cùng checkpoint/config/prompt/seed hashes một lần; giữ prompt và inference settings giống nhau cho mọi head. Dùng loss gồm MRSTFT fidelity, degradation-specific attribute loss và identity preservation trên clean/no-op controls. Temporal smoothing/stereo consistency ngăn gate dao động và phá stereo. Coefficients, FFT/hop, feature normalization và clipping bounds phải được resolve/log; chưa triển khai head trong phase này.

Phase alignment là rủi ro thật: trộn waveform/complex-STFT của hai tín hiệu lệch phase có thể gây cancellation. Không dùng target để alignment ở inference; dùng chính sách latency cố định đã kiểm tra trên fixture, hoặc bỏ design blend nếu validation chỉ ra lỗi. Learned refiner phải được so với simple residual blend để chứng minh lợi ích vượt tuning alpha.

## Scope và data

Core scope là **30-s snippets**, trước hết EQ và dynamics với mild/moderate severities; mở compound degradations trên official evaluation subsets để kiểm tra transfer. Reverb, stereo synthesis và long-form chỉ exploratory/extension nếu budget cho phép. Không claim giải quyết toàn bộ 19 functions, raw-stem MSR hoặc source separation.

Core evaluation dùng **MUSDB18-HQ mixtures** làm clean reference cho music restoration (không tách stems): 100 official train songs, trong đó 14-song validation list của musdb package để lại86 adaptation-train; official test50songs. Mỗi song chọn bốn non-overlapping30-s windows theo policy cố định trước score, hoặc ít hơn nếu không đủ duration; không pad để tăng n. Group theo canonical track/song ID; mọi crops/degradations cùng song giữ cùng split.

Đây là **protocol mở rộng/OOD so với SonicMasterDataset**, không reproduction headline0.609/0.073 của paper. Phải đo frozen baseline trên cùng MUSDB protocol trước khi claim gap/improvement. Jamendo training declarations giảm sự trùng nguồn hiển nhiên nhưng không chứng minh VAE/backbone pretraining không overlap; audit identities và disclose uncertainty.

Training/validation core có EQ và compression theo recipe/parameter definitions của SonicMasterTable 6, với phiên bản code/params/seeds được khóa; thêm clean/no-op controls. Miền severity và split recipe phải đăng ký trước calibration quality, không chọn corruption bằng test scores. Stereo và original mixture reference được giữ; không gọi processed MUSDB mixture là raw stem.

MUSDB18-HQ archive22.656664047GB, educational/noncommercial/per-track terms; metadata/source đã ở datasets.csv. Full SonicMasterDataset metadata cho505.595694715GB (1894parquet files, revision04cc0dd51ff748b41373308d9ee152796c840233), nên **không tải full release** trong core budget. Author dataset chỉ là optional external validation nếu được duyệt selective source-level subset và metadata audit; top-levelHFtrain không thay meta.split/source_id. Không lấy tùy tiện một shard rồi gọi là official full test.


## Controls bắt buộc

- Original degraded input và clean/no-op input: phát hiện copy-input shortcut và over-processing.
- Frozen SonicMaster public checkpoint, đúng solver/steps/prompt/seed; clean VAE round-trip diagnostic tách bottleneck, không gọi là perfect oracle.
- Global scalar residual blend chọn trên validation; gain normalization/EQ correction đơn giản khi áp dụng được.
- Head cùng capacity nhưng không prompt; head không preservation loss; cùng update budget/seed/data.
- Apollo/RESTORE hoặc specialist tương ứng trên subset có protocol/data/checkpoint phù hợp; không so score khác dataset trực tiếp.

[VERIFIED related work] `restore26` (arXiv 2609.28683) đã tách restored/generated content thành stems để điều khiển mức intervention; `flowsnic` (2607.17526) đã nghiên cứu structural preservation trong text-guided editing bằng inversion/attention reuse và solver. Hai công trình này không được tự gán A/A* nếu chưa xác minh publication. Chúng ngăn claim quá rộng “lần đầu preservation/steerability”. SonicMaster Appendix A.9 đã ablate solver/steps/text/conditioning; chỉ sweep các knobs đó không đủ làm method contribution.

## Primary claim và ngưỡng trước thí nghiệm

Không tối đa SSIM rồi chấp nhận bỏ restoration. Primary là **paired gain của song-aggregated mel-SSIM so với frozen SonicMaster**, với constraint giữ ≥95% attribute-error reduction của baseline trên EQ/dynamics. So với best scalar-blend control trên cùng constraint, cần SSIM gain ≥0.02 để có evidence module học vượt tuning đơn giản. Ngưỡng useful vs original baseline **≥0.03 SSIM**, lower 95% CI>0 [ASSUMED preregistered targets].

Với attribute a, define `E_input,a`, `E_base,a`, `E_ours,a`; retained benefit `(E_input,a−E_ours,a)/(E_input,a−E_base,a)`. Chỉ diễn giải ratio khi denominator vượt epsilon đã khóa trên validation; denominator≤0 báo baseline failure, không clamp thành thành công. Báo raw errors theo từng attribute và aggregate standardized theo scale train đã khóa. Không trộn AAE của EQ với proxy reverb khác đơn vị.

Secondary: FAD-CLAP distributional, PQ, MRSTFT, onset/stereo measures, harmful-change rate trên no-op, và RTF. FAD không bootstrap từng clip như metric độc lập; cần recompute FAD trên song-cluster resamples nếu báo CI. Listening subset làm blinded paired preference nếu nhóm có thời gian/approval, không thay bằng self-rated MOS.

Song-cluster bootstrap 95%, fixed three training seeds. Wilcoxon + Holm cho ba comparisons: refiner–frozen, refiner–best scalar blend, refiner–no-preservation control. CI chứa 0 ⇒ không phân biệt được. Improvement không đạt restoration constraint ⇒ không chấp nhận claim chính.

## Feasibility, importance và quyết định

Budget dự kiến **92 GPU-h** [ASSUMED]: baseline/cache/calibration 30; 32 head trials×0.75h=24; 3 configs×3 seeds×2h=18; final locked evaluation 8; reserve 12. Không rerun expensive backbone cho từng HPO trial. CPU metric/storage time báo riêng; projected cache cost phải tính theo tổng audio duration×measured RTF trước chạy lớn. Nếu vượt 16GB/100h, dừng và amend; không tự giảm scope sau xem test.

Importance nghiên cứu head width/depth, LR, STFT loss weight, attribute/preservation weights, residual bound, gate smoothing và prompt conditioning. fANOVA + PED-ANOVA, bootstrap theo trial, main/pairwise effects và stability giữa ≥2 degradation groups. N=32 là exploratory screening; nếu surrogate yếu/interval rộng thì báo inconclusive. Không nhầm inference knobs đã có ablation trong paper với một method mới.

**Quyết định:** chọn paper SonicMaster và đề tài này để nhóm duyệt. Chưa hứa hiệu quả, novelty tuyệt đối hoặc fit VRAM; checkpoint 3.45GB vượt giới hạn tải của phase hiện tại và VAE có terms riêng. Đây là proposal có success/failure criteria rõ, không phải kết quả. Kế hoạch H2 cũ không còn là default.
