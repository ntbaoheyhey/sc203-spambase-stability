> **Cập nhật 03/11/2026:** TA/nhóm đã đồng ý đề tài và chọn official SonicMasterDataset, GPU Kaggle T4 ×2. Nội dung MUSDB/chờ duyệt/ngân sách dưới đây là lịch sử, không dùng để chạy. Protocol và code hiện hành: [Kaggle runbook](../kaggle/README.md), [amendment](../kaggle/AMENDMENT.md).

# Quyết định hiện hành: paper SonicMaster → đề tài residual refinement

Bản này thay thế quyết định H2/target ICME trước khi người dùng làm rõ yêu cầu TA. **Rank A/A* áp dụng cho paper gốc đã xuất bản.** Paper được chọn là **SonicMaster: Towards Controllable All-in-One Music Restoration and Mastering**, Jan Melechovsky, Ambuj Mehrish, Abhinaba Roy, Dorien Herremans, **ICML 2026 (A*)**. Publication: https://proceedings.mlr.press/v306/melechovsky26a.html ; rank: https://portal.core.edu.au/conf-ranks/?search=ICML&by=all&source=CORE2023 . Cả proceedings và portal đã mở; receipts trong sources/access.jsonl.

Đề tài: **Selective Residual Refinement for Content-Preserving Music Restoration with Frozen SonicMaster**. Hai contributions dự kiến [ASSUMED]: đo restoration–preservation trade-off bằng protocol theo song và logs recall được; học một prompt-conditioned residual head nhỏ để cải thiện Pareto frontier so với frozen baseline và các controls đơn giản, rồi phân tích hyperparameter importance/stability. Chưa claim improvement hoặc novelty đã chứng minh.

Baseline exact: HF amaai-lab/SonicMaster, revision 93c7fa73c4dd446c9e656af34524b5f6a416afda, model.safetensors 3,452,039,648 bytes, Apache-2.0 theo card; SHA256 trong PAPER_SELECTION.md. VAE stable-audio-open-1.0 là dependency có terms riêng cần audit. Không dùng optimizer.bin, không train lại backbone. Public code đã đọc, chưa chạy.

[REPORTED] Table 3, published PDF p8, All snippet: SonicMaster FAD-CLAP 0.073, mel-SSIM 0.609, PQ 7.705; degraded input 0.106/0.777/7.026. Reference PQ 7.886 không phải metric maximum. SSIM maximum 1 cho theoretical gap 0.391, không phải achievable gain. Section 6/A.10 thừa nhận artifacts từ lossy latent representation. Đây là baseline mạnh trong task matching paper nhưng không chứng minh global SOTA trên mọi restoration task; contemporary specialists phải được đối chiếu khi protocol phù hợp.

[ASSUMED] Useful target: +0.03 song-aggregated mel-SSIM so với reproduced baseline, giữ ≥95% attribute restoration benefit; phải hơn best validation-tuned scalar blend ≥0.02 SSIM dưới cùng constraint. Nếu chỉ tăng fidelity nhờ copy input/làm ít restoration hơn thì reject contribution. Topic tập trung snippets/EQ+dynamics; long-form, reverb và raw-stem MSR không là claim chính.

PAPER_SELECTION.md so ba finalists đã đọc: SonicMaster phù hợp restoration nhất; BEATs ICML2023 A* là strong recognition baseline nhưng ESC-50 98.1% gần saturation và khác task; Soft-MoA INTERSPEECH2024 A dễ làm/importance tốt nhưng không đủ chứng cứ global near-SOTA ngoài matched PEFT regime. FRITO là related-work/backup OOD audio, không anchor chính.

Core budget [ASSUMED] **92 GPU-h**: backbone/cache/calibration 30, HPO 24, ablation/seeds 18, locked final evaluation 8, reserve 12. Chưa đo VRAM/RTF. Checkpoint vượt 2GB nên chưa tải; chỉ sau nhóm duyệt download và calibration trên GPU16GB mới quyết định triển khai. Head ≤2M trainable parameters, outputs cache để không lặp backbone cho từng trial.

Rủi ro lớn nhất: phase artifacts làm fusion kém; learned head không hơn scalar blend; public checkpoint/protocol không tái lập được; budget/VRAM chưa đủ. Giảm bằng strict checkpoint load audit, source-ID split, controlled simple baselines, refiner init tại baseline output, song-paired statistics và clear stop criteria. RESTORE/FlowSonic là prior art chống claim quá rộng về steerability/preservation. Không gán A/A* cho preprint chưa có publication evidence.

Core data là MUSDB18-HQ mixtures với86train/14validation/50test songs; đây là protocol mở rộng, không reproduction headline của SonicMasterDataset. Full author release505.6GB nên không tải toàn bộ; data budget core22.66GB. Baseline/gap tại domain này chưa đo, là gate bắt buộc sau duyệt.

Không chọn venue nộp bài cho nhóm ở bước này. Việc dùng một anchor ICML A* không hứa rằng đề tài mới sẽ được nhận ở A*. Các kế hoạch H2 cũ ở superseded/ chỉ để giữ lịch sử; current plan nằm trong TOPIC_PROPOSAL.md, HPARAM_PLAN.md, PREREGISTRATION_v4.md và configs/v4_search_space.yaml.

**Đã chọn paper và đề xuất đề tài; chờ nhóm duyệt hướng, download và compute trước baseline thật.**
