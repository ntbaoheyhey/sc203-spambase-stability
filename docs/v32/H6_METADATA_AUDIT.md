# H6 — kiểm kho metadata, chưa khóa official test

Kiểm ngày20/11/2026, chỉ đọc metadata định danh trong các file cases/stage đã có. [Inventory](../../outputs/v32/provenance/h6_metadata_inventory.json) có SHA256 `8f37c0be59a6076728f7f7328cfe67d74afb64b1156f7b47cf2ef8894f1af257`; [kiểm độc lập](../../outputs/v32/provenance/h6_metadata_reviewed.json) xác nhận34 file hashes và liên kết cases→stage của17 cặp. Không sử dụng score fields, đọc waveform hoặc chạy model/metric/bootstrap trên Mac.

Kho cục bộ chứa5936 record, trong đó350 lần xuất hiện lặp; còn5586 item riêng thuộc798 nguồn, đúng7 item/nguồn. Không có item ánh xạ tới nhiều source. Một cases benchmark chưa có stage_manifest cục bộ nên không được dùng để chứng nhận provenance. Đây là độ phủ của metadata đã cache, chưa chứng minh thiếu dữ liệu trên Kaggle hoặc thiếu trong official dataset.

Danh sách mục tiêu1000 nguồn/7000 item **chưa được xác minh đầy đủ**. Identity mapping hiện có không xác nhận waveform/config/weights/evaluator khớp, không cho phép reuse kết quả và không chọn phương pháp cuối. Cần khóa exact list, variant/reference mapping và reuse bindings trong FREEZE trước khi lập ledger evaluation. Gói A cũng chưa đại diện final method của bài B do C2 sở hữu.

H6 giữ DRAFT; G3/FREEZE/tổng budget/F8 còn mở. Không có official package mới và không mở waveform ngoài test60. [Gói xin F8](../v30/F8_REQUEST_PACKAGE.md) tiếp tục là tài liệu chuẩn bị cho nhóm, không là lệnh chạy.
