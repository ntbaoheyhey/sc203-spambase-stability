# Phán quyết dùng test subset để định vị lỗi — v29

Cập nhật 2026-11-19T05:53:02.406548+00:00: REQUEST_v29b đã duyệt residual mode cho cả ba separator. Gate mở theo receipt residual riêng sau kiểm metadata; native TRAIN_SELECTION_INSUFFICIENT dưới đây là lịch sử được bảo toàn. Test60/list/hash không đổi; chưa có outcome test mới.

Cập nhật 2026-11-18T11:20:22.100750+00:00: TRAIN selection đã COMPLETE và kiểm độc lập; chỉ một separator PASS nên **TRAIN_SELECTION_INSUFFICIENT**. Cohort60 giữ nguyên nhưng execution gate đóng, chưa chạy separator/metric trên test. Không search thêm separator/ngưỡng hoặc quy lỗi VAE/transformer. [Báo cáo và receipt](LOCALISATION_REPORT.md). Phần dưới ghi lại phán quyết/khóa cohort trước outcome.

Nhận chỉ thị v29 lúc 2026-11-18T04:49:27.033145+00:00. Người dùng đã duyệt theo thông điệp reviewer: 18/11/2026 11:42 giờ Việt Nam (04:42 UTC). Minh Quân đặt định vị lỗi bằng tách vocal là ưu tiên chính; K-track chạy song song. Nguồn nguyên văn: [REQUEST_v29.md](REQUEST_v29.md).

Được dùng một tập nhỏ cố định từ phần official test đã chạm trong panel192, chỉ để định vị lỗi separator/VAE/transformer. Đây là ngoại lệ giới hạn đối với quy tắc test description-only trước đó. F8 vẫn trống; mọi nguồn test ngoài danh sách khóa giữ nguyên cho đánh giá cuối sau F8. Không chọn separator/arm/ngưỡng hoặc tune trên subset; không gọi kết quả là WIN. Mọi lựa chọn phương pháp chỉ trên TRAIN. V0 KILL giữ nguyên.

Phương án cần kiểm metadata trước khi khóa: 48 nguồn vocal (8 mỗi nhóm nominal đầu vào) và 12 no-vocal (2 mỗi nhóm), sáu nhóm. SHA256 của chuỗi seed 20261118 và source_id dùng xếp hạng trong từng ô; phải định nghĩa encoding chính xác trong prereg. Kiểm đủ nhãn/các phiên bản X,C,Cv,V,S, một input/source, provenance và owner mounting trước khi chọn. Không tự biến ambiguous thành no-vocal, không lấy thêm test ngoài panel nếu thiếu ô.

Trạng thái: COHORT_LOCKED_METADATA, chưa chạy separator hoặc đo metric mới trên test. [Cohort60](../../outputs/v29/cohorts/test60.json) có file SHA256 `3b81e33b3b50da96c8635e70d02bfdae260d9e9f7d6d82c66e1d9e8beb6a36ba`, source-list SHA256 `36260e706448fe675495c1d13f5b26ae79ff1d56fcf01618b1956e1ad6b3d368`. Encoding khóa: SHA256 UTF-8 của `20261118` nối source_id, không delimiter/newline; 8 vocal+2 no-vocal mỗi nhóm, global hash-rank. List digest là ID+LF trong thứ tự rows, có LF cuối. Package phải xác nhận bytes cohort/prereg đã commit trước execution. Không đổi tập theo outcome/availability; 10.000 paired source-bootstrap draws, seed20261118, không đổi K.

[Audit metadata](../../outputs/v29/provenance/cohort_metadata_audit.json) kiểm192 nguồn/960 records, đủ5 versions, hash lineage C/X và label test; không đọc waveform trên Mac. W1 S là EXACT FP32, SkipChunk=true, single chunk, Euler10/guidance1/seed0; không official-loop baseline. [Prereg](PREREG_LOCALISATION.md) giới hạn primary support1320960 samples và diễn giải operational. TRAIN24 riêng, không trùng test, mọi selection/calibration chỉ TRAIN; chưa có TRAIN selection receipt để mở test.

Giới hạn cần khóa trong learning/prereg: resum error không tự là bound sai số vocal nếu accompaniment được định nghĩa bằng residual; đồng thuận separator cũng chưa là ground truth. Các nhãn LOCALISED phải nêu phạm vi operational của phép đo. Chưa viết code hoặc chọn separator trước learning.
