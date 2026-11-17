## 2026-11-17T13:00:33.608020+00:00 — K1+ tiếp tục scale64; K4 hoàn tất; R2 cập nhật

Đã kiểm: K1+ pilot16 raw tail S_on−S_off: ΔPQ +0,2662 [0,1816;0,3529], ΔViSQOL +0,2252 [0,1628;0,2918]; quyết định SCALE_TO_64, chưa WIN.
Runtime paired −5,2469 s/source [−6,0185;−4,1707]; 48 nguồn còn lại đúng cohort khóa đã chuẩn bị ba stage.
Đã kiểm: K4 exploratory COMPLETE; phase2048 boundary−middle CI cắt0 raw/aligned; không gọi candidate rows là discovery xác nhận.
Bằng chứng: docs/v27/K1PLUS_PILOT_VERDICT.md và K4_POSITION_REPORT.md; 59 hashes local PASS, một file lớn giữ remote có SHA khớp result.
R2 đã thay trạng thái cũ, bỏ hạn cố định v26; chưa có WIN scale, M1 chưa tới giờ freeze, F8 vẫn trống.
Giả định: pilot sẽ lặp lại ở64 và trên natural long-form — chưa kiểm, không đưa thành kết luận.

## 2026-11-17T08:35:52.340162+00:00 — Phase A importance hoàn tất

Đã kiểm: đủ40 joint×64 TRAIN,2.560 identities trước cutoff; full40 importance COMPLETE,9 hashes PASS. Sáu outcome qua cổng LOOCV; runtime R²0,2947 nên giới hạn dự báo vẫn rõ. Bảng và số từ Kaggle trongPHASE_A_IMPORTANCE.md; không nhân quả/không chọn TEST. Seed floor baseline0 không phải noise estimate. K5 cohort64 đã khóa và stage đã submit; K-track vẫn tiếp tục, chưa verdict mới.
