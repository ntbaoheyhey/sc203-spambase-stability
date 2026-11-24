# H6 — đã đối chiếu đầy đủ identity metadata, chưa FREEZE

Ngày20/11/2026, C1 kiểm 1.894 shard metadata đã cache của dataset revision `04cc0dd51ff748b41373308d9ee152796c840233`, receipt SHA256 `c3fbba907378df5e399e1d5a57b74a8f39c4d27ac4333268fc652165939d0ecc`. [Script chỉ metadata](../../scripts/v32/h6_official_identity.py), [bản đồ định danh](../../outputs/v32/provenance/h6_official_identity_map.json) và [receipt](../../outputs/v32/provenance/h6_official_identity_reviewed.json) giữ shard, ordinal và global index gốc.

| Kiểm định danh | Kết quả |
|---|---|
| Tập có nhãn inner test | 1.000 source, 7.000 item riêng; đủ deg1–deg7 mỗi source |
| Trùng source giữa inner splits | 0 |
| Interval và sample rate trong metadata | Một interval30s/source; input/GT44.1kHz |
| Đối chiếu inventory17 cặp cases/stage cũ | 5.586/5.586 item khớp source ID, gồm798 source |
| Chưa có trong inventory cache đó | 202 source/1.414 item; danh sách giữ trong receipt |

Đây là khoảng thiếu trong **17 cặp metadata đã cache**, không chứng minh output thiếu trên Kaggle hoặc cần chạy lại. File cases benchmark chưa gắn local stage manifest vẫn không được dùng để chứng nhận reuse. Audit mới không tải waveform, mở outcome, chọn cohort/method hoặc tạo package. Tệp mapping khoảng1MB; đĩa dưới60GB vẫn chỉ ghi tệp nhỏ.

Danh sách identity metadata nay đầy đủ. Tuy nhiên waveform hashes, reference bytes, exact config/weights/evaluator của output cũ, quy tắc FAD multiplicity và quyền reuse chưa được chứng nhận. Trường source ID cùng clip interval không thay proof của clean reference thật. Tập test đã có lịch sử exposure; split metadata cũng không chứng minh checkpoint chưa thấy nguồn. [Phạm vi C2](../../outputs/v32/provenance/c2_provenance_intake.json).

G3, final method/baselines, FREEZE, tổng budget và F8 vẫn còn mở. B do C2 sở hữu là paper chính; gói A không đại diện final method của B. [Gói F8](../v30/F8_REQUEST_PACKAGE.md) giữ DRAFT, không có quyền đánh giá official. [Audit cache trước](H6_METADATA_AUDIT.md) và bản đọc PDF ghim prose7cf11c6344 giữ nguyên; tài liệu này bổ sung độ phủ định danh mới, không thay kết quả khoa học.
