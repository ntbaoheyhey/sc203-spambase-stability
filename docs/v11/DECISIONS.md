# Quyết định và tự phản biện v11

## A0/B/W — 2026-11-07, trước pilot
Quy tắc: v11 A0, B-offline; overnight-gate nguyên văn trống → offline, gate chỉ PROPOSED. Bằng chứng a0-audit, gate-amendment-PROPOSED và tests; không thay khóa khoa học. Lộ trình P-pilot→P4/P6/P7/Z.
1. Receipt local không chứng minh inventory remote; không gọi API.
2. Lịch sử process chết không có exit/OOM log; không suy nguyên nhân.
3. Gate 60/58 còn trong mã cũ, không được chạy; safety test mới chưa nối launcher.
4. Wrapper reminder đã thử lại trước handoff khi PID vắng; không suy nohup bền vững sau máy ngủ.
5. Nhịp thật 45/60 phút cần quan sát; test nhanh không đủ chứng minh.

## Split — trước commit PREREG 85e4d58
Metadata receipt split-final.json: 62 nguồn trùng consumed test, 0 trùng val; quarantine 62 cho P, R2 nguyên 474. S18/S19 là căn cứ iterative multilabel; bản floor-tổ-hợp bị lệch giữ ở split-metadata.json, không dùng. Chưa có metric R2/test dùng cho quyết định.
1. Phân tầng first-order không bảo toàn mọi cặp nhãn.
2. Nguồn ID khác nhau có thể vẫn giống bản ghi âm; chưa kiểm alias giữa mọi nguồn.
3. Quarantine làm population P khác R2; phải khai DEVIATION.
4. Nhóm hiếm gộp mô tả, không reweight.
5. Split chỉ metadata; không gọi test sạch là đã đánh giá.

## P1/P2 — 2026-11-07T14:01:08Z
PREREG SHA256 5771de80a3870902e44db1c7fd21214ae5510e6652b2266bbf8fce81ce709232. pilot-p1.json: G-P1 pilot FAIL, wins=[]; chuyển P-B. pilot-hpo.json: 40 trial, trial7 chọn alpha0 trên mọi nguồn, không thắng copy. Không đổi ngưỡng hoặc chạy lại sau kết quả. Research bổ sung ghi LIT_REVIEW.
1. Đây là validation cũ đã thăm dò trước đó, không confirmatory.
2. Sáu mức alpha không bao phủ mọi mức liên tục hay band oracle.
3. Joint oracle có trade-off PQ/reference; không chứng minh mọi oracle không có headroom.
4. HPO chọn trên pooled OOF làm winner optimistic; không gọi held-out.
5. EQ/Dynamics 64 nguồn không đại diện mọi thuộc tính R2.

## P4 — quy tắc khóa, không chọn phương pháp từ importance
200 bootstrap/trường, fANOVA RF128 depth16 + PED q=.25; dùng run-metrics cũ, không inference mới. Kết quả cụ thể trong importance-summary và registry. Không dùng importance thay đổi search sau khóa.
1. Tham số inactive ở ARM-G tạo confounding.
2. Importance phụ thuộc sampling TPE và miền search, không nhân quả.
3. CI theo trial không tương đương CI theo nguồn hoặc train seed.
4. CV R² thấp làm interpretation kém đáng tin; phải đọc kèm số.
5. Padding 10/20→30 giây trong sweep SonicMaster là DEVIATION cũ, không được quên.

## P6/P7 — quyết định thiết kế gói trước thực thi
Sinh hình từ nguồn có hash; T1/T2-heldout/T3 NA, không điền số. 24 cặp nghe validation chỉ local. Paper là khung nội bộ; Phase Z quyết định hoàn tất đóng gói, không hoàn tất paper.
1. Gói nghe chọn cực trị không đại diện chất lượng trung bình.
2. Không có người nghe; PQ không thay perceptual evaluation.
3. Kiểm độc lập aggregate không là tính lại model PQ/CLAP độc lập.
4. CORE/ICORE rank không đảm bảo scope fit hoặc khả năng nhận bài.
5. Kết quả âm không chứng minh nguyên nhân over-processing; COHORT_DIAGNOSTIC chỉ mô tả.


## P4 kết quả đã kiểm — 2026-11-07T14:14:26.844007+00:00
13 bảng, mỗi bảng 200 bootstrap; independent-audit PASS phạm vi aggregate. Spearman ARM −0.50…0.0228, SonicMaster 0…0.60; không gọi nhất quán cao. Nguồn S05/S09 và receipt literature-importance-followup; giữ kết quả, không tuning. PDF thiếu TeX Gyre là lỗi môi trường CPU, repair1/2 chỉ thay font trong bản render mới; main.tex và receipt lỗi giữ nguyên. Importance PID56693 đã vắng ở lần ps sau 14:13:51Z; summary kết thúc đo trước teardown, không tính CPU tổng chính xác từ summary.
