---
title: "SonicMaster — kiểm toán và sửa pipeline suy luận"
subtitle: "R2 đang soạn · chưa giao bản cuối · chưa có kết quả K mới"
date: "17/11/2026 · giờ Việt Nam"
lang: vi
fontsize: 11pt
geometry: margin=19mm
mainfont: Arial
sansfont: Arial
monofont: Menlo
colorlinks: true
---

# 1. Kết quả đã có và câu hỏi đang kiểm

Hướng nghiên cứu hiện tại là tìm sai khác giữa pipeline suy luận chính thức và điều kiện huấn luyện, sửa bằng mã suy luận mà không huấn luyện lại, rồi kiểm tra bằng phép so ghép cặp trên TRAIN. Theo thông tin người dùng cung cấp từ buổi gặp 16/11, mentor đề nghị tiếp tục SkipChunk và mở rộng các kiểm tra cùng kiểu. Ngày họp tiếp theo 23/11 hiện là giả định; hạn R2 là 22/11 lúc23:59 giờ Việt Nam.

**Đã kiểm:** pipeline chính thức tiếp tục chia chunk khi chunk đầu đã phủ đủ clip30s. Chunk thứ hai chỉ có10s dữ liệu thật và20s zero padding. Trong phép thử TRAIN12 nguồn trước đây, chênh lệch official loop trừ single pass ở vùng đuôi là PQ−0,2931, CI95[−0,4689;−0,1402], và ViSQOL−0,1660, CI95[−0,2269;−0,1127]. Đây là kết quả kế thừa, không phải replication v26 và không phải cải thiện mới trên baseline nghiên cứu vốn đã dùng single pass. [Bằng chứng K1](../v25/K1_SKIPCHUNK.md).

**Đang kiểm:** replication64 nguồn mới, vị trí lỗi theo thời gian, lợi ích của pooled audio reference và các cơ chế clamp/decode/stitch. Chưa có số liệu mới để kết luận các bản sửa này hữu ích. Bản nháp giữ các ô chưa đo trống, không thay bằng dự đoán.

# 2. SkipChunk ở quy mô lớn và long-form

Cohort mới được tuyển từ official TRAIN cùng revision ghim. Pool200 cũ không còn đủ nguồn mới có nhãn cân bằng; người dùng đã duyệt bổ sung sampling frame512 nguồn, chọn bằng SHA256 với seed20261117. Nhãn vocal/no-vocal dùng quy tắc T6 cố định trên Kaggle trước khi khóa cohort và trước metric phục hồi. K1+ và pooled-reference dùng nguồn riêng. [Phương án đã duyệt](prereg/TRAIN_POOL_EXTENSION.md).

Replication so single pass, official loop, ghép lại cùng chunks theo input start thật và chunk thứ hai riêng. Vùng đích là20s đến hết common support. Báo raw và lag-aligned song song, runtime và tất cả whole-clip non-inferiority gates. **Kết quả64 nguồn: chưa có.**

Metadata ghim có23500 nguồn TRAIN, mỗi nguồn chỉ một interval30s. Vì vậy các đoạn sẵn có không ghép thành60–120s nhạc liên tục thật. Proxy cũ lặp cùng interval qua ba degradation; lag span xấp xỉ8160 samples qua bốn seams phù hợp dự đoán hình học, nhưng không chứng minh cải thiện trên full-song tự nhiên. R2 sẽ giữ giới hạn này và tách clock drift của wrapper khỏi thay đổi nội dung mô hình. [Audit metadata](../../outputs/v25/provenance/longform_metadata_audit.json).

# 3. Bảng audit pipeline

[Bảng audit đầy đủ](PIPELINE_AUDIT.md) giữ cả kết quả âm và thiếu bằng chứng. Hiện chưa có verdict v26 mới.

| Mục | Câu hỏi | Trạng thái đã kiểm |
|---|---|---|
| Microscope vị trí | Lỗi tập trung ở biên clip hoặc chu kỳ2048 samples? | Đã khóa TRAIN16; fixtures Kaggle6/6 PASS; scorer chưa chạy |
| SkipChunk quy mô lớn | Hiệu ứng đuôi có lặp lại trên nguồn mới? | Learn/prereg đã viết; chờ T6 và cohort |
| Pooled reference | Oracle có headroom, self-ref có thu hồi được phần nào? | Code train/infer đã kiểm; chưa chạy oracle |
| Clamp và decode length | Over-range/carry và shortfall2040 samples có ảnh hưởng đo được? | Có cơ chế code; chưa có paired verdict mới |
| Mismatches khác/stitching | Prompt, schedules, padding, carry có fix rẻ nào? | Chỉ tiếp nhận claims AG đã tự kiểm; chưa mở test từ comment Euler sai |

Metric ngắn phải phản ánh giới hạn thật: ViSQOL dưới3s là NA; block2048 samples không đủ7 time bins cho Mel-SSIM ghim. PQ/CLAP trên đoạn1s là exploratory với padding/masking của evaluator; điểm dùng context10s không được gọi là điểm native1s. CI theo vị trí chưa hiệu chỉnh đa kiểm định, chỉ tạo ứng viên cho cohort xác nhận độc lập.

# 4. Related work đã kiểm

[Stable Audio Open](https://arxiv.org/abs/2407.14358) cung cấp bối cảnh mô hình mở cho stereo44,1kHz; hiện mới xác minh abstract, không nhận câu trích kiến trúc chưa tự kiểm. [Classifier-Free Diffusion Guidance](https://arxiv.org/abs/2207.12598) giải thích việc phối hợp nhánh conditional/unconditional; điều đó không chứng minh guidance cao hơn sẽ cải thiện restoration. [MultiDiffusion](https://arxiv.org/abs/2302.08113) đề xuất gắn nhiều quá trình diffusion bằng ràng buộc chung cho ảnh; áp dụng sang audio mới là giả thuyết K7.

Antigravity đã gửi literature map, nhưng số lượng paper tự nhận đã đọc chưa được nhận là bằng chứng của R2. Mỗi tài liệu chỉ được sử dụng sau import/hash và kiểm ít nhất ba claims; file có FAIL chỉ được dùng ở phần đã kiểm độc lập. Related work cuối sẽ mở rộng phần này bằng nguồn đã xác minh, không chép nguyên draft chưa kiểm.

# 5. Phase A cho trợ giảng

Đã hoàn tất phân tích48 cấu hình, trong đó27 cấu hình joint; recovery16 đã đủ16/16 cấu hình yêu cầu với18 metadata hashes đúng. Batch9 tiếp theo đang chạy. Chưa đủ40/40 joint nên chưa đưa ra importance cuối. Chỉ chạy fANOVA/PED-ANOVA nếu đủ40 joint scoring trước19/11 lúc18:00; nếu không, báo mô tả và “importance pending”.

Inference này là tất định: seed floor bằng0 không phải ước lượng noise. Độ bất định cần báo là source-bootstrap CI, không thay bằng phương sai giữa seeds. Các so sánh nhiều cấu hình có phạm vi mô tả; không chọn phương pháp bằng official test hoặc panel192.

\newpage

# Phụ lục A. Taxonomy đóng gọn và giới hạn nhãn

Đã kiểm: hiện có0 cặp tai được adopted. M1 chưa frozen tại thời điểm bản nháp; helper chỉ được chạy sau17/11 lúc23:59 giờ Việt Nam. Sau freeze, W4 full chạy một lần, xuất bảng và appendix mô tả rồi dừng hướng taxonomy. Khi không có detector adopted, present=NA; NA không có nghĩa là không có lỗi.

**Error labels are automatic. The detectors were validated only on synthetic artifacts injected into TRAIN audio; they are not validated against human listeners.** Nghiên cứu không thực hiện nghe bằng người.

Bảng taxonomy cuối chưa xuất; caption sẽ giữ nguyên câu cảnh báo trên. Panel192 chỉ mô tả, không chọn bản sửa. Official test chưa được phép đánh giá vì F8 còn trống. Các kết quả thiếu, âm hoặc inconclusive được giữ trong báo cáo.

# Phụ lục B. Phần còn thiếu trước giao R2

K4 heatmaps và source CIs; K1+64 và proxy; K6 oracle/self-ref verdict; K2/K3/K5 nếu hoàn tất; Phase A cutoff; M1 freeze/W4 appendix; related work đã kiểm; PDF kiểm giới hạn8 trang chính/14 tổng. Bản Markdown hiện tại là nội dung soạn sớm, không phải dấu hoàn thành các hạng mục này.
