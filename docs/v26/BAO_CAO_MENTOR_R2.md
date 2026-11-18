---
title: "SonicMaster — kiểm toán và sửa pipeline suy luận"
subtitle: "R2 đang soạn · K1+/K5 inference đủ 64 nguồn mỗi mục · V0 đóng tuyến đã thử"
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

**Đã kiểm mới:** pilot K1+ trên 16 nguồn mới lặp lại lợi ích ở đuôi và qua gate tiếp tục lên 64 nguồn; chưa là WIN xác nhận. Inference của toàn bộ 64 nguồn đã hoàn tất và kiểm hash; scoring ở scale chưa đủ. K4 hoàn tất phép đo khám phá archived TRAIN16. Long-proxy đã chấm xong trong phạm vi chẩn đoán hình học. **Đã kiểm:** K6 oracle KILL, đóng input/self-ref; K5 chọn R10 để scale theo point gate nhưng chưa WIN. **Đang kiểm:** chất lượng ở scale và clamp/decode. V0 đã hoàn tất diagnostic trên 8 nguồn TRAIN vocal để kiểm đề nghị tách giọng hát của thầy Triết: KILL_V0_TESTED_ROUTE theo gate đã khóa; không mở V1. Các mục chưa có metric giữ trạng thái chưa kết luận.

# 2. SkipChunk ở quy mô lớn và long-form

Cohort mới được tuyển từ official TRAIN cùng revision ghim. Pool 200 cũ không còn đủ nguồn mới có nhãn cân bằng; người dùng đã duyệt bổ sung sampling frame 512 nguồn, chọn bằng SHA256 với seed 20261117. Nhãn vocal/no-vocal dùng quy tắc T6 cố định trên Kaggle trước khi khóa cohort và trước metric phục hồi. K1+ và pooled-reference dùng nguồn riêng. Batch2 đã có510 nhãn T6; K5 khóa64 nguồn mới32/32 vocal/no-vocal, pilot16 cân bằng8/8; không chọn bằng metric phục hồi. [Phương án đã duyệt](prereg/TRAIN_POOL_EXTENSION.md).

Replication so single pass, official loop, ghép lại cùng chunks theo input start thật và chunk thứ hai riêng. Vùng đích là 20 s đến hết common support. Báo raw và lag-aligned song song, runtime và tất cả whole-clip non-inferiority gates. **Inference đủ 64 nguồn; đã thu hai shard scale tám nguồn, chưa đủ verdict.** [Receipt inference64](../../outputs/v28/provenance/k1plus_inference64_complete.json) ghim pilot và ba block mới. [Receipt độ phủ scoring](../../outputs/v28/provenance/k1plus_scale_scoring_coverage_20261117T2103Z.json) ghi 24/64 nguồn đã kiểm trước release. Các shard decision mới đã hoàn tất dần; [độ phủ hiện hành](../../outputs/v28/provenance/scoring_coverage_v28b.json) tách nguồn đã kiểm khỏi đang chạy. Phần còn lại được chấm theo quota. Hai shard mới đủ head/tail/whole raw/aligned và embedding whole; chưa phân tích scale.

Pilot16, single pass trừ official loop ở tail: raw ΔPQ +0,2662, CI95 [0,1816; 0,3529]; raw ΔViSQOL +0,2252 [0,1628; 0,2918]. Aligned tương ứng +0,2632 [0,1781; 0,3498] và +0,2249 [0,1627; 0,2909]. Bootstrap ghép cặp theo nguồn, 10.000 draws, seed 20261117. Quyết định prereg là **CONTINUE / SCALE_TO_64**; còn thiếu scale và CI FAD whole-clip trước WIN. Cả 48 nguồn ngoài pilot đã qua staging/inference; các scorer giữ nguyên evaluator của pilot. [Verdict và bằng chứng](../v27/K1PLUS_PILOT_VERDICT.md).

Runtime pipeline pilot giảm 5,2469 s/source, CI95 [4,1707; 6,0185]; relative delta −45,58% [−51,95%; −36,26%]. S_on trung bình 6,1485 s/source, S_off 11,3953; model setup tách riêng, first-call warmup vẫn được giữ. True-start restitch của cùng chunks cũng tăng raw tail PQ +0,2394 [0,1586; 0,3220] và ViSQOL +0,1618 [0,1086; 0,2147], nhưng là contrast cơ chế, không chọn lại fix sau dữ liệu.

Metadata ghim có 23.500 nguồn TRAIN, mỗi nguồn chỉ một interval 30 s. Vì vậy các đoạn sẵn có không ghép thành 60–120 s nhạc liên tục thật. Proxy mới 16 nguồn đã chấm: lag span S_off−S_fix theo xcorr là 8160.0625 samples, CI95 [8159.6250; 8160.4375]; GCC-PHAT cho 8.160 samples. Hai estimator khác nhau ở contrast S_corrected−S_fix, nên giữ cả hai. Đây là hình học trên đoạn lặp, không phải quality full-song tự nhiên; worker ghi INCONCLUSIVE_FULLSONG_GENERALITY. K7 tiếp tục khóa tới verdict scale K1+. [Báo cáo proxy](../v28/K1PLUS_LONG_PROXY_REPORT.md). [Audit metadata](../../outputs/v25/provenance/longform_metadata_audit.json).

# 3. Bảng audit pipeline

[Bảng audit đầy đủ](PIPELINE_AUDIT.md) giữ cả kết quả âm và thiếu bằng chứng. Hiện có K1+/K5 SCALE_TO_64, K6 oracle KILL, V0 KILL tuyến đã thử và K4 INCONCLUSIVE khám phá; chưa có WIN ở scale. Ruling v28b chấp nhận PASS_NUMERICAL: scalar atol1e−5, CLAP component atol1e−6, các field nhận dạng/count/support vẫn exact. Giữ exact FAIL lịch sử; không chạy comparator mới. K1+/K5 scale và K2 còn thiếu đã được release; gate khoa học giữ nguyên. [Ruling](../../outputs/v28/provenance/decision_parity_v28b_ruling.json).

| Mục | Câu hỏi | Trạng thái đã kiểm |
|---|---|---|
| Microscope vị trí | Lỗi tập trung ở biên clip hoặc chu kỳ2048 samples? | Archived TRAIN16 aggregate COMPLETE; INCONCLUSIVE khám phá; heatmaps và CI đã có |
| SkipChunk quy mô lớn | Hiệu ứng đuôi có lặp lại trên nguồn mới? | Pilot16 qua gate SCALE_TO_64; inference đủ 64 nguồn, hash PASS; chưa scale verdict. Proxy16 diagnostics COMPLETE; không chứng minh full-song tự nhiên |
| Pooled reference | Oracle có headroom, self-ref có thu hồi được phần nào? | Oracle KILL trên confirm8 ở cả guidance; không mở input/self-ref; aggregate đã thu/hash PASS |
| Clamp và decode length | Over-range/carry và shortfall 2040 samples có ảnh hưởng đo được? | Cohorts riêng 64 đã khóa; fixtures 7/7 PASS; K2/K3 inference COMPLETE 16; identity PASS, K3 shape 646 PASS; chưa verdict |
| Lưới bước Euler/stitching | Phân bố 10 NFE hoặc xử lý overlap có cải thiện được không? | K5 chọn R10; inference đủ 64 nguồn COMPLETE, scoring scale đang chạy với decision profile; chưa WIN. K7 đóng tới verdict scale K1+ |

K6 confirm8, oracle_g1−zero_g1 raw whole: ΔViSQOL +0,004671 [−0,001977; +0,012879], ΔPQ −0,003978 [−0,012743; +0,002190]. Oracle_g2 cũng dưới ngưỡng headroom; **KILL**, không chạy input/self-ref. Runtime oracle_g1 tăng +0,5930 s/source [+0,5568; +0,6243]. Clean first10s encoded riêng là điều kiện tham chiếu cụ thể đã thử, chưa chứng minh là upper bound của mọi reference conditioning. [Verdict K6](../v28/K6_PILOT_VERDICT.md).

K5 first8 chọn R10; confirm8 ΔViSQOL +0,000318 [−0,005002; +0,004154], ΔPQ −0,004269 [−0,007709; −0,001485]. Một primary point dương đủ gate đã khóa nên **SCALE_TO_64**, nhưng chưa có gain xác nhận; không đổi gate sau số liệu. Runtime tăng +0,050985 s/source [+0,033350; +0,067996]. Scale phải xác nhận trên56 ngoài selection8 và đủ NI. [Verdict K5](../v28/K5_PILOT_VERDICT.md).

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

# 6. Tách giọng hát — V0 đóng tuyến đã thử

Theo đề nghị của thầy Triết, V0 khóa scope nominal EQ/Reverb và 8 nguồn TRAIN vocal trước outcome. Trên C/X, so HTDemucs/Oobleck split-residual với codec cả mix; giữ identity, separation-only, codec-after-resum và split-native làm controls. Không diffusion hoặc huấn luyện. Mix dùng C thật; vocal dùng pseudo-reference Sep(C).vocals, không true stem hoặc nhãn robotic validated. [Scope](../v28/V_SCOPE.md), [prereg](../v28/prereg/V0_DIAGNOSTIC.md).

**Đã kiểm: KILL_V0_TESTED_ROUTE.** Aggregate đủ nguồn/primary và 1536/1536 cells; 8 output hashes PASS. Trên degraded pseudo-vocal, ΔPQ −0,2311 [−0,5141; +0,0559] vượt point-loss margin −0,05, dù ΔViSQOL +0,1701 [+0,0821; +0,3019]. Clean pseudo-vocal đạt headroom: ΔPQ +0,2145 [+0,0554; +0,3937], ΔViSQOL +0,2702 [+0,1110; +0,4598]. Mix C/X đều qua point margins; raw ΔPQ tương ứng +0,1344 và +0,1224 là mô tả, không mở lại route. CI95 paired theo nguồn, 10.000 draws, seed20261117; PQ degraded CI cắt 0, nên không diễn giải KILL point gate thành harm có ý nghĩa thống kê.

Controls cho thấy codec trên clean làm giảm reconstruction/proxy và native separation-only cũng đổi fidelity; split-native so codec-after-resum có tăng ViSQOL nhưng không phải candidate được chọn. Các phép so này chưa xác định nguyên nhân chính của robotic. Aligned giữ cùng chiều đánh đổi; [bảng raw/aligned và tất cả nguồn](../v28/V_TRACK.md). Không mở V1, không thay split-residual bằng arm khác sau dữ liệu. Kết luận chỉ cho separator/codec/scope đã thử, chưa kiểm pipeline restoration đầy đủ hoặc chứng minh mọi separator vô ích. Bootstrap không loại bias pseudo-reference. Paper tạm ưu tiên K với V0 là kết quả âm; chưa có K WIN/generality để khẳng định đủ bằng chứng cho A*/A hoặc Q1/Q2. [Quyết định và phần còn thiếu](../v28/PAPER_DECISION.md).

\newpage

# Phụ lục A. Taxonomy đóng gọn và giới hạn nhãn

Đã kiểm: M1 đã chốt DONE WITH GAPS lúc 17/11/2026 23:59:22 giờ Việt Nam, không gia hạn. Không có cặp tai adopted ở vocal hoặc no-vocal; E1–E9/E2m đã có aggregate đầy đủ TRAIN40 nhưng không đạt điều kiện ghép hai tai. EINT chỉ pilot4, E10 chỉ fixtures và no-vocal chưa validate. [Receipt freeze bất biến](../../outputs/v25/provenance/m1_freeze.json). W4 full đã COMPLETE: 192 nguồn mô tả, 0 nhóm lỗi được xác nhận. M2 đóng DONE WITH GAPS; present=NA không có nghĩa là không có lỗi. Không mở thêm detector, ngưỡng hoặc taxonomy.

**Error labels are automatic. The detectors were validated only on synthetic artifacts injected into TRAIN audio; they are not validated against human listeners.** Nghiên cứu không thực hiện nghe bằng người.

Đã xuất [bảng hiện diện](../../outputs/v25/w2_presence.csv) (16896 hàng) và [bảng input/output](../../outputs/v25/w2_input_vs_output.csv) (2112 hàng); [receipt xuất metadata](../../outputs/v25/provenance/mentor_tables_export.json) xác nhận không tính metric, fit ngưỡng hoặc chọn phương pháp. Không có mã measured; mọi giá trị thiếu giữ NA, caption giữ cảnh báo trên. Panel192 chỉ mô tả, không chọn bản sửa. Official test chưa được phép đánh giá vì F8 còn trống. Các kết quả thiếu, âm hoặc inconclusive được giữ trong báo cáo.

# Phụ lục B. Phần còn thiếu trước giao R2

K2 chia shard đan xen. p0/p1 đều COMPLETE và đã kiểm; mỗi shard có 132 output hashes và 40 registry rows khớp. Có điểm cho 8/16 nguồn, gồm 4/8 chọn biến thể và 4/8 xác nhận; p2/p3 đã commit decision profile và vào queue. Chưa được chọn limiter hoặc viết verdict pilot từ tập này. [Độ phủ và hai receipt đã kiểm](../../outputs/v28/provenance/k2_pilot_scoring_coverage.json). [Live readback](../../outputs/v28/provenance/resume_v28b_live_20261118T0330Z.json) ghi năm scorer K1+ trên aajayagh và năm K5 trên lquangnhtt RUNNING; còn một dispatcher.

K1+/K5 còn scoring và analysis scale; K2/K3 chưa đủ pilot verdict. K5 inference đủ 64 nguồn đã kiểm hash/identity, gồm 48 nguồn bổ sung với U10/R10; tập xác nhận 56 nguồn loại 8 nguồn chọn arm. [Receipt inference 64 nguồn](../../outputs/v28/provenance/k5_inference64_verified.json). Ruling v28b mở profile decision; aggregate/FAD trên cùng owner, ghi profile từng nguồn. K3 p0 chỉ tính full còn thiếu, giữ common cũ; common pooled CI/FAD chưa tổng hợp được, không chấm lại DONE. K7 chỉ sau verdict scale K1+; generality chỉ sau K WIN. K6 oracle và V0 đã KILL trong phạm vi thử, không còn là việc cần chạy. K4, long-proxy, Phase A và M1/M2 đã đóng theo phạm vi đã báo. Paper tạm ưu tiên K với V0 âm; chưa đủ scale/generality để kết luận đạt mục tiêu venue. Bản R2 này chưa phải dấu hoàn thành toàn bộ nghiên cứu.
