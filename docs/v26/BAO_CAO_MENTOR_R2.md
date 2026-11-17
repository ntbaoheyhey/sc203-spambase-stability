---
title: "SonicMaster — kiểm toán và sửa pipeline suy luận"
subtitle: "R2 đang soạn · K1+ inference đủ 64 nguồn · V0 diagnostic đang chấm"
date: "18/11/2026 · giờ Việt Nam"
lang: vi
fontsize: 11pt
geometry: margin=19mm
mainfont: Arial
sansfont: Arial
monofont: Menlo
colorlinks: true
---

# 1. Kết quả đã có và câu hỏi đang kiểm

Hướng nghiên cứu hiện tại là tìm sai khác giữa pipeline suy luận chính thức và điều kiện huấn luyện, sửa bằng mã suy luận mà không huấn luyện lại, rồi kiểm tra bằng phép so ghép cặp trên TRAIN. Theo thông tin người dùng cung cấp từ buổi gặp 16/11, mentor đề nghị tiếp tục SkipChunk và mở rộng các kiểm tra cùng kiểu. Theo yêu cầu v27, R2 được cập nhật sau mỗi verdict và không còn hạn giao cố định; ngày họp tiếp theo chưa được xác nhận.

**Đã kiểm:** pipeline chính thức tiếp tục chia chunk khi chunk đầu đã phủ đủ clip 30 s. Chunk thứ hai chỉ có 10 s dữ liệu thật và 20 s zero padding. Trong phép thử TRAIN 12 nguồn trước đây, chênh lệch official loop trừ single pass ở vùng đuôi là PQ−0,2931, CI95[−0,4689;−0,1402], và ViSQOL−0,1660, CI95[−0,2269;−0,1127]. Đây là kết quả kế thừa, không phải replication v26 và không phải cải thiện mới trên baseline nghiên cứu vốn đã dùng single pass. [Bằng chứng K1](../v25/K1_SKIPCHUNK.md).

**Đã kiểm mới:** pilot K1+ trên 16 nguồn mới lặp lại lợi ích ở đuôi và qua gate tiếp tục lên 64 nguồn; chưa là WIN xác nhận. Inference của toàn bộ 64 nguồn đã hoàn tất và kiểm hash; scoring ở scale chưa đủ. K4 hoàn tất phép đo khám phá archived TRAIN16. Long-proxy đã chấm xong trong phạm vi chẩn đoán hình học. **Đang kiểm:** chất lượng ở scale, pooled audio reference và clamp/decode/timestep. V0 đã hoàn tất inference diagnostic trên 8 nguồn TRAIN vocal để kiểm đề nghị tách giọng hát của thầy Triết; chưa có verdict chất lượng. Các mục chưa có metric giữ trạng thái chưa kết luận.

# 2. SkipChunk ở quy mô lớn và long-form

Cohort mới được tuyển từ official TRAIN cùng revision ghim. Pool 200 cũ không còn đủ nguồn mới có nhãn cân bằng; người dùng đã duyệt bổ sung sampling frame 512 nguồn, chọn bằng SHA256 với seed 20261117. Nhãn vocal/no-vocal dùng quy tắc T6 cố định trên Kaggle trước khi khóa cohort và trước metric phục hồi. K1+ và pooled-reference dùng nguồn riêng. Batch2 đã có510 nhãn T6; K5 khóa64 nguồn mới32/32 vocal/no-vocal, pilot16 cân bằng8/8; không chọn bằng metric phục hồi. [Phương án đã duyệt](prereg/TRAIN_POOL_EXTENSION.md).

Replication so single pass, official loop, ghép lại cùng chunks theo input start thật và chunk thứ hai riêng. Vùng đích là 20 s đến hết common support. Báo raw và lag-aligned song song, runtime và tất cả whole-clip non-inferiority gates. **Inference đủ 64 nguồn; kết quả chất lượng ở scale chưa có.** Receipt [K1+ inference64](../../outputs/v28/provenance/k1plus_inference64_complete.json) ghim bốn kết quả inference đã kiểm SHA256, gồm pilot giữ nguyên và ba block mới. Hoàn tất inference không thay cho scale verdict.

Pilot16, single pass trừ official loop ở tail: raw ΔPQ +0,2662, CI95 [0,1816; 0,3529]; raw ΔViSQOL +0,2252 [0,1628; 0,2918]. Aligned tương ứng +0,2632 [0,1781; 0,3498] và +0,2249 [0,1627; 0,2909]. Bootstrap ghép cặp theo nguồn, 10.000 draws, seed 20261117. Quyết định prereg là **CONTINUE / SCALE_TO_64**; còn thiếu scale và CI FAD whole-clip trước WIN. Cả 48 nguồn ngoài pilot đã qua staging/inference; các scorer giữ nguyên evaluator của pilot. [Verdict và bằng chứng](../v27/K1PLUS_PILOT_VERDICT.md).

Runtime pipeline pilot giảm 5,2469 s/source, CI95 [4,1707; 6,0185]; relative delta −45,58% [−51,95%; −36,26%]. S_on trung bình 6,1485 s/source, S_off 11,3953; model setup tách riêng, first-call warmup vẫn được giữ. True-start restitch của cùng chunks cũng tăng raw tail PQ +0,2394 [0,1586; 0,3220] và ViSQOL +0,1618 [0,1086; 0,2147], nhưng là contrast cơ chế, không chọn lại fix sau dữ liệu.

Metadata ghim có 23.500 nguồn TRAIN, mỗi nguồn chỉ một interval 30 s. Vì vậy các đoạn sẵn có không ghép thành 60–120 s nhạc liên tục thật. Proxy mới 16 nguồn đã chấm: lag span S_off−S_fix theo xcorr là 8160.0625 samples, CI95 [8159.6250; 8160.4375]; GCC-PHAT cho 8.160 samples. Hai estimator khác nhau ở contrast S_corrected−S_fix, nên giữ cả hai. Đây là hình học trên đoạn lặp, không phải quality full-song tự nhiên; worker ghi INCONCLUSIVE_FULLSONG_GENERALITY. K7 tiếp tục khóa tới verdict scale K1+. [Báo cáo proxy](../v28/K1PLUS_LONG_PROXY_REPORT.md). [Audit metadata](../../outputs/v25/provenance/longform_metadata_audit.json).

# 3. Bảng audit pipeline

[Bảng audit đầy đủ](PIPELINE_AUDIT.md) giữ cả kết quả âm và thiếu bằng chứng. Hiện có quyết định pilot K1+ và verdict khám phá K4; chưa có WIN ở scale. Profile scorer rút gọn v28a chưa đạt exact parity trên nguồn pilot; các shard chưa gửi vẫn khóa, còn job đã gửi tiếp tục chạy. Đây là blocker kỹ thuật, không phải kết quả âm của phương pháp. [Audit parity](../../outputs/v28/provenance/decision_parity_r4_verified.json).

| Mục | Câu hỏi | Trạng thái đã kiểm |
|---|---|---|
| Microscope vị trí | Lỗi tập trung ở biên clip hoặc chu kỳ2048 samples? | Archived TRAIN16 aggregate COMPLETE; INCONCLUSIVE khám phá; heatmaps và CI đã có |
| SkipChunk quy mô lớn | Hiệu ứng đuôi có lặp lại trên nguồn mới? | Pilot16 qua gate SCALE_TO_64; inference đủ 64 nguồn, hash PASS; chưa scale verdict. Proxy16 diagnostics COMPLETE; không chứng minh full-song tự nhiên |
| Pooled reference | Oracle có headroom, self-ref có thu hồi được phần nào? | Oracle pilot 16/64 arms COMPLETE, 87 hashes và hai identity checks PASS; gate fixtures 8/8 PASS; đang chấm, chưa input/self-ref |
| Clamp và decode length | Over-range/carry và shortfall 2040 samples có ảnh hưởng đo được? | Cohorts riêng 64 đã khóa; fixtures 7/7 PASS; K2/K3 inference COMPLETE 16; identity PASS, K3 shape 646 PASS; chưa verdict |
| Lưới bước Euler/stitching | Phân bố 10 NFE hoặc xử lý overlap có cải thiện được không? | K5 pilot16 inference COMPLETE, 72 hashes PASS, uniform identity trên hai GPU maxdiff0; aggregate đã thu; verdict viết sau K6 theo v28a. K7 fixtures PASS; đóng tới verdict scale K1+ |

K4 whole raw S−Cv: ViSQOL −0,1426 [−0,2366; −0,0595], PQ −0,0367 [−0,1022; 0,0152]. Contrast phase2048 định trước, boundary64−middle64 của MSE(S−Cv), là −0,000469 [−0,001981; 0,000618] raw và +0,000178 [−0,000508; 0,000735] aligned. Cả hai CI phase cắt 0; chưa có bằng chứng xác nhận cơ chế tuần hoàn này. Có 1.086 candidate rows pointwise trong 13.940 interaction rows, không phải 1.086 phát hiện độc lập. [K4 report và heatmaps](../v27/K4_POSITION_REPORT.md). Aggregate 227,326 s CPU, không inference mới.

Metric ngắn phải phản ánh giới hạn thật: ViSQOL dưới 3 s là NA; block 2048 samples không đủ 7 time bins cho Mel-SSIM ghim. PQ/CLAP trên đoạn 1 s là exploratory với padding/masking của evaluator; điểm dùng context 10 s không được gọi là điểm native 1 s. CI theo vị trí chưa hiệu chỉnh đa kiểm định, chỉ tạo ứng viên cho cohort xác nhận độc lập.

# 4. Related work đã kiểm

**Prior art trực tiếp:** [SonicMaster PR #5](https://github.com/AMAAI-Lab/SonicMaster/pull/5) do `zonnart17-collab` mở ngày 24/08/2026 đã mô tả shortfall 2040 samples và đề xuất VAE-native chunk/carry geometry để sửa clock drift và trim tail. Tại lần đọc 17/11, PR còn open, chưa merged. Đã kiểm diff/helper ở head `cdf43061f2474e54ec91bd0b4903eb3e5d15a229`: vòng lặp vẫn theo `start < total`, chưa dừng khi chunk đã phủ đủ tín hiệu. Do đó SC203 phải dẫn nguồn clock fix đã có trước, phân biệt với bỏ chunk dư và phép đo chất lượng ghép cặp; không tuyên bố phát hiện đầu tiên của shortfall/clock drift. Validation tác giả PR không phải measurement đã chạy của SC203. [Đối chiếu mã](../v27/UPSTREAM_PRIOR_ART.md).

[Stable Audio Open](https://arxiv.org/abs/2407.14358) cung cấp bối cảnh mô hình mở cho stereo 44,1 kHz; hiện mới xác minh abstract, không nhận câu trích kiến trúc chưa tự kiểm. [Classifier-Free Diffusion Guidance](https://arxiv.org/abs/2207.12598) giải thích việc phối hợp nhánh conditional/unconditional; điều đó không chứng minh guidance cao hơn sẽ cải thiện restoration. [MultiDiffusion](https://arxiv.org/abs/2302.08113) đề xuất gắn nhiều quá trình diffusion bằng ràng buộc chung cho ảnh; hiệu quả của adaptation trên latent SonicMaster là giả thuyết K7 cần kiểm.

**Prior art gần K7:** [A²SB v2](https://arxiv.org/html/2501.11311v2), §3.6, đã dùng MultiDiffusion cho phục hồi audio với averaging overlap mỗi sampling step. K7b là adaptation có matched controls trên latent SonicMaster; không nhận ý tưởng consensus mỗi step cho audio là mới. [Code và giới hạn đã kiểm](learn/K7_PRIOR_ART_UPDATE.md).

[Apollo](https://arxiv.org/abs/2409.08514v2), của Kai Li và Yi Luo (ICASSP 2025), nghiên cứu phục hồi audio; implementation ghim dừng chia chunk khi đã phủ tín hiệu. Đây là đối chiếu logic hữu ích, chưa phải replication thực nghiệm SC203 trên Apollo. [Resemble Enhance](https://github.com/resemble-ai/resemble-enhance/blob/8e978149bfe8abab3eb77d965d579a111afdb0ff/resemble_enhance/inference.py#L39) ước lượng offset bằng correlation trên log-mel và dịch vị trí ghép. Cơ chế này khác phép đo lag waveform dùng trong SC203; chưa có kết quả so sánh hai cách.

[MusicGen](https://arxiv.org/pdf/2306.05284v3) nêu khó khăn mô hình hóa chuỗi nhạc dài; [Noise2Music](https://arxiv.org/abs/2302.03917v2) mô tả sinh clips 30 s. [SyncDiffusion](https://proceedings.neurips.cc/paper_files/paper/2023/hash/9ee3a664ccfeabc0da16ac6f1f1cfe59-Abstract-Conference.html) xử lý panorama ảnh; chuyển ý tưởng đồng bộ vùng chồng lấn sang âm thanh là giả thuyết, chưa có bảo đảm về harmonic continuity. [Sculley et al.](https://proceedings.neurips.cc/paper_files/paper/2015/file/86df7dcfd896fcaf2674f757a2463eba-Paper.pdf), §5, cung cấp bối cảnh về rủi ro bảo trì của glue code và pipeline; không chứng minh novelty hoặc tỷ lệ lỗi của SC203.

Antigravity đã gửi literature map và draft cùng các bản sửa; mỗi file nhập có ít nhất ba claim được kiểm độc lập. AGR09 đã được kiểm thêm chín claims; AGR10 đã sửa caller và phân biệt shortfall/clock, nhưng bibliography SyncDiffusion vẫn sai title/authors. AGR11 đã sửa SyncDiffusion và dòng stitch; ba nguồn mẫu đã kiểm, nhưng venue AYS vẫn sai (đúng ICML2024 theo trang tác giả). Không coi bản sửa là xác nhận toàn bộ bibliography. Chỉ các facts đã tự kiểm được dùng. [Log kiểm chứng](AG_VERIFY_LOG.md) ghi rõ phạm vi abstract/trang/code đã mở; không nhận tuyên bố đã đọc 27 paper hoặc đã xác nhận toàn bộ draft.

**Prior art cho V:** [Music Source Restoration](https://arxiv.org/abs/2505.21827v1) của Zang và cộng sự đặt mục tiêu khôi phục nguồn chưa xử lý, cung cấp RawStems và U-Former baseline. [Restore, Separate, Restore](https://arxiv.org/html/2610.08284v1), §2.2, dùng mixture restoration → separation → các restoration expert theo stem, có fine-tuning trên artifact thật của separator. [Repo tác giả](https://github.com/theMoro/music_source_restoration) xác nhận ba stage được train riêng. SC203 kiểm một can thiệp không retrain lên codec đã đóng băng; không nhận ý tưởng separate/process là mới. Đích true stems của prior art cũng khác pseudo-reference Sep(C) trong V0.

# 5. Phase A cho trợ giảng

Đã hoàn tất phân tích 62 cấu hình, trong đó đủ40 joint. Năm cấu hình cuối J26/J27/J29/J31/J35 COMPLETE; bảy file kết quả đã kiểm hash. Guard importance đã xác minh đúng2.560 identities (40 cấu hình×64 nguồn); lần collection cuối17/11 07:16:13 UTC. Gói fANOVA/PED-ANOVA full40 đã COMPLETE trên cementtttt, chín file kiểm hash; cả sáu outcome vượt baseline mean39 theo MAE/MSE LOOCV đã khóa. Worker thống kê22,961s CPU. Phase A DONE, không mở lại theo lịch cũ.

Trong surrogate fANOVA, PQ có normalized importance prompt0,4946/guidance0,2853; ViSQOL prompt0,4121/guidance0,3932. Runtime nổi bật solver0,3206/steps0,2957 nhưng LOOCV R² chỉ0,2947. PED-ANOVA top25% cho thứ hạng khác; giữ cả hai, không suy nhân quả hoặc chọn cấu hình từ importance. [Bảng đủ và giới hạn](PHASE_A_IMPORTANCE.md).

Cấu hình gốc dùng VAE mode là tất định: seed floor bằng 0 không phải ước lượng noise. Độ bất định cần báo là source-bootstrap CI, không thay bằng phương sai giữa seeds. Các so sánh nhiều cấu hình có phạm vi mô tả; không chọn phương pháp bằng official test hoặc panel192.

# 6. Thiết kế kiểm đề nghị tách giọng hát — V0 chưa có verdict

Theo thông tin người dùng cung cấp, thầy Triết đề nghị tách giọng hát và thu hẹp loại suy giảm. V-track khóa hai nhóm nominal EQ/Reverb từ metadata TRAIN trước outcome; không chọn bằng panel192, official test hoặc gain mới. Nhãn Reverb có thể kèm hidden clipping theo script degradation. Cohort 72 nguồn vocal gồm diagnostic 8, pilot 16 và scale 48 không giao nhau; các phase sau chưa được mở. [Scope và lý do](../v28/V_SCOPE.md), [prereg V0](../v28/prereg/V0_DIAGNOSTIC.md).

V0 dùng HTDemucs và Oobleck đã ghim, không diffusion hoặc huấn luyện. Trên cả clean C và degraded X, so codec cả mix với codec từng stem rồi cộng lại. Sáu arms gồm identity, separation-only, codec-only, codec-after-resum, split-native và candidate chính split-residual. Separation-only đo lỗi cộng lại các stem native; residual decomposition cộng lại đúng đầu vào theo thiết kế nhưng không chứng minh stem đã sạch. Candidate và các controls giữ nguyên trước scoring.

Inference diagnostic đã COMPLETE trên Kaggle, 8 nguồn, common support 1.320.960 samples; wall time 330,684 s, chưa phải chi phí pipeline gồm scoring. [Kết quả inference](../../outputs/v25/jobs/v28-v0-inference-diagnostic-r1/collected/v0-inference/result.json). Mix được so với C thật; vocal dùng pseudo-reference cố định Sep(C).vocals và cùng extractor trên mọi arm. Source-bootstrap đo biến thiên giữa nguồn, không loại bias của separator. Không có true-stem validation, không nghe bằng người và không dùng E1 như nhãn robotic đã validated.

Gate V0 chỉ screen bằng raw whole points: clean pseudo-vocal cần headroom ít nhất +0,05 ViSQOL hoặc +0,10 PQ; degraded pseudo-vocal phải dương trên ít nhất một primary và trong hai loss margins; mix C/X đều trong margins −0,02 ViSQOL và −0,05 PQ. CI raw/aligned vẫn phải báo. Đủ dữ liệu nhưng không qua gate thì KILL_V0_TESTED_ROUTE; missingness thì INCONCLUSIVE_TECHNICAL. GO mới cho phép viết và chạy pilot nguồn mới có official SonicMaster baseline; GO không là WIN. Kết quả này chỉ kết luận cho tuyến separator/codec/scope đã khóa.

\newpage

# Phụ lục A. Taxonomy đóng gọn và giới hạn nhãn

Đã kiểm: M1 đã chốt DONE WITH GAPS lúc 17/11/2026 23:59:22 giờ Việt Nam, không gia hạn. Không có cặp tai adopted ở vocal hoặc no-vocal; E1–E9/E2m đã có aggregate đầy đủ TRAIN40 nhưng không đạt điều kiện ghép hai tai. EINT chỉ pilot4, E10 chỉ fixtures và no-vocal chưa validate. [Receipt freeze bất biến](../../outputs/v25/provenance/m1_freeze.json). W4 full đã COMPLETE: 192 nguồn mô tả, 0 nhóm lỗi được xác nhận. M2 đóng DONE WITH GAPS; present=NA không có nghĩa là không có lỗi. Không mở thêm detector, ngưỡng hoặc taxonomy.

**Error labels are automatic. The detectors were validated only on synthetic artifacts injected into TRAIN audio; they are not validated against human listeners.** Nghiên cứu không thực hiện nghe bằng người.

Đã xuất [bảng hiện diện](../../outputs/v25/w2_presence.csv) (16896 hàng) và [bảng input/output](../../outputs/v25/w2_input_vs_output.csv) (2112 hàng); [receipt xuất metadata](../../outputs/v25/provenance/mentor_tables_export.json) xác nhận không tính metric, fit ngưỡng hoặc chọn phương pháp. Không có mã measured; mọi giá trị thiếu giữ NA, caption giữ cảnh báo trên. Panel192 chỉ mô tả, không chọn bản sửa. Official test chưa được phép đánh giá vì F8 còn trống. Các kết quả thiếu, âm hoặc inconclusive được giữ trong báo cáo.

# Phụ lục B. Phần còn thiếu trước giao R2

K1+ scoring/analysis 64 nguồn; proxy đã đóng phần chẩn đoán; K6 oracle rồi deployable arms nếu có headroom; K2/K3/K5 verdict; K7 chỉ sau long-proxy và verdict scale K1+; V0 verdict rồi pilot chỉ khi GO; quyết định K, V hay K+V với giới hạn novelty và venue; PDF kiểm giới hạn 8 trang chính/14 tổng. K4 và Phase A đã hoàn tất trong phạm vi đã khóa. Bản R2 hiện tại được cập nhật từ kết quả đã thu, chưa phải dấu hoàn thành toàn bộ chương trình nghiên cứu.
